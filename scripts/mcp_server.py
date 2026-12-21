"""Zero-dependency JSON-RPC 2.0 STDIO MCP server over creative-ai-code-and-styles-directory."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.query_directory import (  # noqa: E402
    get_repo_by_name,
    load_grid,
    load_index,
    search_entries,
    summarize_directory,
)


def _axis(grid: Mapping[str, Any], key: str) -> Any:
    return grid["parameters"][key]["active"]


def _tool_definitions() -> list[Dict[str, Any]]:
    return [
        {
            "name": "search_creative_repos",
            "description": "Search 700+ verified game engine, Blender/Godot MCP, PBR texture, videos-as-code, stick-figure, and 3D repositories offline.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keywords (e.g. 'godot mcp', 'remotion', 'pbr')."},
                    "category": {"type": "string", "description": "Category or vertical slug."},
                    "language": {"type": "string", "description": "Primary language filter."},
                    "license_regime": {
                        "type": "string",
                        "enum": ["permissive_foss", "copyleft_foss", "unknown_or_custom"],
                    },
                    "foss_only": {"type": "boolean"},
                    "star_tier": {"type": "string", "enum": ["novel", "rising", "popular"]},
                    "min_stars": {"type": "integer"},
                    "limit": {"type": "integer"},
                },
            },
        },
        {
            "name": "list_directory_categories",
            "description": "Return category, SPDX license-regime, and star-tier summary breakdowns across the directory.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "get_repo_details",
            "description": "Look up full metadata and SPDX license regime for an exact owner/repo slug.",
            "inputSchema": {
                "type": "object",
                "properties": {"repo": {"type": "string", "description": "Exact GitHub owner/repo slug."}},
                "required": ["repo"],
            },
        },
    ]


def handle_jsonrpc_message(
    message: Any,
    *,
    index_payload: Mapping[str, Any],
    grid: Mapping[str, Any],
) -> Optional[Dict[str, Any]]:
    """Process one JSON-RPC 2.0 request or notification and return response dict (or None for notifications)."""
    jsonrpc_ver = str(_axis(grid, "mcp_jsonrpc_version"))
    err_invalid_req = int(_axis(grid, "mcp_err_invalid_request"))
    err_no_method = int(_axis(grid, "mcp_err_method_not_found"))
    err_bad_params = int(_axis(grid, "mcp_err_invalid_params"))
    indent = int(_axis(grid, "json_indent_spaces"))

    if not isinstance(message, Mapping) or message.get("jsonrpc") != jsonrpc_ver:
        return {
            "jsonrpc": jsonrpc_ver,
            "id": message.get("id") if isinstance(message, Mapping) else None,
            "error": {"code": err_invalid_req, "message": "Invalid JSON-RPC 2.0 envelope"},
        }

    method = str(message.get("method") or "")
    has_id = "id" in message
    req_id = message.get("id")

    if not has_id:
        return None

    if method == "initialize":
        return {
            "jsonrpc": jsonrpc_ver,
            "id": req_id,
            "result": {
                "protocolVersion": str(_axis(grid, "mcp_protocol_version")),
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": str(_axis(grid, "mcp_server_name")),
                    "version": str(_axis(grid, "mcp_server_version")),
                },
            },
        }

    if method == "ping":
        return {"jsonrpc": jsonrpc_ver, "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": jsonrpc_ver, "id": req_id, "result": {"tools": _tool_definitions()}}

    if method == "tools/call":
        params = message.get("params")
        if not isinstance(params, Mapping) or not isinstance(params.get("name"), str):
            return {
                "jsonrpc": jsonrpc_ver,
                "id": req_id,
                "error": {"code": err_bad_params, "message": "tools/call requires tool name"},
            }
        tool_name = params["name"]
        args = params.get("arguments") or {}
        if not isinstance(args, Mapping):
            return {
                "jsonrpc": jsonrpc_ver,
                "id": req_id,
                "error": {"code": err_bad_params, "message": "arguments must be an object"},
            }

        if tool_name == "search_creative_repos":
            rows = search_entries(
                index_payload,
                grid,
                query=str(args.get("query") or ""),
                category=str(args.get("category") or ""),
                language=str(args.get("language") or ""),
                license_regime=str(args.get("license_regime") or ""),
                foss_only=bool(args.get("foss_only", False)),
                star_tier=str(args.get("star_tier") or ""),
                min_stars=int(args["min_stars"]) if args.get("min_stars") is not None else None,
                limit=int(args["limit"]) if args.get("limit") is not None else None,
            )
            body = {"count": len(rows), "results": rows}
        elif tool_name == "list_directory_categories":
            body = summarize_directory(index_payload, grid)
        elif tool_name == "get_repo_details":
            repo_slug = str(args.get("repo") or "").strip()
            if not repo_slug:
                return {
                    "jsonrpc": jsonrpc_ver,
                    "id": req_id,
                    "error": {"code": err_bad_params, "message": "repo argument is required"},
                }
            found = get_repo_by_name(index_payload, grid, repo_slug)
            body = {"found": found is not None, "entry": found}
        else:
            return {
                "jsonrpc": jsonrpc_ver,
                "id": req_id,
                "error": {"code": err_no_method, "message": f"Unknown tool: {tool_name}"},
            }

        return {
            "jsonrpc": jsonrpc_ver,
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(body, indent=indent)}],
                "isError": False,
            },
        }

    return {
        "jsonrpc": jsonrpc_ver,
        "id": req_id,
        "error": {"code": err_no_method, "message": f"Method not found: {method}"},
    }


def serve_stdio(index_path: Optional[str] = None, grid_path: Optional[str] = None) -> int:
    grid = load_grid(grid_path)
    idx = load_index(index_path)
    jsonrpc_ver = str(_axis(grid, "mcp_jsonrpc_version"))
    err_parse = int(_axis(grid, "mcp_err_parse"))

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            resp: Optional[Dict[str, Any]] = {
                "jsonrpc": jsonrpc_ver,
                "id": None,
                "error": {"code": err_parse, "message": "Parse error"},
            }
        else:
            resp = handle_jsonrpc_message(parsed, index_payload=idx, grid=grid)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(serve_stdio())
