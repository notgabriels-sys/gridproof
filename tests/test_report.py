import csv
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from gridproof import config, report, service


def example_spec(tmp_path: Path):
    path = tmp_path / "gridproof.toml"
    path.write_text(
        """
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
""".strip(),
        encoding="utf-8",
    )
    spec = config.load_spec(path)
    return spec, service.assess(spec)


def test_rendered_markdown_and_svg_keep_declared_geometry_and_review_state_visible(
    tmp_path: Path,
) -> None:
    spec, assessment = example_spec(tmp_path)

    markdown = report.render_markdown(spec, assessment)
    svg = report.render_svg(spec, assessment)

    assert "# Example visual layout guides" in markdown
    assert "**Declared status:** INCOMPLETE" in markdown
    assert "`cover-square`" in markdown
    assert "192.5000 px" in markdown
    assert "does not inspect or alter artwork" in markdown
    assert "cover-square" in svg
    assert "story-portrait" in svg
    assert "OPEN" in svg
    assert "<script" not in svg
    ET.fromstring(svg)


def test_write_bundle_exports_guide_tables_static_svg_and_content_manifest(tmp_path: Path) -> None:
    spec, assessment = example_spec(tmp_path)
    output = tmp_path / "grid-review"

    bundle = report.write_bundle(spec, assessment, output)

    assert {path.name for path in bundle.files} == {
        "GRID_SPEC.md",
        "canvas-guides.csv",
        "GRID_GUIDES.svg",
    }
    guides = list(csv.DictReader((output / "canvas-guides.csv").open(encoding="utf-8")))
    assert guides[0]["canvas_id"] == "cover-square"
    assert guides[0]["column_width_px"] == "192.5000"
    ET.parse(output / "GRID_GUIDES.svg")

    manifest = json.loads(bundle.manifest_path.read_text(encoding="utf-8"))
    assert manifest["declared_status"] == "incomplete"
    assert (
        manifest["files"][0]["sha256"]
        == hashlib.sha256((output / "GRID_SPEC.md").read_bytes()).hexdigest()
    )
    assert str(tmp_path) not in bundle.manifest_path.read_text(encoding="utf-8")


def test_write_bundle_refuses_to_replace_an_existing_directory(tmp_path: Path) -> None:
    spec, assessment = example_spec(tmp_path)
    output = tmp_path / "grid-review"

    report.write_bundle(spec, assessment, output)

    with pytest.raises(FileExistsError, match="output directory already exists"):
        report.write_bundle(spec, assessment, output)
