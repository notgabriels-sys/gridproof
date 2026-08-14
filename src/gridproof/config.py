"""TOML parsing for declared visual canvas grids and safe-margin guides."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

VALID_STATES = {"draft", "locked"}


@dataclass(frozen=True)
class Setup:
    """Declared metadata for one local visual-guide specification."""

    title: str
    project: str
    requirements_basis: str


@dataclass(frozen=True)
class Canvas:
    """A declared artboard and its own visual safe-area geometry."""

    id: str
    position: int
    label: str
    width_px: int
    height_px: int
    margin_top_px: int
    margin_right_px: int
    margin_bottom_px: int
    margin_left_px: int
    columns: int
    gutter_px: int
    state: str


@dataclass(frozen=True)
class GridSpec:
    """Validated local canvas declarations without artwork or platform assertions."""

    setup: Setup
    canvases: tuple[Canvas, ...]


def required_text(value: object, field: str) -> str:
    """Return a nonempty string after rejecting unrelated TOML value types."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value.strip()


def positive_integer(value: object, field: str) -> int:
    """Require positive integral pixels/counts while rejecting TOML booleans."""

    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field} must be a positive integer")
    return value


def nonnegative_integer(value: object, field: str) -> int:
    """Require nonnegative declared margin or gutter pixels."""

    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a nonnegative integer")
    return value


def validate_canvas_geometry(canvas: Canvas) -> None:
    """Reject impossible declared guides without inferring an external specification."""

    inner_width = canvas.width_px - canvas.margin_left_px - canvas.margin_right_px
    inner_height = canvas.height_px - canvas.margin_top_px - canvas.margin_bottom_px
    if inner_width <= 0:
        raise ValueError("canvas horizontal margins must leave positive inner width")
    if inner_height <= 0:
        raise ValueError("canvas vertical margins must leave positive inner height")
    if inner_width - canvas.gutter_px * (canvas.columns - 1) <= 0:
        raise ValueError("canvas gutters leave no positive column width")


def ordered_canvases(canvases: tuple[Canvas, ...]) -> tuple[Canvas, ...]:
    """Require contiguous positions for stable guide exports."""

    if not canvases:
        raise ValueError("at least one canvas is required")
    ordered = tuple(sorted(canvases, key=lambda canvas: canvas.position))
    positions = [canvas.position for canvas in ordered]
    if positions != list(range(1, len(ordered) + 1)):
        raise ValueError("canvas positions must be contiguous starting at 1")
    return ordered


def validate_unique_ids(canvases: tuple[Canvas, ...]) -> None:
    """Reject case-insensitive canvas ID duplicates before report generation."""

    ids = [canvas.id.casefold() for canvas in canvases]
    if len(ids) != len(set(ids)):
        raise ValueError("canvas ids must be unique (case-insensitive)")


def load_spec(path: Path) -> GridSpec:
    """Load declared layout guides without opening or inspecting actual artwork."""

    with path.open("rb") as stream:
        document = tomllib.load(stream)

    raw_setup = document.get("setup")
    if not isinstance(raw_setup, dict):
        raise ValueError("[setup] table is required")
    setup = Setup(
        title=required_text(raw_setup.get("title"), "setup.title"),
        project=required_text(raw_setup.get("project"), "setup.project"),
        requirements_basis=required_text(
            raw_setup.get("requirements_basis"), "setup.requirements_basis"
        ),
    )

    raw_canvases = document.get("canvases")
    if not isinstance(raw_canvases, list):
        raise ValueError("[[canvases]] entries are required")
    canvases: list[Canvas] = []
    for raw in raw_canvases:
        if not isinstance(raw, dict):
            raise ValueError("each [[canvases]] entry must be a TOML table")
        state = required_text(raw.get("state"), "canvas.state")
        if state not in VALID_STATES:
            raise ValueError("canvas.state must be draft or locked")
        canvas = Canvas(
            id=required_text(raw.get("id"), "canvas.id"),
            position=positive_integer(raw.get("position"), "canvas.position"),
            label=required_text(raw.get("label"), "canvas.label"),
            width_px=positive_integer(raw.get("width_px"), "canvas.width_px"),
            height_px=positive_integer(raw.get("height_px"), "canvas.height_px"),
            margin_top_px=nonnegative_integer(raw.get("margin_top_px"), "canvas.margin_top_px"),
            margin_right_px=nonnegative_integer(
                raw.get("margin_right_px"), "canvas.margin_right_px"
            ),
            margin_bottom_px=nonnegative_integer(
                raw.get("margin_bottom_px"), "canvas.margin_bottom_px"
            ),
            margin_left_px=nonnegative_integer(raw.get("margin_left_px"), "canvas.margin_left_px"),
            columns=positive_integer(raw.get("columns"), "canvas.columns"),
            gutter_px=nonnegative_integer(raw.get("gutter_px"), "canvas.gutter_px"),
            state=state,
        )
        validate_canvas_geometry(canvas)
        canvases.append(canvas)

    ordered = ordered_canvases(tuple(canvases))
    validate_unique_ids(ordered)
    return GridSpec(setup=setup, canvases=ordered)
