---
name: creative-ai-code-and-styles-directory
description: Maintain and query a GitHub-API-verified directory of open-source game engines, AI agent harnesses, animation tools, videos-as-code, stick-figure rigs, and 3D style repos.
---

# creative-ai-code-and-styles-directory

Search or refresh a curated open index of creative coding, animation, programmatic video, stick-figure, and 3D tooling repositories backed by `index.json`, `catalog.csv`, and `config/index_grid.json`.

## Guardrails
- Never hardcode query limits, star floors, or category rules in code; update `config/index_grid.json` instead.
- Neutralize formula-leading cells before exporting `catalog.csv` via `_csv_safe`.
- Preserve previous entries when an individual GitHub Search API category query fails instead of silently wiping catalog rows.
- Supply `GITHUB_TOKEN` only via environment variables; never commit tokens into config or output files.

## Workflow
1. Consume the committed snapshot offline from `index.json` (structured `entries`) or `catalog.csv` (flat spreadsheet-safe export).
2. Review or edit search categories, `deny_substrings`, `min_stars`, `per_query_limit`, and `table_preview_per_category` in `config/index_grid.json`.
3. Query or filter offline by keyword, category, language, SPDX license regime (`permissive_foss`, `copyleft_foss`), or star tier: `python3 scripts/query_directory.py --query "godot mcp" --foss-only --format markdown` or launch the zero-dependency JSON-RPC 2.0 STDIO MCP server via `python3 scripts/mcp_server.py`.
4. Refresh `index.json`, `catalog.csv`, and `README.md` with: `python3 scripts/update_index.py`.
5. Verify updater, validator, CLI search, and MCP server invariants: `python3 -m pytest -q`.
