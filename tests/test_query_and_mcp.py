"""Tests for offline directory search, SPDX FOSS regime classification, STDIO MCP server, and discovery manifests."""

from __future__ import annotations

import ast
import json
from pathlib import Path

from scripts.mcp_server import handle_jsonrpc_message
from scripts.query_directory import (
    classify_spdx_regime,
    classify_star_tier,
    get_repo_by_name,
    load_grid,
    load_index,
    main as query_cli_main,
    search_entries,
    summarize_directory,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
ALLOWED_NUMBERS = {0, 1, -1, 0.0, 1.0}


def test_spdx_regime_star_tier_and_offline_search(capsys) -> None:
    grid = load_grid()
    idx = load_index()

    assert classify_spdx_regime("MIT", grid) == "permissive_foss"
    assert classify_spdx_regime("Apache-2.0", grid) == "permissive_foss"
    assert classify_spdx_regime("AGPL-3.0", grid) == "copyleft_foss"
    assert classify_spdx_regime("NOASSERTION", grid) == "unknown_or_custom"

    assert classify_star_tier(42, grid) == "novel"
    assert classify_star_tier(500, grid) == "rising"
    assert classify_star_tier(15000, grid) == "popular"

    summary = summarize_directory(idx, grid)
    assert summary["total_repositories"] >= 700
    assert summary["by_license_regime"]["permissive_foss"] > 100

    godot_hits = search_entries(idx, grid, query="godot", foss_only=True, limit=5)
    assert len(godot_hits) >= 1
    assert all(r["is_verified_foss"] is True for r in godot_hits)

    exact = get_repo_by_name(idx, grid, "godotengine/godot")
    assert exact is not None
    assert exact["license_regime"] == "permissive_foss"

    assert query_cli_main(["--query", "godot", "--foss-only", "--limit", "3", "--format", "markdown"]) == 0
    out = capsys.readouterr().out
    assert "| Repository | Stars | Tier |" in out


def test_stdio_mcp_jsonrpc_lifecycle_and_tools() -> None:
    grid = load_grid()
    idx = load_index()

    init_resp = handle_jsonrpc_message(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        index_payload=idx,
        grid=grid,
    )
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "creative-ai-code-and-styles-directory"

    # Notification returns None
    assert handle_jsonrpc_message({"jsonrpc": "2.0", "method": "notifications/initialized"}, index_payload=idx, grid=grid) is None

    list_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, index_payload=idx, grid=grid)
    assert list_resp is not None
    tool_names = {t["name"] for t in list_resp["result"]["tools"]}
    assert tool_names == {"search_creative_repos", "list_directory_categories", "get_repo_details"}

    call_resp = handle_jsonrpc_message(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "search_creative_repos", "arguments": {"query": "blender", "foss_only": True, "limit": 4}},
        },
        index_payload=idx,
        grid=grid,
    )
    assert call_resp is not None
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["count"] == 4
    assert all(item["is_verified_foss"] for item in payload["results"])


def test_manifests_and_zero_magic_literals_on_new_scripts() -> None:
    llms_txt = (ROOT_DIR / "llms.txt").read_text(encoding="utf-8")
    assert "\u2014" not in llms_txt
    assert "index.json" in llms_txt and "server.json" in llms_txt

    server_json = json.loads((ROOT_DIR / "server.json").read_text(encoding="utf-8"))
    assert server_json["version"] == "0.2.0"
    assert server_json["packages"][0]["transport"]["type"] == "stdio"

    for script_name in ("query_directory.py", "mcp_server.py"):
        src_path = ROOT_DIR / "scripts" / script_name
        text = src_path.read_text(encoding="utf-8")
        assert "\u2014" not in text
        tree = ast.parse(text)
        offenders = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in ALLOWED_NUMBERS:
                    offenders.append(f"{script_name}:{node.lineno}:{node.value}")
        assert not offenders, f"Magic literals found: {offenders}"
