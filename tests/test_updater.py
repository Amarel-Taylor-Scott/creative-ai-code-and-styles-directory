import ast
import json
from pathlib import Path

ALLOWED_NUMBERS = {0, 1, -1, 0.0, 1.0}


def test_zero_hardcoded_numeric_literals_ast_gate():
    script = Path(__file__).parent.parent / "scripts" / "update_index.py"
    tree = ast.parse(script.read_text(encoding="utf-8"))
    offenders = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if node.value not in ALLOWED_NUMBERS:
                offenders.append(f"{script.name}:{node.lineno}:{node.value}")
    assert not offenders, f"Hardcoded numeric literals found: {offenders}"


def test_index_grid_has_all_six_categories():
    grid = json.loads((Path(__file__).parent.parent / "config" / "index_grid.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in grid["categories"]}
    assert ids == {
        "game_design",
        "ai_code",
        "ai_animation",
        "videos_as_code",
        "stick_figure_styles",
        "visual_and_3d_styles",
    }


def test_csv_formula_neutralization_and_stale_preserve(tmp_path, monkeypatch):
    import sys
    import urllib.error

    sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
    import update_index

    assert update_index._csv_safe("=cmd|' /C calc'!A0") == "'=cmd|' /C calc'!A0"
    assert update_index._csv_safe("@SUM(A1:A2)") == "'@SUM(A1:A2)"
    assert update_index._csv_safe("normal-repo") == "normal-repo"

    prev_index = {
        "entries": [
            {
                "id": "org/kept-repo",
                "repo": "org/kept-repo",
                "categories": ["ai_animation"],
                "url": "https://github.com/org/kept-repo",
                "raw_readme_url": "https://raw.githubusercontent.com/org/kept-repo/main/README.md",
                "stars": 120,
                "forks": 10,
                "language": "Python",
                "spdx_id": "MIT",
                "pushed_at": "2026-12-01",
                "topics": ["animation"],
                "description": "=formula-test",
                "verified_date": "2026-12-01",
            }
        ]
    }
    (tmp_path / "index.json").write_text(json.dumps(prev_index), encoding="utf-8")
    grid = json.loads((Path(__file__).parent.parent / "config" / "index_grid.json").read_text(encoding="utf-8"))

    def _fail_fetch(_q, _p, _t):
        raise urllib.error.URLError("rate limited")

    monkeypatch.setattr(update_index, "_fetch_query", _fail_fetch)
    summary = update_index.build_directory(tmp_path, grid)
    assert summary["preserved_from_previous"] == 1
    out_idx = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    assert out_idx["entries"][0]["stale_preserved"] is True
    csv_text = (tmp_path / "catalog.csv").read_text(encoding="utf-8")
    assert "'=formula-test" in csv_text
    assert ",MIT," in csv_text
