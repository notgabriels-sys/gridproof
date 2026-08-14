"""Command-line interface for local Gridproof checks and static guide bundles."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from gridproof import config, report, service


def build_parser() -> argparse.ArgumentParser:
    """Build the explicit commands for declared visual-guide review."""

    parser = argparse.ArgumentParser(
        prog="gridproof",
        description="Check declared visual canvas grids and safe margins locally.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser(
        "check", help="Validate a grid specification without writing output."
    )
    check.add_argument("spec", type=Path, help="Path to a TOML grid specification.")

    build = commands.add_parser("build", help="Write a new local grid-guide bundle.")
    build.add_argument("spec", type=Path, help="Path to a TOML grid specification.")
    build.add_argument(
        "--output", required=True, type=Path, help="New output directory for the guides."
    )
    return parser


def print_assessment(spec: config.GridSpec, assessment: service.Assessment) -> None:
    """Print declared review state and scope without inspecting art or target specifications."""

    unresolved = ", ".join(assessment.unresolved_canvas_ids) or "None"
    print(f"Grid specification: {spec.setup.title}")
    print(f"Declared status: {assessment.status.upper()}")
    print(f"Draft canvases: {unresolved}")
    print(f"Declared canvases: {len(spec.canvases)}")
    print(
        "No artwork, type, logos, pixels, accessibility, print finishing, platform rules, "
        "or release readiness were inspected or altered."
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run a local declaration check or write a separate static guide bundle."""

    args = build_parser().parse_args(argv)
    try:
        spec = config.load_spec(args.spec)
        assessment = service.assess(spec)
        if args.command == "build":
            bundle = report.write_bundle(spec, assessment, args.output)
            print(f"Wrote local grid review: {bundle.output_path}")
        print_assessment(spec, assessment)
    except (FileExistsError, KeyError, OSError, TypeError, ValueError) as error:
        print(f"gridproof: {error}", file=sys.stderr)
        return 1
    return 0 if assessment.status == "declared" else 2


if __name__ == "__main__":
    raise SystemExit(main())
