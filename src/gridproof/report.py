"""Static visual guides and review tables for declared Gridproof geometry."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

from gridproof.config import GridSpec
from gridproof.service import Assessment, CanvasGuide


@dataclass(frozen=True)
class GridBundle:
    """Files written by one non-overwriting local grid-guide build."""

    output_path: Path
    files: tuple[Path, ...]
    manifest_path: Path


def markdown_cell(value: object) -> str:
    """Keep declared values inside one predictable Markdown table cell."""

    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def unresolved_text(ids: tuple[str, ...]) -> str:
    """Render open declared canvas IDs in a compact, stable form."""

    return ", ".join(f"`{identifier}`" for identifier in ids) or "None"


def guide_by_id(assessment: Assessment) -> dict[str, CanvasGuide]:
    """Index calculations by their declared canvas ID for report rendering."""

    return {guide.canvas_id: guide for guide in assessment.guides}


def render_markdown(spec: GridSpec, assessment: Assessment) -> str:
    """Render declared visual geometry and scope boundaries without platform claims."""

    guides = guide_by_id(assessment)
    lines = [
        f"# {spec.setup.title}",
        "",
        f"**Project (declared):** {spec.setup.project}  ",
        f"**Declared status:** {assessment.status.upper()}  ",
        f"**Draft canvases:** {unresolved_text(assessment.unresolved_canvas_ids)}",
        "",
        "## Declared canvas guides",
        "",
        "| # | ID | Canvas | Safe inner area | Grid | Column width | State |",
        "| ---: | --- | --- | --- | --- | ---: | --- |",
    ]
    for canvas in spec.canvases:
        guide = guides[canvas.id]
        lines.append(
            "| "
            + " | ".join(
                [
                    str(canvas.position),
                    f"`{markdown_cell(canvas.id)}`",
                    f"{canvas.width_px} × {canvas.height_px} px",
                    f"{guide.inner_width_px} × {guide.inner_height_px} px",
                    f"{canvas.columns} columns / {canvas.gutter_px}px gutter",
                    f"{guide.column_width_px:.4f} px",
                    markdown_cell(canvas.state),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Declaration basis",
            "",
            spec.setup.requirements_basis,
            "",
            "## Scope boundary",
            "",
            "Gridproof does not inspect or alter artwork, type, logos, pixels, accessibility, "
            "print finishing, platform rules, or release readiness. Margin and grid values are "
            "visual guides declared by a human, not evidence of a platform or printer requirement.",
            "",
        ]
    )
    return "\n".join(lines)


def state_colour(state: str) -> str:
    """Return a restrained state colour for the static visual guide."""

    return "#86A98B" if state == "locked" else "#D9A75A"


def svg_text(css_class: str, x: float, y: float, text: object, fill: str | None = None) -> str:
    """Render escaped static SVG text without embedding user values as markup."""

    fill_attribute = "" if fill is None else f' fill="{fill}"'
    return (
        f'<text class="{css_class}"{fill_attribute} x="{x:.3f}" y="{y:.3f}">'
        f"{escape(str(text))}</text>"
    )


def svg_rect(css_class: str, x: float, y: float, width: float, height: float) -> str:
    """Render one static SVG rectangle with predictable numeric coordinates."""

    return (
        f'<rect class="{css_class}" x="{x:.3f}" y="{y:.3f}" '
        f'width="{width:.3f}" height="{height:.3f}"/>'
    )


def render_svg(spec: GridSpec, assessment: Assessment) -> str:
    """Render declared canvases, safe areas, and column gutters as a static SVG."""

    guides = guide_by_id(assessment)
    canvas_rows = len(spec.canvases)
    height = 120 + canvas_rows * 440
    parts = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="1000" height="{height}" viewBox="0 0 1000 {height}">'
        ),
        "<style>",
        ".bg{fill:#17191C}",
        ".title{fill:#F1EEE7;font:600 24px Georgia,serif}",
        ".sub{fill:#BEB7AA;font:14px Arial,sans-serif}",
        ".id{fill:#F1EEE7;font:600 17px Arial,sans-serif}",
        ".meta{fill:#CFC8BD;font:14px Arial,sans-serif}",
        ".canvas{fill:#292D32;stroke:#D8D0C5;stroke-width:2}",
        ".safe{fill:none;stroke:#D9A75A;stroke-width:2}",
        ".column{fill:#86A98B;fill-opacity:.16;stroke:#86A98B;stroke-width:1}",
        ".note{fill:#AFA79B;font:12px Arial,sans-serif}",
        "</style>",
        f'<rect class="bg" width="1000" height="{height}"/>',
        svg_text("title", 52, 52, spec.setup.title),
        svg_text("sub", 52, 78, f"{spec.setup.project} · {assessment.status.upper()}"),
    ]

    for index, canvas in enumerate(spec.canvases):
        guide = guides[canvas.id]
        row_top = 110 + index * 440
        scale = min(520 / canvas.width_px, 360 / canvas.height_px)
        width = canvas.width_px * scale
        height_px = canvas.height_px * scale
        x = 410 + (520 - width) / 2
        y = row_top + (360 - height_px) / 2
        safe_x = x + canvas.margin_left_px * scale
        safe_y = y + canvas.margin_top_px * scale
        safe_width = guide.inner_width_px * scale
        safe_height = guide.inner_height_px * scale
        column_width = guide.column_width_px * scale
        gutter = canvas.gutter_px * scale
        colour = state_colour(canvas.state)
        row_state = "LOCKED" if canvas.state == "locked" else "OPEN"
        parts.extend(
            [
                svg_text("id", 52, row_top + 38, canvas.id),
                svg_text("meta", 52, row_top + 66, canvas.label),
                svg_text("meta", 52, row_top + 96, f"{canvas.width_px} × {canvas.height_px} px"),
                svg_text(
                    "meta",
                    52,
                    row_top + 122,
                    f"{canvas.columns} cols · {canvas.gutter_px}px gutter",
                ),
                svg_text("meta", 52, row_top + 148, f"{guide.column_width_px:.4f}px per column"),
                svg_text("id", 52, row_top + 182, row_state, colour),
                svg_rect("canvas", x, y, width, height_px),
                svg_rect("safe", safe_x, safe_y, safe_width, safe_height),
                svg_text("note", x, y - 10, "declared canvas"),
                svg_text("note", safe_x, safe_y - 8, "declared safe area"),
            ]
        )
        for column in range(canvas.columns):
            column_x = safe_x + column * (column_width + gutter)
            parts.append(svg_rect("column", column_x, safe_y, column_width, safe_height))

    parts.append("</svg>")
    return "\n".join(parts)


def guides_csv(spec: GridSpec, assessment: Assessment) -> str:
    """Return declared and derived guide values as a portable CSV table."""

    guides = guide_by_id(assessment)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "position",
            "canvas_id",
            "label",
            "width_px",
            "height_px",
            "margin_top_px",
            "margin_right_px",
            "margin_bottom_px",
            "margin_left_px",
            "inner_width_px",
            "inner_height_px",
            "columns",
            "gutter_px",
            "column_width_px",
            "state",
        ]
    )
    for canvas in spec.canvases:
        guide = guides[canvas.id]
        writer.writerow(
            [
                canvas.position,
                canvas.id,
                canvas.label,
                canvas.width_px,
                canvas.height_px,
                canvas.margin_top_px,
                canvas.margin_right_px,
                canvas.margin_bottom_px,
                canvas.margin_left_px,
                guide.inner_width_px,
                guide.inner_height_px,
                canvas.columns,
                canvas.gutter_px,
                f"{guide.column_width_px:.4f}",
                canvas.state,
            ]
        )
    return stream.getvalue()


def sha256(path: Path) -> str:
    """Return a generated-content hash for the local manifest."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_bundle(spec: GridSpec, assessment: Assessment, output_path: Path) -> GridBundle:
    """Write a new local guide bundle while refusing to replace existing output."""

    if output_path.exists():
        raise FileExistsError(f"output directory already exists: {output_path}")
    output_path.mkdir(parents=True)

    markdown_path = output_path / "GRID_SPEC.md"
    guides_path = output_path / "canvas-guides.csv"
    svg_path = output_path / "GRID_GUIDES.svg"
    markdown_path.write_text(render_markdown(spec, assessment), encoding="utf-8")
    guides_path.write_text(guides_csv(spec, assessment), encoding="utf-8")
    svg_path.write_text(render_svg(spec, assessment), encoding="utf-8")

    files = (markdown_path, guides_path, svg_path)
    manifest_path = output_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "title": spec.setup.title,
                "project": spec.setup.project,
                "declared_status": assessment.status,
                "unresolved_canvas_ids": list(assessment.unresolved_canvas_ids),
                "files": [
                    {"path": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
                    for path in files
                ],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return GridBundle(output_path=output_path, files=files, manifest_path=manifest_path)
