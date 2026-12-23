#!/usr/bin/env python3
"""List the text blocks of a DOCX, or create a reviewed sibling from a version-2 block plan."""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.dom import Node, minidom
from xml.parsers.expat import ExpatError

WORD_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML_NS = 'http://www.w3.org/XML/1998/namespace'
P_TAG = f'{{{WORD_NS}}}p'
T_TAG = f'{{{WORD_NS}}}t'
TAB_TAG = f'{{{WORD_NS}}}tab'
BR_TAG = f'{{{WORD_NS}}}br'
CR_TAG = f'{{{WORD_NS}}}cr'
SKIPPED_TAGS = {f'{{{WORD_NS}}}{name}' for name in ('del', 'moveFrom', 'moveTo', 'instrText', 'delText')}
ALLOWED_PARTS = {'word/document.xml'}


def expanded_name(node: minidom.Element) -> str:
    return f'{{{node.namespaceURI}}}{node.localName}'


def child_elements(node: minidom.Element):
    return (child for child in node.childNodes if child.nodeType == Node.ELEMENT_NODE)


def text_value(node: minidom.Element) -> str:
    return ''.join(child.data for child in node.childNodes
                   if child.nodeType in (Node.TEXT_NODE, Node.CDATA_SECTION_NODE))


def set_text(node: minidom.Element, value: str) -> None:
    for child in list(node.childNodes):
        if child.nodeType in (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
            node.removeChild(child)
    node.appendChild(node.ownerDocument.createTextNode(value))
    if value.startswith(' ') or value.endswith(' '):
        node.setAttributeNS(XML_NS, 'xml:space', 'preserve')


class PlanError(ValueError):
    pass


@dataclass
class TextAtom:
    start: int
    end: int
    node: minidom.Element


@dataclass
class StructureAtom:
    start: int
    end: int
    value: str


@dataclass
class Block:
    document_part: str
    block_id: str
    text: str
    text_atoms: list[TextAtom]
    structure_atoms: list[StructureAtom]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--list-blocks', action='store_true', help='Print the editable text blocks as JSON; creates no file')
    mode.add_argument('--plan', type=Path, help='Authorized version-2 review plan JSON')
    parser.add_argument('--output', type=Path, help='Defaults to <source stem>-reviewed.docx')
    return parser.parse_args()


def allowed_part(part: str) -> bool:
    return (part in ALLOWED_PARTS or
            part.startswith('word/header') and part.endswith('.xml') or
            part.startswith('word/footer') and part.endswith('.xml') or
            part in {'word/footnotes.xml', 'word/endnotes.xml'})


def load_changes(plan_path: Path) -> list[dict[str, str]]:
    try:
        plan = json.loads(plan_path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as error:
        raise PlanError(f'Cannot read approved plan: {error}') from error
    if not isinstance(plan, dict) or plan.get('version') != 2 or not isinstance(plan.get('changes'), list):
        raise PlanError('Plan must be a version-2 review plan with a list of changes.')
    required = ('documentPart', 'blockId', 'section', 'originalText', 'replacementText', 'rationale')
    changes: list[dict[str, str]] = []
    for index, raw in enumerate(plan['changes'], start=1):
        if not isinstance(raw, dict) or any(not isinstance(raw.get(key), str) or not raw[key] for key in required):
            raise PlanError(f'Change {index} is incomplete.')
        change = {key: raw[key] for key in required}
        if (not allowed_part(change['documentPart']) or
                re.fullmatch(re.escape(change['documentPart']) + r':p:\d+', change['blockId']) is None):
            raise PlanError(f'Change {index} names an invalid Word block.')
        if structural_tokens(change['originalText']) != structural_tokens(change['replacementText']):
            raise PlanError(f"{change['section']}: replacement changes tabs or manual line breaks; rerun the review with matching structure.")
        changes.append(change)
    if not changes:
        raise PlanError('The plan has no changes; no reviewed file was created.')
    return changes


def structural_tokens(value: str) -> list[str]:
    return [char for char in value if char in ('\n', '\t')]


def collect_blocks(root: minidom.Element, document_part: str) -> dict[str, Block]:
    blocks: dict[str, Block] = {}
    ordinal = 0

    def walk(node: minidom.Element, skipped: bool = False) -> None:
        nonlocal ordinal
        skipped = skipped or expanded_name(node) in SKIPPED_TAGS
        if skipped:
            return
        if expanded_name(node) == P_TAG:
            block_id = f'{document_part}:p:{ordinal}'
            ordinal += 1
            blocks[block_id] = build_block(node, document_part, block_id)
            return
        for child in child_elements(node):
            walk(child, skipped)

    walk(root)
    return blocks


def build_block(paragraph: minidom.Element, document_part: str, block_id: str) -> Block:
    text_atoms: list[TextAtom] = []
    structure_atoms: list[StructureAtom] = []
    output: list[str] = []
    cursor = 0

    def append_text(value: str, node: minidom.Element | None = None) -> None:
        nonlocal cursor
        if not value:
            return
        start = cursor
        output.append(value)
        cursor += len(value)
        if node is not None:
            text_atoms.append(TextAtom(start, cursor, node))

    def append_structure(value: str) -> None:
        nonlocal cursor
        start = cursor
        output.append(value)
        cursor += 1
        structure_atoms.append(StructureAtom(start, cursor, value))

    def walk(node: minidom.Element, skipped: bool = False) -> None:
        skipped = skipped or expanded_name(node) in SKIPPED_TAGS
        if skipped:
            return
        if expanded_name(node) == T_TAG:
            append_text(text_value(node), node)
            return
        if expanded_name(node) == TAB_TAG:
            append_structure('\t')
            return
        if expanded_name(node) in (BR_TAG, CR_TAG):
            append_structure('\n')
            return
        for child in child_elements(node):
            walk(child, skipped)

    walk(paragraph)
    return Block(document_part, block_id, ''.join(output), text_atoms, structure_atoms)


def locate_changes(changes: list[dict[str, str]], archive: zipfile.ZipFile) -> tuple[dict[str, minidom.Element], dict[str, list[tuple[Block, int, int, dict[str, str]]]]]:
    roots: dict[str, minidom.Element] = {}
    located: dict[str, list[tuple[Block, int, int, dict[str, str]]]] = {}
    names = set(archive.namelist())
    blocks_by_part: dict[str, dict[str, Block]] = {}
    for change in changes:
        part = change['documentPart']
        if part not in names:
            raise PlanError(f"Word part {part} is not in the source document.")
        if part not in roots:
            roots[part] = minidom.parseString(archive.read(part)).documentElement
            blocks_by_part[part] = collect_blocks(roots[part], part)
        block = blocks_by_part[part].get(change['blockId'])
        if not block:
            raise PlanError(f"{change['section']}: declared Word block was not found.")
        count = sum(1 for _ in re.finditer('(?=' + re.escape(change['originalText']) + ')', block.text))
        if count != 1:
            raise PlanError(f"{change['section']}: original text matched {count} times in its declared block; expected exactly once.")
        start = block.text.index(change['originalText'])
        located.setdefault(part, []).append((block, start, start + len(change['originalText']), change))
    for part, edits in located.items():
        by_block: dict[str, list[tuple[Block, int, int, dict[str, str]]]] = {}
        for edit in edits:
            by_block.setdefault(edit[0].block_id, []).append(edit)
        for block_edits in by_block.values():
            block_edits.sort(key=lambda item: item[1])
            for (_, _, end, _), (_, next_start, _, _) in zip(block_edits, block_edits[1:]):
                if end > next_start:
                    raise PlanError(f'Overlapping approved replacements in {part}.')
    return roots, located


def replace_text_range(block: Block, start: int, end: int, replacement: str) -> None:
    affected = [atom for atom in block.text_atoms if atom.start < end and atom.end > start]
    if not affected:
        if start == end and not replacement:
            return
        raise PlanError('Approved replacement does not align to editable Word text nodes.')
    first = affected[0]
    last = affected[-1]
    prefix = text_value(first.node)[:start - first.start]
    suffix = text_value(last.node)[end - last.start:]
    if first is last:
        set_text(first.node, prefix + replacement + suffix)
    else:
        set_text(first.node, prefix + replacement)
        for atom in affected[1:-1]:
            set_text(atom.node, '')
        set_text(last.node, suffix)


def apply_change(block: Block, start: int, end: int, change: dict[str, str]) -> None:
    structures = [atom for atom in block.structure_atoms if start <= atom.start and atom.end <= end]
    original_segments = split_segments(change['originalText'])
    replacement_segments = split_segments(change['replacementText'])
    if len(original_segments) != len(replacement_segments) or len(original_segments) != len(structures) + 1:
        raise PlanError(f"{change['section']}: replacement cannot be mapped to the original Word structure.")
    cursor = start
    ranges: list[tuple[int, int, str]] = []
    for structure, original_segment, replacement_segment in zip(structures, original_segments, replacement_segments):
        if block.text[cursor:structure.start] != original_segment:
            raise PlanError(f"{change['section']}: source does not align with its manual break or tab structure.")
        ranges.append((cursor, structure.start, replacement_segment))
        cursor = structure.end
    if block.text[cursor:end] != original_segments[-1]:
        raise PlanError(f"{change['section']}: source does not align with its manual break or tab structure.")
    ranges.append((cursor, end, replacement_segments[-1]))
    for range_start, range_end, replacement in reversed(ranges):
        if range_start == range_end:
            if replacement:
                raise PlanError(f"{change['section']}: replacement adds text beside a structural token without an editable source range.")
            continue
        replace_text_range(block, range_start, range_end, replacement)


def split_segments(value: str) -> list[str]:
    segments = ['']
    for char in value:
        if char in ('\n', '\t'):
            segments.append('')
        else:
            segments[-1] += char
    return segments


def check_source(source: Path) -> None:
    if source.suffix.lower() != '.docx' or not source.is_file():
        raise PlanError('Source must be an existing .docx file.')
    if source.stat().st_size > 10 * 1024 * 1024:
        raise PlanError('Source DOCX exceeds the 10 MB review limit.')


def list_blocks(source: Path) -> list[dict[str, str]]:
    check_source(source)
    with zipfile.ZipFile(source, 'r') as archive:
        return [
            {'documentPart': part, 'blockId': block.block_id, 'text': block.text}
            for part in archive.namelist() if allowed_part(part)
            for block in collect_blocks(minidom.parseString(archive.read(part)).documentElement, part).values()
            if block.text.strip()
        ]


def apply(source: Path, output: Path, changes: list[dict[str, str]]) -> None:
    check_source(source)
    if output.exists():
        raise PlanError(f'Output already exists: {output}')
    with zipfile.ZipFile(source, 'r') as original:
        roots, locations = locate_changes(changes, original)
        replacements: dict[str, bytes] = {}
        for part, edits in locations.items():
            for block, start, end, change in sorted(edits, key=lambda item: (item[0].block_id, item[1]), reverse=True):
                apply_change(block, start, end, change)
            replacements[part] = roots[part].ownerDocument.toxml(encoding='utf-8')
        with NamedTemporaryFile(prefix=f'.{output.stem}-', suffix='.docx', dir=output.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
        try:
            with zipfile.ZipFile(temporary_path, 'w') as reviewed:
                for info in original.infolist():
                    reviewed.writestr(info, replacements.get(info.filename, original.read(info.filename)))
            temporary_path.replace(output)
        finally:
            temporary_path.unlink(missing_ok=True)


def main() -> int:
    args = parse_args()
    if args.list_blocks:
        try:
            blocks = list_blocks(args.source.resolve())
        except (PlanError, OSError, zipfile.BadZipFile, ExpatError) as error:
            print(f'Cannot list the DOCX blocks: {error}', file=sys.stderr)
            return 2
        sys.stdout.reconfigure(encoding='utf-8')
        print(json.dumps({'blocks': blocks}, ensure_ascii=False, indent=1))
        return 0
    output = args.output or args.source.with_name(f'{args.source.stem}-reviewed.docx')
    try:
        apply(args.source.resolve(), output.resolve(), load_changes(args.plan))
    except (PlanError, OSError, zipfile.BadZipFile, ExpatError) as error:
        print(f'No reviewed DOCX was created: {error}', file=sys.stderr)
        return 2
    print(json.dumps({'outputPath': str(output.resolve()), 'originalUnchanged': True}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
