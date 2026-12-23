# APEX Plugin Marketplace

This repository provides the APEX plugin for ChatGPT, Codex, Claude and Microsoft 365
Copilot. It connects to the APEX MCP server and includes skills for APEX workflows,
including document compliance review.

## Repository layout

```text
.
|-- .agents/plugins/marketplace.json  # Marketplace catalog for ChatGPT and Codex
|-- .claude-plugin/marketplace.json   # Marketplace catalog for Claude
`-- plugins/apex-plugin/              # Plugin package
    |-- plugin.json                   # ChatGPT and Codex
    |-- mcp.json                      # MCP server for ChatGPT and Codex
    |-- .claude-plugin/plugin.json    # Claude, with its MCP server
    |-- microsoft/manifest.json       # Microsoft 365 Copilot, with its MCP server
    |-- assets/
    `-- skills/                       # Shared by every app
```

`marketplace.json` references the plugin with `./plugins/apex-plugin`. Paths
in a Codex marketplace are relative to the repository (marketplace) root, not
to the `.agents/plugins` directory.

## Addresses

The package in this folder names no environment. Each app reads the MCP server from its
own file, and every one of them holds the address itself, written the same way: the
placeholder address that `mcp.json` holds. No file points to another file for it, and
nobody edits it. Write the same placeholder wherever a text has to name the MCP server,
such as the README of the plugin.

One command writes the package of an environment. It puts the MCP server of that
environment wherever the placeholder is, and sets the web app link of `plugin.json`:

```sh
npm run build:plugin -- development
npm run build:plugin -- staging
npm run build:plugin -- production
```

Run it from the repository root. The package is written to
`apps/apex-plugin/dist/<environment>`, which is a complete marketplace folder: load it,
zip it or publish it as it is. `dist` is not committed.

The command prints the addresses it used. They come from
`deployment/environment-addresses.json` at the repository root. The build stops if anything in the package, a skill or this file included, names
an Apex address of another environment.

Each deploy workflow also attaches the package of its environment to the run, as
`apex-plugin-<environment>-<commit>`, when the API, Nova and MCP box is ticked, and
publishes it to the repository and branch of that environment.

## Availability

The plugin declares an MCP server in `mcp.json`. Imported marketplace plugins
with MCP configuration are desktop-only and work in the ChatGPT desktop app.

For marketplace and workspace-management details, see the [official plugin
management documentation](https://learn.chatgpt.com/docs/enterprise/plugin-management).
