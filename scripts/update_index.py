"""Stdlib-only GitHub API updater generating README.md, index.json, and catalog.csv."""

from __future__ import annotations

import csv
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def _param(grid: Dict[str, Any], key: str) -> int:
    axis = grid["parameters"][key]
    val = int(axis["active"])
    if val < int(axis["low"]) or val > int(axis["high"]):
        raise ValueError(f"axis_out_of_bounds:{key}")
    return val


def _fetch_query(query: str, per_page: int, timeout_s: int) -> List[Dict[str, Any]]:
    url = (
        "https://api.github.com/search/repositories?q="
        + urllib.parse.quote(query)
        + "&sort=stars&order=desc&per_page="
        + str(per_page)
    )
    headers = {
        "User-Agent": "creative-code-styles-directory/1.0",
        "Accept": "application/vnd.github+json",
    }
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        return list(json.loads(resp.read().decode("utf-8")).get("items", []))


def _csv_safe(value: Any) -> str:
    text = str(value if value is not None else "")
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def _load_previous_entries(index_path: Path) -> List[Dict[str, Any]]:
    if not index_path.is_file():
        return []
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    items = payload.get("entries")
    return list(items) if isinstance(items, list) else []


def build_directory(root_dir: Path, grid: Dict[str, Any]) -> Dict[str, Any]:
    per_page = _param(grid, "per_query_limit")
    desc_cap = _param(grid, "max_description_chars")
    topic_cap = _param(grid, "max_topics_per_entry")
    timeout_s = _param(grid, "http_timeout_seconds")
    indent = _param(grid, "json_indent_spaces")
    preview_cap = _param(grid, "table_preview_per_category")
    min_stars = _param(grid, "min_stars")
    deny_terms = [str(x).lower() for x in grid.get("deny_substrings", [])]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    entries_by_repo: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []
    errored_categories: set[str] = set()
    previous_entries = _load_previous_entries(root_dir / "index.json")

    for cat in grid["categories"]:
        cat_id = str(cat["id"])
        for q in cat["queries"]:
            try:
                items = _fetch_query(str(q), per_page, timeout_s)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
                errors.append(f"{cat_id}:{type(exc).__name__}")
                errored_categories.add(cat_id)
                continue
            for it in items:
                full_name = str(it.get("full_name") or "").strip()
                if not full_name:
                    continue
                stars = int(it.get("stargazers_count") or 0)
                if stars < min_stars:
                    continue
                low_blob = f"{full_name} {it.get('description') or ''}".lower()
                if any(term in low_blob for term in deny_terms):
                    continue
                if full_name in entries_by_repo:
                    if cat_id not in entries_by_repo[full_name]["categories"]:
                        entries_by_repo[full_name]["categories"].append(cat_id)
                    continue
                desc = str(it.get("description") or "").replace("\n", " ").replace("\u2014", "-").strip()[:desc_cap]
                branch = str(it.get("default_branch") or "main")
                lic_obj = it.get("license")
                spdx_id = str(lic_obj.get("spdx_id") or "UNKNOWN") if isinstance(lic_obj, dict) else "UNKNOWN"
                entries_by_repo[full_name] = {
                    "id": full_name,
                    "repo": full_name,
                    "categories": [cat_id],
                    "url": str(it.get("html_url") or ""),
                    "raw_readme_url": f"https://raw.githubusercontent.com/{full_name}/{branch}/README.md",
                    "stars": int(it.get("stargazers_count") or 0),
                    "forks": int(it.get("forks_count") or 0),
                    "language": str(it.get("language") or ""),
                    "spdx_id": spdx_id,
                    "pushed_at": str(it.get("pushed_at") or "").split("T")[0],
                    "topics": [str(t) for t in (it.get("topics") or [])[:topic_cap]],
                    "description": desc,
                    "verified_date": today,
                }

    preserved_count = 0
    for prev in previous_entries:
        prev_repo = str(prev.get("repo") or "").strip()
        if not prev_repo:
            continue
        prev_cats = [str(c) for c in (prev.get("categories") or [])]
        if not any(c in errored_categories for c in prev_cats):
            continue
        if prev_repo in entries_by_repo:
            for c in prev_cats:
                if c in errored_categories and c not in entries_by_repo[prev_repo]["categories"]:
                    entries_by_repo[prev_repo]["categories"].append(c)
            continue
        preserved = dict(prev)
        preserved.setdefault("spdx_id", "UNKNOWN")
        preserved["stale_preserved"] = True
        entries_by_repo[prev_repo] = preserved
        preserved_count += 1

    entries = sorted(entries_by_repo.values(), key=lambda x: x["stars"], reverse=True)
    index_payload = {
        "schema_id": "universal.public_directory_index.v1",
        "repo": "Amarel-Taylor-Scott/creative-ai-code-and-styles-directory",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "license": "MIT",
        "total_repositories": len(entries),
        "categories": [str(c["id"]) for c in grid["categories"]],
        "fetch_errors": errors,
        "preserved_from_previous": preserved_count,
        "entries": entries,
    }
    (root_dir / "index.json").write_text(json.dumps(index_payload, indent=indent) + "\n", encoding="utf-8")

    csv_fields = ["repo", "categories", "stars", "forks", "language", "spdx_id", "pushed_at", "url", "raw_readme_url", "description"]
    with (root_dir / "catalog.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=csv_fields)
        w.writeheader()
        for e in entries:
            w.writerow({
                "repo": _csv_safe(e["repo"]),
                "categories": _csv_safe(",".join(e["categories"])),
                "stars": e["stars"],
                "forks": e["forks"],
                "language": _csv_safe(e["language"]),
                "spdx_id": _csv_safe(e.get("spdx_id", "UNKNOWN")),
                "pushed_at": _csv_safe(e["pushed_at"]),
                "url": _csv_safe(e["url"]),
                "raw_readme_url": _csv_safe(e["raw_readme_url"]),
                "description": _csv_safe(e["description"]),
            })

    md: List[str] = [
        "# Creative AI Code, Animation, Videos-as-Code, Stick-Figure & Game Design Directory",
        "",
        f"Continuously updated open index (**`{len(entries)}`** repositories verified via GitHub Search API on `{today}`).",
        "Open-source projects for making games, animation and video with code, sorted by stars. Each section shows the top entries; the full list is in [`index.json`](index.json) (for programs and agents) and [`catalog.csv`](catalog.csv) (for a spreadsheet).",
        "Search it without an account: `python3 scripts/query_directory.py --help`.",
        "",
    ]
    for cat in grid["categories"]:
        cat_id = str(cat["id"])
        cat_label = str(cat["label"])
        cat_rows = [e for e in entries if cat_id in e["categories"]][:preview_cap]
        md.append(f"## {cat_label} ({sum(1 for e in entries if cat_id in e['categories'])} total)")
        md.append("| Repository | Stars | Language | License | Last Push | Description |")
        md.append("| :--- | ---: | :--- | :--- | :--- | :--- |")
        for r in cat_rows:
            d = r["description"].replace("|", "/")
            spdx = str(r.get("spdx_id") or "UNKNOWN")
            md.append(f"| [{r['repo']}]({r['url']}) | {r['stars']:,} | `{r['language']}` | `{spdx}` | `{r['pushed_at']}` | {d} |")
        md.append("")

    md += [
        "---",
        "## Teleion Labs Open Directory Network",
        "- [AI Agent Tools Directory](https://github.com/Amarel-Taylor-Scott/ai-agent-tools-directory)",
        "- [AI Agent Skills Directory](https://github.com/Amarel-Taylor-Scott/ai-agent-skills-directory)",
        "- [MCP Servers Directory](https://github.com/Amarel-Taylor-Scott/mcp-servers-directory)",
        "- [AI Image & Video Models Directory](https://github.com/Amarel-Taylor-Scott/ai-image-video-models-directory)",
        "- [GitHub Radar](https://github.com/Amarel-Taylor-Scott/github-radar)",
        "- Teleion Labs Org Brain: [teleionlabs.com](https://teleionlabs.com/) | Benchmarks: [benchmarks.teleionlabs.com/portfolio/](https://benchmarks.teleionlabs.com/portfolio/)",
        "",
        "More of this at https://intel.teleionlabs.com",
    ]
    (root_dir / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return {
        "total_repositories": len(entries),
        "categories_count": len(grid["categories"]),
        "errors_count": len(errors),
        "preserved_from_previous": preserved_count,
        "updated_at": index_payload["updated_at"],
    }


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    grid = json.loads((root / "config" / "index_grid.json").read_text(encoding="utf-8"))
    summary = build_directory(root, grid)
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
