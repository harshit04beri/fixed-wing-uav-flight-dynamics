"""Run the separate NASA modal benchmark from the repository root."""

import argparse

from .benchmark import write_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--no-plots", action="store_true")
    args = parser.parse_args()
    try:
        report = write_run(args.output_dir, plots=not args.no_plots)
    except FileExistsError:
        parser.error("output directory already exists; choose a fresh directory")
    print(f"NASA modal benchmark: {'PASS' if report['modal_benchmark_pass'] else 'FAIL'}")
    for check in report["comparisons"]:
        outcome = "PASS" if check["within_printed_resolution_band"] else "DISCREPANCY"
        print(f"  {check['quantity']}: {check['computed']:.9g} vs {check['published']:.9g} "
              f"({check['relative_error_percent']:.4g}% error): {outcome}")
    print("Supplementary transfer factors: " + (
        "all agree" if report["all_supplementary_factors_agree"]
        else "not all agree; see report. Do not claim full transfer-function validation."
    ))
    print(f"Evidence: {args.output_dir}")
    return 0 if report["modal_benchmark_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
