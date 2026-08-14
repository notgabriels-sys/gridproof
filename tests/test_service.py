from pathlib import Path

from gridproof import config, service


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


def load(tmp_path: Path, content: str):
    path = tmp_path / "gridproof.toml"
    path.write_text(content, encoding="utf-8")
    return config.load_spec(path)


def test_assessment_calculates_declared_inner_area_and_column_width(tmp_path: Path) -> None:
    assessment = service.assess(load(tmp_path, example_spec()))

    cover = assessment.guides[0]
    assert assessment.status == "incomplete"
    assert assessment.unresolved_canvas_ids == ("story-portrait",)
    assert (cover.inner_width_px, cover.inner_height_px) == (2640, 2640)
    assert cover.column_width_px == 192.5


def test_assessment_is_declared_when_every_canvas_is_locked(tmp_path: Path) -> None:
    spec = load(tmp_path, example_spec().replace('state = "draft"', 'state = "locked"'))

    assessment = service.assess(spec)

    assert assessment.status == "declared"
    assert assessment.unresolved_canvas_ids == ()
