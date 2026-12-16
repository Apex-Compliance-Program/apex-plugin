---
name: apex-scan-findings
description: Present completed APEX scan findings in a consistent user-facing format, including found keywords, their risk ratings, and AI Context Overview when available.
---

# APEX scan findings

Use this skill when the user asks for completed APEX scan results, findings, or a report summary. It standardizes how findings are presented; it does not replace the APEX MCP report tools.

## Retrieve the results

1. Call `get_scan_summary` with the completed scan project ID.
2. Retrieve the complete keyword finding set, not the summary sample. For scan types whose summary already returns all findings, use those findings. Otherwise, call `get_scan_report` with `detail: true`, a keyword-related section returned by the report (for websites, `keywords`), and `pageSize: 200`. Continue requesting subsequent pages until the number of collected rows equals `total` or no more rows are returned.
3. Never infer a keyword's rating. Use the returned keyword `riskRating`; in raw report rows this may be `keyword.riskRating`.
4. Before responding, reconcile the number of collected keyword rows with the report's total. If they do not match, state that the result is incomplete instead of presenting it as complete.

## Response format

Always include the original report link, then present the following sections in this order:

1. **Keywords found**
   - State the total when available.
   - List every returned keyword; do not replace any part of the set with examples, a "led by" list, or an ellipsis.
   - For every keyword, show its number of appearances and relevant location, page, timestamp, or source when returned.
   - Use a compact table when there are many keywords. If the complete set cannot fit in one response, continue it in consecutive parts and label the parts; never silently omit rows.
   - If no keywords were found, say so plainly.

2. **Keyword risk rating**
   - Show the returned risk rating alongside every listed keyword.
   - Mirror the report UI with a distribution across these categories, in this order: Highest, High, Medium, Low, Lowest.
   - Derive the total from the returned `riskRatings` counts. For every category, including categories with zero findings, show its count and its share of that total, rounded to the nearest whole percent. Use `0%` when the total is zero.
   - Lead with a short insight grounded in the distribution, such as the largest category and the combined share of High and Highest findings. Do not reduce the result to a minimum-to-maximum range.
   - Use a compact table or list in this form:

     | Risk rating | Findings | Share |
     | --- | ---: | ---: |
     | Highest | 2 | 6% |
     | High | 23 | 65% |
     | Medium | 10 | 29% |
     | Low | 0 | 0% |
     | Lowest | 0 | 0% |

   - If the report provides only an aggregate, use this distribution and say that per-keyword ratings were not returned.
   - Do not substitute the scan project's highest risk rating for a keyword's own rating.

3. **AI Context Overview**
   - When available, include its content summary, risky patterns, and alignment score.
   - When the overview is unsupported for the scan type, say it is not available for this scan type.
   - When it is temporarily unavailable, preserve the report findings and state that it is temporarily unavailable, including any retry guidance returned by APEX.

Keep the wording concise and preserve any important source context supplied by APEX. Do not claim that an item is compliant or non-compliant; present findings as potential compliance concerns.
