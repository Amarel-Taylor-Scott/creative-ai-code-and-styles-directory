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


def _grid():
    return json.loads((Path(__file__).parent.parent / "config" / "index_grid.json").read_text(encoding="utf-8"))


def _entry(name, stars, cats=("game_design",), **more):
    row = {
        "id": name, "repo": name, "categories": list(cats), "url": f"https://github.com/{name}",
        "stars": stars, "forks": 0, "language": "Python", "spdx_id": "MIT", "pushed_at": "2026-12-01",
        "topics": [], "description": "kept", "verified_date": "2026-12-01",
    }
    row.update(more)
    return row


def _api_item(name, stars, archived=False):
    return {
        "full_name": name, "html_url": f"https://github.com/{name}", "stargazers_count": stars,
        "forks_count": 1, "language": "Rust", "license": {"spdx_id": "MIT"}, "pushed_at": "2026-12-30T00:00:00Z",
        "topics": [], "description": "fresh", "default_branch": "main", "archived": archived,
    }


def _load_updater():
    import sys

    sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
    import update_index

    return update_index


def test_a_search_that_finds_little_does_not_wipe_the_list(tmp_path, monkeypatch):
    """The fault of 2026-12-21: 706 hand-added entries were replaced by the 86 the searches showed."""
    update_index = _load_updater()
    many = [_entry(f"org/repo-{n}", 1000 - n) for n in range(60)]
    (tmp_path / "index.json").write_text(json.dumps({"entries": many}), encoding="utf-8")
    monkeypatch.setattr(update_index, "_fetch_query", lambda _q, _p, _t: [_api_item("org/repo-0", 5000), _api_item("new/one", 300)])
    monkeypatch.setattr(update_index, "_fetch_repo", lambda name, _t: _api_item(name, 77))
    summary = update_index.build_directory(tmp_path, _grid())
    out = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    names = {e["repo"] for e in out["entries"]}
    assert summary["total_repositories"] == 61
    assert {e["repo"] for e in many} <= names and "new/one" in names
    newest = next(e for e in out["entries"] if e["repo"] == "org/repo-0")
    assert newest["stars"] == 5000 and newest["description"] == "fresh"
    assert (tmp_path / "groups" / "game_design.md").is_file()
    assert "## Groups" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_gone_and_archived_stay_in_the_data_and_leave_the_page(tmp_path, monkeypatch):
    import urllib.error

    update_index = _load_updater()
    rows = [_entry(f"org/repo-{n}", 1000 - n) for n in range(40)]
    (tmp_path / "index.json").write_text(json.dumps({"entries": rows}), encoding="utf-8")
    monkeypatch.setattr(update_index, "_fetch_query", lambda _q, _p, _t: [])

    def _look(name, _t):
        if name == "org/repo-3":
            raise urllib.error.HTTPError("u", 404, "Not Found", None, None)
        return _api_item(name, 10, archived=(name == "org/repo-4"))

    monkeypatch.setattr(update_index, "_fetch_repo", _look)
    update_index.build_directory(tmp_path, _grid())
    out = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    status = {e["repo"]: e.get("status") for e in out["entries"]}
    assert len(out["entries"]) == 40
    assert status["org/repo-3"] == "gone" and status["org/repo-4"] == "archived"
    assert out["listed_repositories"] == 38
    page = (tmp_path / "groups" / "game_design.md").read_text(encoding="utf-8")
    assert "org/repo-3]" not in page and "org/repo-4]" not in page and "org/repo-5]" in page


def test_a_run_that_would_shrink_the_page_stops_and_writes_nothing(tmp_path, monkeypatch):
    import urllib.error

    import pytest

    update_index = _load_updater()
    rows = [_entry(f"org/repo-{n}", 1000 - n) for n in range(40)]
    before = json.dumps({"entries": rows})
    (tmp_path / "index.json").write_text(before, encoding="utf-8")
    monkeypatch.setattr(update_index, "_fetch_query", lambda _q, _p, _t: [])

    def _all_gone(_name, _t):
        raise urllib.error.HTTPError("u", 404, "Not Found", None, None)

    monkeypatch.setattr(update_index, "_fetch_repo", _all_gone)
    monkeypatch.delenv("DIRECTORY_ALLOW_SHRINK", raising=False)
    with pytest.raises(update_index.ShrinkRefused) as stopped:
        update_index.build_directory(tmp_path, _grid())
    assert "Nothing was written" in str(stopped.value)
    assert (tmp_path / "index.json").read_text(encoding="utf-8") == before
    assert not (tmp_path / "README.md").exists()


def test_an_unreadable_index_stops_the_run(tmp_path, monkeypatch):
    import pytest

    update_index = _load_updater()
    (tmp_path / "index.json").write_text("{ broken", encoding="utf-8")
    monkeypatch.setattr(update_index, "_fetch_query", lambda _q, _p, _t: [_api_item("new/one", 300)])
    with pytest.raises(update_index.ShrinkRefused):
        update_index.build_directory(tmp_path, _grid())
    assert (tmp_path / "index.json").read_text(encoding="utf-8") == "{ broken"
