"""Command-line entry point for the optional OpenVSP-driven workflow."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from ..configuration import ConfigurationError, load_configuration
from ..workflow import format_analysis_summary
from .integration import run_openvsp_analysis
from .runner import AlphaSweepSpec, OpenVSPError


def build_parser() -> argparse.ArgumentParser:
    """Build the standalone OpenVSP command parser."""

    parser = argparse.ArgumentParser(
        prog="uav-vsp-aero",
        description="Generate static curves with VSPAERO and run UAV dynamics analysis.",
    )
    parser.add_argument(
        "--config",
        required=True,
        metavar="PATH",
        help="baseline TOML configuration",
    )
    parser.add_argument("--model", required=True, metavar="PATH", help="OpenVSP .vsp3 model")
    parser.add_argument(
        "--alpha-start-deg",
        required=True,
        type=float,
        help="sweep start angle",
    )
    parser.add_argument(
        "--alpha-end-deg",
        required=True,
        type=float,
        help="sweep end angle",
    )
    parser.add_argument("--alpha-points", required=True, type=int, help="number of sweep points")
    parser.add_argument(
        "--wake-iterations",
        type=int,
        default=5,
        help="VSPAERO wake iterations per alpha point (default: 5)",
    )
    parser.add_argument(
        "--output-dir",
        default="results",
        help="directory for VSPAERO curves and main workflow artifacts (default: results)",
    )
    parser.add_argument("--no-plots", action="store_true", help="skip PNG and SVG generation")
    parser.add_argument(
        "--show-plots",
        action="store_true",
        help="display figures after saving them",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the VSPAERO-to-flight-dynamics workflow."""

    parser = build_parser()
    arguments = parser.parse_args(argv)
    if arguments.no_plots and arguments.show_plots:
        parser.error("--no-plots and --show-plots cannot be used together")
    try:
        sweep = AlphaSweepSpec(
            alpha_start_deg=arguments.alpha_start_deg,
            alpha_end_deg=arguments.alpha_end_deg,
            alpha_points=arguments.alpha_points,
            wake_iterations=arguments.wake_iterations,
        )
        results = run_openvsp_analysis(
            load_configuration(arguments.config),
            arguments.model,
            sweep,
            arguments.output_dir,
            generate_plots=not arguments.no_plots,
            show_plots=arguments.show_plots,
        )
    except (ConfigurationError, OpenVSPError, OSError, RuntimeError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: error: {error}\n")

    print(format_analysis_summary(results.analysis, arguments.output_dir))
    print(f"VSPAERO alpha sweep written to: {results.polar_path}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
