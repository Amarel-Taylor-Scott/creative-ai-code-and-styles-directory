"""Stdlib-only validator for directory index schema, CSV formula safety, text hygiene, and optional link probes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

EM_DASH = "\u2014"
TOKEN_RE = re.compile(r"[a-z0-9]+")


def _param_int(grid: Dict[str, Any], key: str) -> int:
    axis = grid["parameters"][key]
    val = int(axis["active"])
    if val < int(axis["low"]) or val > int(axis["high"]):
        raise ValueError(f"axis_out_of_bounds:{key}")
    return val


def _param_float(grid: Dict[str, Any], key: str) -> float:
    axis = grid["parameters"][key]
    val = float(axis["active"])
    if val < float(axis["low"]) or val > float(axis["high"]):
        raise ValueError(f"axis_out_of_bounds:{key}")
    return val


def _param_choice(grid: Dict[str, Any], key: str) -> List[Any]:
    axis = grid["parameters"][key]
    active = list(axis["active"])
    allowed_values = axis.get("values", [])
    if allowed_values and active not in allowed_values:
        raise ValueError(f"axis_choice_invalid:{key}")
    return active


def is_valid_https_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    text = value.strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    parsed = urllib.parse.urlsplit(text)
    return parsed.scheme == "https" and bool(parsed.netloc)


def validate_index_schema(
    index_path: Path,
    required_keys: Sequence[str],
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    urls: List[str] = []
    if not index_path.is_file():
        return [f"missing_file:{index_path.name}"], urls
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"invalid_json:{index_path.name}:{type(exc).__name__}"], urls
    if not isinstance(payload, dict):
        return [f"invalid_root_type:{index_path.name}"], urls
    entries = payload.get("entries")
    if not isinstance(entries, list) or not entries:
        return ["entries_empty_or_invalid"], urls

    seen_repos: set[str] = set()
    seen_urls: set[str] = set()
    for idx, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            errors.append(f"entry_not_object:row={idx}")
            continue
        for key in required_keys:
            val = entry.get(key)
            if key == "categories":
                if not isinstance(val, list) or not val or not all(isinstance(c, str) and c.strip() for c in val):
                    errors.append(f"missing_or_invalid_key:row={idx}:key={key}")
            elif not isinstance(val, str) or not val.strip():
                errors.append(f"missing_or_invalid_key:row={idx}:key={key}")

        repo_raw = entry.get("repo")
        if isinstance(repo_raw, str) and repo_raw.strip():
            repo_norm = repo_raw.strip().lower()
            if repo_norm in seen_repos:
                errors.append(f"duplicate_repo:row={idx}:repo={repo_raw.strip()}")
            else:
                seen_repos.add(repo_norm)

        url_raw = entry.get("url")
        if isinstance(url_raw, str) and url_raw.strip():
            url_clean = url_raw.strip()
            if not is_valid_https_url(url_clean):
                errors.append(f"invalid_https_url:row={idx}:url={url_clean}")
            url_norm = url_clean.rstrip("/").lower()
            if url_norm in seen_urls:
                errors.append(f"duplicate_url:row={idx}:url={url_clean}")
            else:
                seen_urls.add(url_norm)
                if is_valid_https_url(url_clean):
                    urls.append(url_clean)
    return errors, urls


def validate_csv_safety(csv_path: Path, formula_prefixes: Sequence[str]) -> List[str]:
    errors: List[str] = []
    if not csv_path.is_file():
        return [f"missing_file:{csv_path.name}"]
    prefixes = tuple(str(p) for p in formula_prefixes)
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        return [f"invalid_csv:{csv_path.name}:{type(exc).__name__}"]
    if not rows:
        return [f"empty_csv:{csv_path.name}"]
    if len(rows) <= 1:
        return [f"csv_missing_data_rows:{csv_path.name}"]
    for row_num, row in enumerate(rows, start=1):
        for col_num, cell in enumerate(row, start=1):
            if cell and any(cell.startswith(prefix) for prefix in prefixes):
                errors.append(f"csv_unsafe_formula:row={row_num}:col={col_num}")
    return errors


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_text_hygiene(
    root_dir: Path,
    checked_files: Sequence[str],
    forbidden_hashes: Sequence[Dict[str, str]],
    forbidden_substrings: Sequence[str],
    ngram_widths: Sequence[int],
) -> List[str]:
    errors: List[str] = []
    digest_to_labels: Dict[str, List[str]] = {}
    for item in forbidden_hashes:
        digest = str(item.get("sha256") or "").strip().lower()
        label = str(item.get("label") or "forbidden_token").strip()
        if digest:
            digest_to_labels.setdefault(digest, []).append(label)
    lowered_subs = [str(s).lower() for s in forbidden_substrings if str(s)]
    widths = [int(w) for w in ngram_widths if int(w) > 0]

    for rel_name in checked_files:
        path = root_dir / rel_name
        if not path.is_file():
            errors.append(f"missing_file:{rel_name}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"unreadable_file:{rel_name}:{type(exc).__name__}")
            continue
        if EM_DASH in text:
            errors.append(f"em_dash_detected:{rel_name}")
        low_text = text.lower()
        for sub in lowered_subs:
            if sub in low_text:
                errors.append(f"forbidden_substring:{rel_name}:{sub}")
        if digest_to_labels and widths:
            tokens = TOKEN_RE.findall(low_text)
            tok_count = len(tokens)
            flagged_labels: set[str] = set()
            for width in widths:
                if width > tok_count:
                    continue
                for start in range(tok_count - width + 1):
                    window = tokens[start : start + width]
                    candidates = (" ".join(window), "".join(window)) if width > 1 else (window[0],)
                    for candidate in candidates:
                        for label in digest_to_labels.get(_sha256_hex(candidate), ()):
                            if label not in flagged_labels:
                                flagged_labels.add(label)
                                errors.append(f"forbidden_token:{rel_name}:{label}")
    return errors


def _probe_single_url(
    url: str,
    *,
    timeout_s: int,
    min_ok_status: int,
    max_ok_status: int,
    get_fallback_statuses: Sequence[int],
    opener: Callable[..., Any],
) -> Optional[str]:
    base_headers = {"User-Agent": "creative-code-styles-directory-validator/1.0"}
    head_req = urllib.request.Request(url, headers=base_headers, method="HEAD")
    try:
        with opener(head_req, timeout=timeout_s) as resp:
            raw_status = getattr(resp, "status", None)
            status = int(resp.getcode() if raw_status is None else raw_status)
    except urllib.error.HTTPError as exc:
        if int(exc.code) in get_fallback_statuses:
            get_headers = dict(base_headers)
            get_headers["Range"] = "bytes=0-0"
            get_req = urllib.request.Request(url, headers=get_headers, method="GET")
            try:
                with opener(get_req, timeout=timeout_s) as resp:
                    raw_status = getattr(resp, "status", None)
                    status = int(resp.getcode() if raw_status is None else raw_status)
            except (urllib.error.URLError, TimeoutError, OSError) as get_exc:
                return f"link_probe_failed:{url}:{type(get_exc).__name__}"
        else:
            return f"link_http_error:{url}:status={exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return f"link_probe_failed:{url}:{type(exc).__name__}"
    if status < min_ok_status or status > max_ok_status:
        return f"link_status_out_of_range:{url}:status={status}"
    return None


def check_urls(
    urls: Sequence[str],
    *,
    timeout_s: int,
    delay_s: float,
    min_ok_status: int,
    max_ok_status: int,
    get_fallback_statuses: Sequence[int],
    opener: Optional[Callable[..., Any]] = None,
) -> List[str]:
    use_opener = opener or urllib.request.urlopen
    errors: List[str] = []
    for idx, url in enumerate(urls):
        if idx > 0 and delay_s > 0.0 and opener is None:
            time.sleep(delay_s)
        err = _probe_single_url(
            url,
            timeout_s=timeout_s,
            min_ok_status=min_ok_status,
            max_ok_status=max_ok_status,
            get_fallback_statuses=get_fallback_statuses,
            opener=use_opener,
        )
        if err:
            errors.append(err)
    return errors


def validate_directory(
    root_dir: Path,
    grid: Dict[str, Any],
    *,
    check_links: bool = False,
    opener: Optional[Callable[..., Any]] = None,
) -> Dict[str, Any]:
    required_keys = [str(k) for k in _param_choice(grid, "required_entry_keys")]
    formula_prefixes = [str(p) for p in _param_choice(grid, "csv_formula_prefixes")]
    checked_files = [str(f) for f in _param_choice(grid, "checked_text_files")]
    ngram_widths = [int(w) for w in _param_choice(grid, "forbidden_check_ngram_widths")]
    forbidden_hashes = list(grid.get("forbidden_token_sha256", []))
    forbidden_substrings = [str(s) for s in grid.get("forbidden_substrings", [])]

    schema_errors, urls = validate_index_schema(root_dir / "index.json", required_keys)
    csv_errors = validate_csv_safety(root_dir / "catalog.csv", formula_prefixes)
    hygiene_errors = validate_text_hygiene(
        root_dir,
        checked_files,
        forbidden_hashes,
        forbidden_substrings,
        ngram_widths,
    )
    link_errors: List[str] = []
    urls_probed = 0
    if check_links:
        timeout_s = _param_int(grid, "http_timeout_seconds")
        delay_s = _param_float(grid, "link_check_delay_seconds")
        min_ok = _param_int(grid, "link_check_min_ok_status")
        max_ok = _param_int(grid, "link_check_max_ok_status")
        fallback = [int(code) for code in _param_choice(grid, "link_check_get_fallback_statuses")]
        link_errors = check_urls(
            urls,
            timeout_s=timeout_s,
            delay_s=delay_s,
            min_ok_status=min_ok,
            max_ok_status=max_ok,
            get_fallback_statuses=fallback,
            opener=opener,
        )
        urls_probed = len(urls)

    errors = schema_errors + csv_errors + hygiene_errors + link_errors
    return {
        "ok": not errors,
        "unique_urls_found": len(urls),
        "urls_probed": urls_probed,
        "errors_count": len(errors),
        "errors": errors,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Validate directory index schema, CSV safety, and text hygiene.")
    parser.add_argument("--root", type=Path, default=default_root, help="Directory root containing index.json, catalog.csv, README.md")
    parser.add_argument("--grid", type=Path, default=None, help="Path to grid JSON config")
    parser.add_argument("--check-links", action="store_true", help="Politely HEAD-probe unique HTTPS URLs (default: off)")
    args = parser.parse_args(list(argv) if argv is not None else None)

    grid_path = args.grid if args.grid is not None else args.root / "config" / "index_grid.json"
    grid = json.loads(grid_path.read_text(encoding="utf-8"))
    summary = validate_directory(args.root, grid, check_links=bool(args.check_links))
    print(json.dumps(summary))
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
