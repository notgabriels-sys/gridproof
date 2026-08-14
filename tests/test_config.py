from pathlib import Path

import pytest

from gridproof import config


def example_spec() -> str:
    return """
[setup]
title = "Example visual layout guides"
project = "Example Artist"
requirements_basis = "Fictional art-direction declarations for local review only."

[[canvases]]
position = 1
id = "cover-square"
label = "Fictional square cover"
width_px = 3000
height_px = 3000
margin_top_px = 180
margin_right_px = 180
margin_bottom_px = 180
margin_left_px = 180
columns = 12
gutter_px = 30
state = "locked"

[[canvases]]
position = 2
id = "story-portrait"
label = "Fictional portrait story"
width_px = 1080
height_px = 1920
margin_top_px = 200
margin_right_px = 90
margin_bottom_px = 200
margin_left_px = 90
columns = 6
gutter_px = 20
state = "draft"
""".strip()


def write_spec(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "gridproof.toml"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_ordered_declared_canvas_geometry(tmp_path: Path) -> None:
    spec = config.load_spec(write_spec(tmp_path, example_spec()))

    assert spec.setup.title == "Example visual layout guides"
    assert [canvas.id for canvas in spec.canvases] == ["cover-square", "story-portrait"]
    assert [(canvas.width_px, canvas.height_px) for canvas in spec.canvases] == [
        (3000, 3000),
        (1080, 1920),
    ]


def test_rejects_margins_that_leave_no_declared_inner_canvas(tmp_path: Path) -> None:
    content = example_spec().replace("margin_left_px = 180", "margin_left_px = 2820", 1)

    with pytest.raises(
        ValueError, match="canvas horizontal margins must leave positive inner width"
    ):
        config.load_spec(write_spec(tmp_path, content))


def test_rejects_gutters_that_leave_no_space_for_columns(tmp_path: Path) -> None:
    content = example_spec().replace("gutter_px = 30", "gutter_px = 500", 1)

    with pytest.raises(ValueError, match="canvas gutters leave no positive column width"):
        config.load_spec(write_spec(tmp_path, content))


def test_requires_contiguous_canvas_positions(tmp_path: Path) -> None:
    content = example_spec().replace("position = 2", "position = 3", 1)

    with pytest.raises(ValueError, match="canvas positions must be contiguous"):
        config.load_spec(write_spec(tmp_path, content))
