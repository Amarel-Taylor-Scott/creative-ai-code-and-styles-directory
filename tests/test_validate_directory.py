import ast
import csv
import hashlib
import json
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_directory  # noqa: E402

ALLOWED_NUMBERS = {0, 1, -1, 0.0, 1.0}


def _load_grid():
    return json.loads((ROOT / "config" / "index_grid.json").read_text(encoding="utf-8"))


def _write_valid_fixture(target: Path) -> None:
    entries = [
        {
            "repo": "org/alpha",
            "url": "https://github.com/org/alpha",
            "categories": ["game_design"],
            "spdx_id": "MIT",
        },
        {
            "repo": "org/beta",
            "url": "https://github.com/org/beta",
            "categories": ["ai_animation"],
            "spdx_id": "Apache-2.0",
        },
    ]
    (target / "index.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
    with (target / "catalog.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["repo", "url", "spdx_id", "description"])
        w.writerow(["org/alpha", "https://github.com/org/alpha", "MIT", "Safe text"])
        w.writerow(["org/beta", "https://github.com/org/beta", "Apache-2.0", "'=escaped-formula"])
    (target / "README.md").write_text("# Sample Directory\nClean text.\n", encoding="utf-8")


def test_all_scripts_zero_hardcoded_numeric_literals():
    offenders = []
    for script in sorted((ROOT / "scripts").glob("*.py")):
        tree = ast.parse(script.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in ALLOWED_NUMBERS:
                    offenders.append(f"{script.name}:{node.lineno}:{node.value}")
    assert not offenders, f"Hardcoded numeric literals found: {offenders}"


def test_real_repo_files_pass_validation():
    grid = _load_grid()
    result = validate_directory.validate_directory(ROOT, grid, check_links=False)
    assert result["ok"] is True, f"Unexpected validation errors: {result['errors']}"
    assert result["unique_urls_found"] > 0
    assert result["urls_probed"] == 0


def test_duplicate_url_and_repo_fail(tmp_path):
    grid = _load_grid()
    _write_valid_fixture(tmp_path)
    idx_path = tmp_path / "index.json"
    payload = json.loads(idx_path.read_text(encoding="utf-8"))
    payload["entries"][1]["url"] = "https://github.com/org/alpha/"
    payload["entries"][1]["repo"] = "org/alpha"
    idx_path.write_text(json.dumps(payload), encoding="utf-8")

    result = validate_directory.validate_directory(tmp_path, grid)
    assert result["ok"] is False
    assert any(err.startswith("duplicate_url:") for err in result["errors"])
    assert any(err.startswith("duplicate_repo:") for err in result["errors"])


def test_unsafe_csv_formula_fails(tmp_path):
    grid = _load_grid()
    _write_valid_fixture(tmp_path)
    with (tmp_path / "catalog.csv").open("a", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow(["org/gamma", "https://github.com/org/gamma", "MIT", "=cmd|' /C calc'!A0"])

    result = validate_directory.validate_directory(tmp_path, grid)
    assert result["ok"] is False
    assert any(err.startswith("csv_unsafe_formula:") for err in result["errors"])


def test_em_dash_and_forbidden_token_fail(tmp_path):
    grid = _load_grid()
    _write_valid_fixture(tmp_path)
    synthetic_digest = hashlib.sha256(b"disallowed sample").hexdigest()
    grid["forbidden_token_sha256"] = [{"label": "synthetic_brand", "sha256": synthetic_digest}]
    (tmp_path / "README.md").write_text("# Sample\nBad \u2014 dash and Disallowed-Sample.\n", encoding="utf-8")

    result = validate_directory.validate_directory(tmp_path, grid)
    assert result["ok"] is False
    assert "em_dash_detected:README.md" in result["errors"]
    assert "forbidden_token:README.md:synthetic_brand" in result["errors"]


def test_invalid_scheme_and_missing_required_key_fail(tmp_path):
    grid = _load_grid()
    _write_valid_fixture(tmp_path)
    payload = {
        "entries": [
            {"repo": "org/http-only", "url": "http://example.com/a", "categories": [], "spdx_id": ""}
        ]
    }
    (tmp_path / "index.json").write_text(json.dumps(payload), encoding="utf-8")

    result = validate_directory.validate_directory(tmp_path, grid)
    assert result["ok"] is False
    assert any(err.startswith("invalid_https_url:") for err in result["errors"])
    assert any("key=categories" in err for err in result["errors"])
    assert any("key=spdx_id" in err for err in result["errors"])


def test_check_links_head_with_get_fallback(tmp_path):
    grid = _load_grid()
    _write_valid_fixture(tmp_path)
    seen_methods = []

    class _FakeResp:
        def __init__(self, status):
            self.status = status

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def _fake_opener(req, timeout):
        seen_methods.append((req.full_url, req.get_method()))
        if req.full_url.endswith("/beta") and req.get_method() == "HEAD":
            raise urllib.error.HTTPError(req.full_url, 405, "Method Not Allowed", hdrs=None, fp=None)
        return _FakeResp(200)

    result = validate_directory.validate_directory(tmp_path, grid, check_links=True, opener=_fake_opener)
    assert result["ok"] is True
    assert result["urls_probed"] == 2
    assert ("https://github.com/org/alpha", "HEAD") in seen_methods
    assert ("https://github.com/org/beta", "HEAD") in seen_methods
    assert ("https://github.com/org/beta", "GET") in seen_methods
