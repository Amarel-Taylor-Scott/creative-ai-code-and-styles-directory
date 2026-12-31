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


class ShrinkRefused(RuntimeError):
    """The run would shrink the list more than allowed; nothing was written."""


def _load_previous_entries(index_path: Path) -> List[Dict[str, Any]]:
    """Entries of the last run. A file that is there but unreadable stops the run:
    treating it as empty is how a list gets wiped."""
    if not index_path.is_file():
        return []
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ShrinkRefused(f"index.json exists but cannot be read ({type(exc).__name__}); nothing written") from exc
    items = payload.get("entries") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        raise ShrinkRefused("index.json exists but holds no entries list; nothing written")
    return [dict(e) for e in items if isinstance(e, dict) and str(e.get("repo") or "").strip()]


def _fetch_repo(full_name: str, timeout_s: int) -> Dict[str, Any]:
    """One repository as GitHub describes it now. Raises urllib.error.HTTPError when it is gone."""
    headers = {
        "User-Agent": "creative-code-styles-directory/1.0",
        "Accept": "application/vnd.github+json",
    }
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request("https://api.github.com/repos/" + urllib.parse.quote(full_name), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        return dict(json.loads(resp.read().decode("utf-8")))


def _is_listed(entry: Dict[str, Any]) -> bool:
    """Shown on the page: the repository exists and is not archived."""
    return str(entry.get("status") or "active") == "active"


def _fields_from_api(it: Dict[str, Any], desc_cap: int, topic_cap: int) -> Dict[str, Any]:
    full_name = str(it.get("full_name") or "").strip()
    branch = str(it.get("default_branch") or "main")
    lic_obj = it.get("license")
    spdx_id = str(lic_obj.get("spdx_id") or "UNKNOWN") if isinstance(lic_obj, dict) else "UNKNOWN"
    desc = str(it.get("description") or "").replace("\n", " ").replace("\u2014", "-").strip()[:desc_cap]
    return {
        "url": str(it.get("html_url") or f"https://github.com/{full_name}"),
        "raw_readme_url": f"https://raw.githubusercontent.com/{full_name}/{branch}/README.md",
        "stars": int(it.get("stargazers_count") or 0),
        "forks": int(it.get("forks_count") or 0),
        "language": str(it.get("language") or ""),
        "spdx_id": spdx_id,
        "pushed_at": str(it.get("pushed_at") or "").split("T")[0],
        "topics": [str(t) for t in (it.get("topics") or [])[:topic_cap]],
        "description": desc,
    }


def _refuse_shrink(what: str, before: int, after: int, grid: Dict[str, Any]) -> None:
    """Stop, loudly, when a run would lose more than the allowed share of the list."""
    allowed = _param(grid, "max_shrink_percent")
    base = _param(grid, "percent_base")
    lost = before - after
    if lost <= 0 or lost * base <= allowed * before:
        return
    if os.environ.get("DIRECTORY_ALLOW_SHRINK", "").strip() == "1":
        print(f"shrink allowed by DIRECTORY_ALLOW_SHRINK: {what} {before} -> {after}")
        return
    raise ShrinkRefused(
        f"{what} would shrink from {before} to {after} (lost {lost}, allowed {allowed} percent). "
        "Nothing was written. If this is intended, run again with DIRECTORY_ALLOW_SHRINK=1."
    )


def _table(rows: List[Dict[str, Any]]) -> List[str]:
    out = [
        "| Repository | Stars | Language | License | Last Push | Description |",
        "| :--- | ---: | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        d = str(r.get("description") or "").replace("|", "/")
        spdx = str(r.get("spdx_id") or "UNKNOWN")
        out.append(f"| [{r['repo']}]({r['url']}) | {int(r.get('stars') or 0):,} | `{r.get('language') or ''}` | `{spdx}` | `{r.get('pushed_at') or ''}` | {d} |")
    return out


def build_directory(root_dir: Path, grid: Dict[str, Any]) -> Dict[str, Any]:
    per_page = _param(grid, "per_query_limit")
    desc_cap = _param(grid, "max_description_chars")
    topic_cap = _param(grid, "max_topics_per_entry")
    timeout_s = _param(grid, "http_timeout_seconds")
    indent = _param(grid, "json_indent_spaces")
    preview_cap = _param(grid, "table_preview_per_category")
    min_stars = _param(grid, "min_stars")
    recheck_cap = _param(grid, "recheck_per_run")
    gone_statuses = [int(x) for x in grid["parameters"]["gone_http_statuses"]["active"]]
    deny_terms = [str(x).lower() for x in grid.get("deny_substrings", [])]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    errors: List[str] = []
    errored_categories: set[str] = set()
    previous_entries = _load_previous_entries(root_dir / "index.json")
    previous_total = len(previous_entries)
    previous_listed = sum(1 for e in previous_entries if _is_listed(e))

    # 1. What the searches find today.
    found: Dict[str, Dict[str, Any]] = {}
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
                if int(it.get("stargazers_count") or 0) < min_stars:
                    continue
                low_blob = f"{full_name} {it.get('description') or ''}".lower()
                if any(term in low_blob for term in deny_terms):
                    continue
                key = full_name.lower()
                if key in found:
                    if cat_id not in found[key]["categories"]:
                        found[key]["categories"].append(cat_id)
                    continue
                entry = {"id": full_name, "repo": full_name, "categories": [cat_id]}
                entry.update(_fields_from_api(it, desc_cap, topic_cap))
                entry["verified_date"] = today
                entry["status"] = "archived" if it.get("archived") else "active"
                entry["status_checked"] = today
                found[key] = entry

    # 2. Everything we knew stays. What was found today lays its newer fields on top.
    #    A search only shows the top results, so "not found today" never means "gone".
    merged: Dict[str, Dict[str, Any]] = {}
    for prev in previous_entries:
        merged[str(prev["repo"]).strip().lower()] = prev
    kept_keys = [k for k in merged if k not in found]
    for key, fresh in found.items():
        old = merged.get(key)
        if old is None:
            merged[key] = fresh
            continue
        cats = [str(c) for c in (old.get("categories") or [])]
        for c in fresh["categories"]:
            if c not in cats:
                cats.append(c)
        combined = dict(old)
        combined.update(fresh)
        combined["categories"] = cats
        combined.pop("stale_preserved", None)
        merged[key] = combined
    preserved_count = len(kept_keys)
    for key in kept_keys:
        merged[key].setdefault("spdx_id", "UNKNOWN")
        merged[key]["stale_preserved"] = True

    # 3. Look again at some kept entries, oldest look first: still there? archived? moved?
    #    Skipped when a search failed, because then the network cannot be trusted today.
    rechecked = 0
    if not errors and recheck_cap > 0:
        order = sorted(kept_keys, key=lambda k: (str(merged[k].get("status_checked") or ""), k))
        for key in order[:recheck_cap]:
            entry = merged[key]
            try:
                it = _fetch_repo(str(entry["repo"]), timeout_s)
            except urllib.error.HTTPError as exc:
                if int(exc.code) in gone_statuses:
                    entry["status"] = "gone"
                    entry["status_checked"] = today
                    rechecked += 1
                    continue
                errors.append(f"recheck:HTTPError:{exc.code}")
                break
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
                errors.append(f"recheck:{type(exc).__name__}")
                break
            now_name = str(it.get("full_name") or entry["repo"]).strip()
            if now_name.lower() != key and now_name.lower() in merged:
                entry["status"] = "moved"
                entry["moved_to"] = now_name
                entry["status_checked"] = today
                rechecked += 1
                continue
            if now_name.lower() != key:
                entry["moved_to"] = now_name
            entry.update(_fields_from_api(it, desc_cap, topic_cap))
            entry["status"] = "archived" if it.get("archived") else "active"
            entry["status_checked"] = today
            entry["verified_date"] = today
            entry.pop("stale_preserved", None)
            rechecked += 1

    entries = sorted(merged.values(), key=lambda x: (-int(x.get("stars") or 0), str(x["repo"]).lower()))
    listed = [e for e in entries if _is_listed(e)]

    # 4. Never lose a big part of the list without saying so.
    _refuse_shrink("the data (index.json)", previous_total, len(entries), grid)
    _refuse_shrink("the page (listed entries)", previous_listed, len(listed), grid)

    status_counts: Dict[str, int] = {}
    for e in entries:
        st = str(e.get("status") or "active")
        status_counts[st] = status_counts.get(st, 0) + 1
    index_payload = {
        "schema_id": "universal.public_directory_index.v1",
        "repo": "Amarel-Taylor-Scott/creative-ai-code-and-styles-directory",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "license": "MIT",
        "total_repositories": len(entries),
        "listed_repositories": len(listed),
        "by_status": dict(sorted(status_counts.items())),
        "categories": [str(c["id"]) for c in grid["categories"]],
        "fetch_errors": errors,
        "preserved_from_previous": preserved_count,
        "rechecked_this_run": rechecked,
        "entries": entries,
    }
    (root_dir / "index.json").write_text(json.dumps(index_payload, indent=indent) + "\n", encoding="utf-8")

    csv_fields = ["repo", "categories", "stars", "forks", "language", "spdx_id", "pushed_at", "url", "raw_readme_url", "description", "status"]
    with (root_dir / "catalog.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=csv_fields)
        w.writeheader()
        for e in entries:
            w.writerow({
                "repo": _csv_safe(e["repo"]),
                "categories": _csv_safe(",".join(e.get("categories") or [])),
                "stars": int(e.get("stars") or 0),
                "forks": int(e.get("forks") or 0),
                "language": _csv_safe(e.get("language") or ""),
                "spdx_id": _csv_safe(e.get("spdx_id", "UNKNOWN")),
                "pushed_at": _csv_safe(e.get("pushed_at") or ""),
                "url": _csv_safe(e.get("url") or ""),
                "raw_readme_url": _csv_safe(e.get("raw_readme_url") or ""),
                "description": _csv_safe(e.get("description") or ""),
                "status": _csv_safe(e.get("status") or "active"),
            })

    by_key = {str(e["repo"]).lower(): e for e in listed}
    by_cat: Dict[str, List[Dict[str, Any]]] = {
        str(c["id"]): [e for e in listed if str(c["id"]) in (e.get("categories") or [])] for c in grid["categories"]
    }
    not_listed = len(entries) - len(listed)
    md: List[str] = [
        "# Creative AI Code, Animation, Videos-as-Code, Stick-Figure & Game Design Directory",
        "",
        f"Continuously updated open index (**`{len(listed)}`** repositories, last refreshed on `{today}`).",
        "Open-source projects for making games, animation and video with code, sorted by stars. Each section shows the top entries and links to its full list. All of it is in [`index.json`](index.json) (for programs and agents) and [`catalog.csv`](catalog.csv) (for a spreadsheet).",
        "Search it without an account: `python3 scripts/query_directory.py --help`.",
        "",
    ]
    featured = [f for f in grid.get("featured", []) if str(f.get("repo") or "").lower() in by_key]
    if featured:
        md.append("## Start here")
        md.append("")
        md.append("Ten that are worth your first hour, and why.")
        md.append("")
        for num, f in enumerate(featured, start=1):
            e = by_key[str(f["repo"]).lower()]
            md.append(f"{num}. [{e['repo']}]({e['url']}): {f['why']}")
        md.append("")
    md.append("## Groups")
    md.append("")
    md.append("| Group | Repositories | Full list |")
    md.append("| :--- | ---: | :--- |")
    for cat in grid["categories"]:
        cat_id = str(cat["id"])
        md.append(f"| [{cat['label']}](#{cat_id}) | {len(by_cat[cat_id])} | [groups/{cat_id}.md](groups/{cat_id}.md) |")
    md.append("")
    md.append("A repository can sit in more than one group.")
    md.append("")
    groups_dir = root_dir / "groups"
    groups_dir.mkdir(exist_ok=True)
    for cat in grid["categories"]:
        cat_id = str(cat["id"])
        cat_label = str(cat["label"])
        rows = by_cat[cat_id]
        md.append(f'<a id="{cat_id}"></a>')
        md.append(f"## {cat_label} ({len(rows)} total)")
        md.extend(_table(rows[:preview_cap]))
        md.append("")
        if len(rows) > preview_cap:
            md.append(f"[All {len(rows)} in this group](groups/{cat_id}.md)")
            md.append("")
        page = [f"# {cat_label}", "", f"All {len(rows)} repositories of this group, sorted by stars. Refreshed on `{today}`. [Back to the overview](../README.md)", ""]
        page.extend(_table(rows))
        (groups_dir / f"{cat_id}.md").write_text("\n".join(page) + "\n", encoding="utf-8")

    md += [
        "---",
        "## How the list is kept",
        f"A daily run searches GitHub and adds what it finds. Nothing is dropped because a search did not show it. Each run also looks again at some older entries. Repositories that are archived or no longer exist ({not_listed} today) stay in `index.json` with a `status`, and are left out of these pages. A run that would shrink the list by more than {_param(grid, 'max_shrink_percent')} percent stops and writes nothing.",
        "",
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
        "listed_repositories": len(listed),
        "categories_count": len(grid["categories"]),
        "errors_count": len(errors),
        "preserved_from_previous": preserved_count,
        "rechecked_this_run": rechecked,
        "updated_at": index_payload["updated_at"],
    }


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    grid = json.loads((root / "config" / "index_grid.json").read_text(encoding="utf-8"))
    try:
        summary = build_directory(root, grid)
    except ShrinkRefused as exc:
        print(f"STOPPED: {exc}")
        return 1
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
