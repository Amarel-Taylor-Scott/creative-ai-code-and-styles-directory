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
