# Gridproof

Gridproof is a small offline CLI for producing declared canvas grids and safe-margin guides
for visual identity, release artwork, social layouts, and other art-direction reviews. You
provide the pixels, margins, columns, gutters, and review state; Gridproof validates the
geometry and produces a static SVG, a readable spec, and a portable CSV table.

It does not open, inspect, crop, resize, recolour, or write artwork. It is a planning guide,
not an export tool and not a statement of what any platform, distributor, printer, or client
requires.

## What it checks

- required title, project, and declaration-basis fields
- ordered, case-insensitively unique canvas identifiers
- positive declared canvas dimensions and column counts
- nonnegative margin and gutter pixels
- margins that leave a positive inner canvas
- gutters that leave a positive equal column width
- `draft` versus `locked` review state per canvas

The calculated inner area and column width follow only your arithmetic declarations. Gridproof
does not know whether a particular social platform, pressing plant, or printer accepts them.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Try the fictional example

The included values, project, labels, and artboard guides are invented. They do not represent
an actual Hologram People, Lack of Fate, Fate Through, client, platform, or printer brief.

```bash
gridproof check examples/gridproof-example.toml
gridproof build examples/gridproof-example.toml --output ./grid-review
```

The example intentionally contains a `draft` canvas. Both commands therefore return exit code
`2` after a valid guide review. It means the declaration is open, not that a visual is invalid.

| Exit code | Meaning |
| --- | --- |
| `0` | Every declared canvas is locked. |
| `2` | Geometry is valid but one or more declared canvases remain draft. |
| `1` | Invalid input, missing/inaccessible file, or an attempt to overwrite output. |

`check` writes nothing. `build` always requires a new output path.

## Outputs

`build` creates:

- `GRID_SPEC.md` — declared dimensions, inner safe areas, column calculations, and boundaries
- `canvas-guides.csv` — all input pixels plus calculated inner dimensions and column widths
- `GRID_GUIDES.svg` — a static visual of declared canvases, safe areas, columns, and open/locked state
- `manifest.json` — SHA-256 hashes and byte counts for the three content files

## TOML shape

```toml
[setup]
title = "Example visual layout guides"
project = "Example Artist"
requirements_basis = "Fictional local art-direction declaration only."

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
state = "draft"
```

`margin_*_px` defines the inner safe rectangle. `columns` divides its usable width after
`gutter_px` is subtracted between adjacent columns. Fractional calculated column widths are
allowed and shown to four decimal places; Gridproof does not force a rounding rule into your
art-direction system.

## Scope boundary

Gridproof does not inspect or alter artwork, type, logos, pixels, accessibility, print finishing,
platform rules, release configuration, or readiness. Every safe margin and column definition is
a human declaration, not evidence of external requirements.

## Development

```bash
pytest -q
ruff check .
ruff format --check .
python -m compileall -q src
python -m build
```

Gridproof has no runtime dependencies beyond Python 3.11 or newer.

---

---

<!-- funnel-footer -->
Part of the Gabriel Tools + Code catalog — [browse all tools, products, repositories, and services](https://gabriel-tools-and-code.notgabriels960914.chatgpt.site/).

Free and open source: [theme-contrast](https://github.com/notgabriels-sys/theme-contrast) (WCAG contrast checking for colour themes) · [htmlshot](https://github.com/notgabriels-sys/htmlshot) (HTML → exact-size PNG/PDF) · [50 dark themes for Claude Code](https://github.com/notgabriels-sys/claude-code-50-dark-themes).

Hologram People soundware and Gabriel audio/product work are linked from the master catalog above.

Mixing and mastering enquiries — [public preview](https://gabriel-mixing-and-mastering-d1dmyt.v2.appdeploy.ai/).
