"""Stdlib-only offline search, SPDX license regime classifier, and star-tier filter over index.json."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

ROOT_DIR = Path(__file__).resolve().parents[1]


def load_grid(grid_path: Optional[str | Path] = None) -> Dict[str, Any]:
    path = Path(grid_path) if grid_path else ROOT_DIR / "config" / "index_grid.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_index(index_path: Optional[str | Path] = None) -> Dict[str, Any]:
    path = Path(index_path) if index_path else ROOT_DIR / "index.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _axis(grid: Mapping[str, Any], key: str) -> Any:
    return grid["parameters"][key]["active"]


def classify_spdx_regime(spdx_id: str, grid: Mapping[str, Any]) -> str:
    """Classify an SPDX identifier into permissive_foss, copyleft_foss, or unknown_or_custom."""
    clean = str(spdx_id or "UNKNOWN").strip()
    permissive = {str(x).upper() for x in _axis(grid, "permissive_spdx_ids")}
    copyleft = {str(x).upper() for x in _axis(grid, "copyleft_spdx_ids")}
    upper = clean.upper()
    if upper in permissive:
        return "permissive_foss"
    if upper in copyleft:
        return "copyleft_foss"
    return "unknown_or_custom"


def classify_star_tier(stars: int, grid: Mapping[str, Any]) -> str:
    """Classify repository star count into novel, rising, or popular tiers using grid bounds."""
    novel_max = int(_axis(grid, "novel_tier_max_stars"))
    rising_max = int(_axis(grid, "rising_tier_max_stars"))
    val = int(stars or 0)
    if val <= novel_max:
        return "novel"
    if val <= rising_max:
        return "rising"
    return "popular"


def enrich_entry(entry: Mapping[str, Any], grid: Mapping[str, Any]) -> Dict[str, Any]:
    out = dict(entry)
    spdx = str(out.get("spdx_id") or "UNKNOWN")
    stars = int(out.get("stars") or 0)
    regime = classify_spdx_regime(spdx, grid)
    out["license_regime"] = regime
    out["is_verified_foss"] = regime in ("permissive_foss", "copyleft_foss")
    out["star_tier"] = classify_star_tier(stars, grid)
    return out


def search_entries(
    index_payload: Mapping[str, Any],
    grid: Mapping[str, Any],
    *,
    query: str = "",
    category: str = "",
    language: str = "",
    license_regime: str = "",
    foss_only: bool = False,
    star_tier: str = "",
    min_stars: Optional[int] = None,
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Filter and rank directory entries deterministically with zero network calls."""
    default_lim = int(_axis(grid, "default_search_limit"))
    max_lim = int(_axis(grid, "max_search_limit"))
    eff_limit = default_lim if limit is None else max(1, min(int(limit), max_lim))

    q_terms = [tok.lower() for tok in str(query or "").split() if tok.strip()]
    cat_norm = str(category or "").strip().lower()
    lang_norm = str(language or "").strip().lower()
    reg_norm = str(license_regime or "").strip().lower()
    tier_norm = str(star_tier or "").strip().lower()

    entries = index_payload.get("entries", [])
    if not isinstance(entries, list):
        return []

    matched: List[Dict[str, Any]] = []
    for raw in entries:
        if not isinstance(raw, Mapping):
            continue
        if str(raw.get("status") or "active") != "active":
            continue  # archived or gone: kept in the data, not offered in a search
        item = enrich_entry(raw, grid)
        stars = int(item.get("stars") or 0)
        if min_stars is not None and stars < int(min_stars):
            continue
        if foss_only and not item["is_verified_foss"]:
            continue
        if reg_norm and item["license_regime"].lower() != reg_norm:
            continue
        if tier_norm and item["star_tier"].lower() != tier_norm:
            continue
        if lang_norm and str(item.get("language") or "").strip().lower() != lang_norm:
            continue
        cats = [str(c).lower() for c in (item.get("categories") or [])]
        vertical = str(item.get("vertical") or "").lower()
        if cat_norm and (cat_norm not in cats and cat_norm != vertical):
            continue
        if q_terms:
            haystack = " ".join(
                [
                    str(item.get("repo") or ""),
                    str(item.get("description") or ""),
                    str(item.get("language") or ""),
                    " ".join(str(t) for t in (item.get("topics") or [])),
                    " ".join(cats),
                    vertical,
                ]
            ).lower()
            if not all(term in haystack for term in q_terms):
                continue
        matched.append(item)

    matched.sort(key=lambda r: (-int(r.get("stars") or 0), str(r.get("repo") or "").lower()))
    return matched[:eff_limit]


def summarize_directory(index_payload: Mapping[str, Any], grid: Mapping[str, Any]) -> Dict[str, Any]:
    """Compute category, license-regime, and star-tier summary breakdowns."""
    entries = index_payload.get("entries", [])
    if not isinstance(entries, list):
        entries = []
    cat_counts: Counter[str] = Counter()
    reg_counts: Counter[str] = Counter()
    tier_counts: Counter[str] = Counter()

    for raw in entries:
        if not isinstance(raw, Mapping):
            continue
        item = enrich_entry(raw, grid)
        reg_counts[item["license_regime"]] += 1
        tier_counts[item["star_tier"]] += 1
        for c in item.get("categories") or []:
            cat_counts[str(c)] += 1

    return {
        "total_repositories": len(entries),
        "by_category": dict(sorted(cat_counts.items())),
        "by_license_regime": dict(sorted(reg_counts.items())),
        "by_star_tier": dict(sorted(tier_counts.items())),
    }


def get_repo_by_name(
    index_payload: Mapping[str, Any],
    grid: Mapping[str, Any],
    repo_name: str,
) -> Optional[Dict[str, Any]]:
    target = str(repo_name or "").strip().lower()
    if not target:
        return None
    for raw in index_payload.get("entries", []):
        if isinstance(raw, Mapping) and str(raw.get("repo") or "").strip().lower() == target:
            return enrich_entry(raw, grid)
    return None


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Search and filter creative-ai-code-and-styles-directory offline.")
    parser.add_argument("--query", default="", help="Space-separated search keywords.")
    parser.add_argument("--category", default="", help="Category or vertical slug filter.")
    parser.add_argument("--language", default="", help="Primary language filter (e.g. Python, GDScript, Rust).")
    parser.add_argument(
        "--license-regime",
        choices=("", "permissive_foss", "copyleft_foss", "unknown_or_custom"),
        default="",
        help="SPDX license regime filter.",
    )
    parser.add_argument("--foss-only", action="store_true", help="Exclude unknown/NOASSERTION licenses.")
    parser.add_argument("--star-tier", choices=("", "novel", "rising", "popular"), default="", help="Star tier filter.")
    parser.add_argument("--min-stars", type=int, default=None, help="Minimum star count.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum rows returned.")
    parser.add_argument("--summary", action="store_true", help="Emit category/license/star-tier summary counts.")
    parser.add_argument("--format", choices=("json", "jsonl", "markdown"), default="json", help="Output format.")
    parser.add_argument("--index", default=None, help="Optional path to index.json.")
    parser.add_argument("--grid", default=None, help="Optional path to config/index_grid.json.")
    args = parser.parse_args(argv)

    grid = load_grid(args.grid)
    idx = load_index(args.index)
    indent = int(_axis(grid, "json_indent_spaces"))

    if args.summary:
        print(json.dumps(summarize_directory(idx, grid), indent=indent, sort_keys=True))
        return 0

    rows = search_entries(
        idx,
        grid,
        query=args.query,
        category=args.category,
        language=args.language,
        license_regime=args.license_regime,
        foss_only=args.foss_only,
        star_tier=args.star_tier,
        min_stars=args.min_stars,
        limit=args.limit,
    )

    if args.format == "jsonl":
        for r in rows:
            print(json.dumps(r, sort_keys=True))
    elif args.format == "markdown":
        print("| Repository | Stars | Tier | Language | SPDX | Regime | URL |")
        print("| :--- | ---: | :--- | :--- | :--- | :--- | :--- |")
        for r in rows:
            print(
                f"| `{r['repo']}` | {r.get('stars', 0)} | `{r['star_tier']}` | `{r.get('language', '')}` | `{r.get('spdx_id', 'UNKNOWN')}` | `{r['license_regime']}` | {r.get('url', '')} |"
            )
    else:
        print(json.dumps({"count": len(rows), "results": rows}, indent=indent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
