from pathlib import Path

from gridproof import cli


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


def test_check_returns_incomplete_for_declared_draft_canvases(tmp_path: Path, capsys) -> None:
    result = cli.main(["check", str(write_spec(tmp_path, example_spec()))])

    captured = capsys.readouterr()
    assert result == 2
    assert "Declared status: INCOMPLETE" in captured.out
    assert "Draft canvases: story-portrait" in captured.out
    assert "No artwork, type, logos, pixels, accessibility, print finishing" in captured.out


def test_build_returns_declared_and_writes_a_local_guide_bundle(tmp_path: Path, capsys) -> None:
    path = write_spec(tmp_path, example_spec().replace('state = "draft"', 'state = "locked"'))
    output = tmp_path / "grid-review"

    result = cli.main(["build", str(path), "--output", str(output)])

    captured = capsys.readouterr()
    assert result == 0
    assert "Wrote local grid review" in captured.out
    assert "Declared status: DECLARED" in captured.out
    assert (output / "GRID_GUIDES.svg").is_file()


def test_missing_spec_path_returns_an_operational_error(tmp_path: Path, capsys) -> None:
    result = cli.main(["check", str(tmp_path / "missing.toml")])

    captured = capsys.readouterr()
    assert result == 1
    assert "gridproof:" in captured.err
