"""Declared geometry and review-state assessment for Gridproof."""

from dataclasses import dataclass

from gridproof.config import Canvas, GridSpec


@dataclass(frozen=True)
class CanvasGuide:
    """Derived grid geometry from user-declared pixels, without platform inference."""

    canvas_id: str
    inner_width_px: int
    inner_height_px: int
    column_width_px: float


@dataclass(frozen=True)
class Assessment:
    """Open declared canvases plus their transparent guide calculations."""

    status: str
    unresolved_canvas_ids: tuple[str, ...]
    guides: tuple[CanvasGuide, ...]


def guide_for(canvas: Canvas) -> CanvasGuide:
    """Calculate only the exact inner area and equal-width declared grid columns."""

    inner_width_px = canvas.width_px - canvas.margin_left_px - canvas.margin_right_px
    inner_height_px = canvas.height_px - canvas.margin_top_px - canvas.margin_bottom_px
    column_width_px = (inner_width_px - canvas.gutter_px * (canvas.columns - 1)) / canvas.columns
    return CanvasGuide(
        canvas_id=canvas.id,
        inner_width_px=inner_width_px,
        inner_height_px=inner_height_px,
        column_width_px=column_width_px,
    )


def assess(spec: GridSpec) -> Assessment:
    """Assess local review state without inspecting artwork or external target requirements."""

    unresolved_canvas_ids = tuple(canvas.id for canvas in spec.canvases if canvas.state != "locked")
    return Assessment(
        status="declared" if not unresolved_canvas_ids else "incomplete",
        unresolved_canvas_ids=unresolved_canvas_ids,
        guides=tuple(guide_for(canvas) for canvas in spec.canvases),
    )
