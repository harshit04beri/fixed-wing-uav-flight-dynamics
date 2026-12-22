"""Published-data modal benchmark; does not modify or load the UAV example."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import platform
import shlex
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.linalg import eigvals
from scipy.optimize import linear_sum_assignment
from scipy.signal import ss2tf

from fixed_wing_uav.eigen_analysis import analyze_longitudinal_modes
from fixed_wing_uav.longitudinal_model import build_longitudinal_model
from fixed_wing_uav.reporting import write_simulation_csv
from fixed_wing_uav.simulation import simulate_initial_response, time_vector
from fixed_wing_uav.stability_derivatives import LongitudinalDerivatives
from fixed_wing_uav.state_space import StateSpaceModel

CASE_PATH = Path(__file__).with_name("case.json")
ROOT = Path(__file__).resolve().parents[2]


def load_case():
    return json.loads(CASE_PATH.read_text(encoding="utf-8"))


def build_case_model(case):
    """Convert published acceleration derivatives and call the production builder.

    Minimal views supply only the three attributes consumed by that builder.
    They are not a fabricated Aircraft or a claimed solved TrimCondition.
    """
    condition = case["condition"]
    if condition["alpha_deg"] != 0 or condition["gamma_deg"] != 0:
        raise ValueError("this adapter requires aligned axes: alpha0 = gamma0 = 0")
    speed = condition["true_speed_ft_s"]
    if not np.isfinite(speed) or speed <= 0:
        raise ValueError("reference speed must be finite and positive")
    conversion = case["conversions_and_assumptions"]
    foot = conversion["metres_per_foot"]
    raw = {key: item["value"] for key, item in case["derivatives_imperial"].items()}
    # Angles/rates are radians and seconds in both systems. Only length changes.
    values = raw.copy()
    for key in ("Mu", "Mw", "Mw_dot"):
        values[key] /= foot
    for key in ("Zq", "X_delta_e", "Z_delta_e"):
        values[key] *= foot
    derivatives = LongitudinalDerivatives(**values, Xq=0.0, X_delta_T=0.0)
    built = build_longitudinal_model(
        SimpleNamespace(gravity=conversion["gravity_m_s2"]),
        SimpleNamespace(V0=speed * foot, gamma0=0.0),
        derivatives,
    )
    # NASA elevator is benchmarked; do not expose the dummy throttle column.
    return StateSpaceModel(
        A=built.A, B=built.B[:, :1], C=built.C, D=built.D[:, :1],
        state_names=built.state_names, input_names=("elevator",),
        output_names=built.output_names, name=case["title"],
    )


def source_descriptor(case):
    """Appendix C-1 equations E*x_dot=F*x+G*de in original feet/seconds.

    Keep implicit acceleration terms on the left rather than repeating the
    production builder's explicit elimination. Same source equations and data;
    this is an algebraic implementation check, not another physical dataset.
    """
    d = {key: item["value"] for key, item in case["derivatives_imperial"].items()}
    foot = case["conversions_and_assumptions"]["metres_per_foot"]
    gravity = case["conversions_and_assumptions"]["gravity_m_s2"] / foot
    speed = case["condition"]["true_speed_ft_s"]
    E = np.eye(4)
    E[1, 1] -= d["Zw_dot"]
    E[2, 1] = -d["Mw_dot"]
    F = np.array([
        [d["Xu"], d["Xw"], 0, -gravity],
        [d["Zu"], d["Zw"], speed + d["Zq"], 0],
        [d["Mu"], d["Mw"], d["Mq"], 0],
        [0, 0, 1, 0],
    ])
    G = np.array([[d["X_delta_e"]], [d["Z_delta_e"]], [d["M_delta_e"]], [0]])
    return E, F, G


def pair_roots(actual, expected):
    """One-to-one eigenvalue matching independent of eigensolver ordering."""
    actual, expected = np.asarray(actual), np.asarray(expected)
    rows, columns = linear_sum_assignment(np.abs(actual[:, None] - expected[None, :]))
    ordered = np.empty_like(expected, dtype=complex)
    ordered[columns] = actual[rows]
    return ordered


def pole(zeta, frequency):
    return complex(-zeta * frequency, frequency * np.sqrt(1.0 - zeta**2))


def comparison(name, actual, expected, tolerance, unit, scope):
    error = abs(actual - expected)
    return {
        "quantity": name, "scope": scope, "computed": float(actual),
        "published": float(expected), "absolute_error": float(error),
        "relative_error_percent": float(100 * error / abs(expected)),
        "absolute_tolerance": tolerance, "unit": unit,
        "within_printed_resolution_band": bool(error <= tolerance),
    }


def evaluate(case=None, model=None):
    case = load_case() if case is None else case
    model = build_case_model(case) if model is None else model
    analysis = analyze_longitudinal_modes(model)
    modes = {mode.identifier: mode for mode in analysis.modes}
    comparisons, reference_poles, pole_limits = [], [], []
    for name, reference in case["reference_modes"].items():
        mode = modes[name]
        zeta, frequency = reference["damping_ratio"], reference["natural_frequency_rad_s"]
        dz, dw = reference["damping_resolution"], reference["frequency_resolution_rad_s"]
        comparisons.extend([
            comparison(f"{name}.damping_ratio", mode.damping_ratio, zeta, dz,
                       "dimensionless", "modal_acceptance"),
            comparison(f"{name}.natural_frequency", mode.natural_frequency_rad_s,
                       frequency, dw, "rad/s", "modal_acceptance"),
        ])
        root = pole(zeta, frequency)
        # Conservative first-derivative bound over the full printed bands.
        # |d lambda/d omega|=1; |d lambda/d zeta|=omega/sqrt(1-zeta^2).
        limit = dw + dz * (frequency + dw) / np.sqrt(1 - (abs(zeta) + dz)**2)
        reference_poles.extend([root, root.conjugate()])
        pole_limits.extend([limit, limit])
    matched = pair_roots(analysis.eigenvalues, reference_poles)
    root_errors = np.abs(matched - reference_poles)

    E, F, G = source_descriptor(case)
    foot = case["conversions_and_assumptions"]["metres_per_foot"]
    S = np.diag([foot, foot, 1.0, 1.0])
    descriptor_A = S @ np.linalg.solve(E, F) @ np.linalg.inv(S)
    descriptor_B = S @ np.linalg.solve(E, G)
    a_error = float(np.max(np.abs(model.A - descriptor_A)))
    b_error = float(np.max(np.abs(model.B - descriptor_B)))
    descriptor_roots = pair_roots(eigvals(F, E), analysis.eigenvalues)
    descriptor_pole_error = float(np.max(np.abs(descriptor_roots - analysis.eigenvalues)))
    # One numerical tolerance per SI component, not a dimensional physical norm.
    assembly_ok = bool(
        np.allclose(model.A, descriptor_A, rtol=1e-12, atol=1e-12)
        and np.allclose(model.B, descriptor_B, rtol=1e-12, atol=1e-12)
        and descriptor_pole_error < 1e-10
    )

    numerator, denominator = ss2tf(model.A, model.B, model.C, model.D, input=0)
    pitch_coefficients = numerator[3, -3:]
    inverse_times = np.sort(-np.roots(pitch_coefficients).real)
    supplemental = case["supplementary_pitch_transfer_factors"]
    for name, actual in zip(
        ("gain", "slow_inverse_time_s", "fast_inverse_time_s"),
        (pitch_coefficients[0], *inverse_times), strict=True,
    ):
        ref = supplemental[name]
        comparisons.append(comparison(
            f"pitch_transfer.{name}", actual, ref["value"], ref["resolution"],
            "1/s^2" if name == "gain" else "1/s", "supplementary_not_modal_acceptance",
        ))
    modal_ok = all(c["within_printed_resolution_band"] for c in comparisons
                   if c["scope"] == "modal_acceptance")
    roots_ok = bool(np.all(root_errors <= pole_limits))
    supplemental_ok = all(c["within_printed_resolution_band"] for c in comparisons
                          if c["scope"] == "supplementary_not_modal_acceptance")
    return {
        "case_id": case["case_id"], "source": case["source"],
        "modal_benchmark_pass": bool(modal_ok and roots_ok and assembly_ok),
        "all_supplementary_factors_agree": supplemental_ok,
        "comparisons": comparisons,
        "eigenvalue_comparison": {
            "reference_basis": "Derived from rounded NASA damping/frequency factors, not directly printed poles",
            "reference_real_imag": [[z.real, z.imag] for z in reference_poles],
            "matched_computed_real_imag": [[z.real, z.imag] for z in matched],
            "absolute_errors_per_s": root_errors.tolist(),
            "absolute_tolerances_per_s": pole_limits, "pass": roots_ok,
        },
        "descriptor_check": {
            "max_A_component_error_SI": a_error, "max_B_component_error_SI": b_error,
            "max_generalized_pole_error_per_s": descriptor_pole_error,
            "matrix_atol": 1e-12, "matrix_rtol": 1e-12, "pole_atol_per_s": 1e-10,
            "pass": assembly_ok,
        },
        "model": {"A_SI": model.A.tolist(), "B_elevator_SI": model.B.tolist(),
                  "state_order": list(model.state_names),
                  "state_units": ["m/s", "m/s", "rad/s", "rad"]},
        "modal_analysis": analysis.to_dict(),
        "pitch_transfer_computed": {"numerator": pitch_coefficients.tolist(),
                                    "denominator": denominator.tolist()},
        "limitations": [
            "Published rounded dimensional derivatives; not a coefficient-conversion or trim benchmark",
            "NASA aircraft reference is separate from the original illustrative UAV",
            "No flight validation, controller or new experimental evidence",
            "One printed-resolution band is an engineering agreement criterion, not a statistical bound",
            *[f"Outside printed-resolution band: {c['quantity']}; cause unresolved"
              for c in comparisons if not c["within_printed_resolution_band"]],
        ],
    }


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_run(output, *, plots=True):
    """Create a fresh evidence folder; refuse any overwrite."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    case = load_case()
    model = build_case_model(case)
    report = evaluate(case, model)
    response = simulate_initial_response(
        model, time_vector(600.0, 0.2), {"u": 0.1, "theta": np.deg2rad(0.1)},
        name="NASA Case 1 diagnostic initial response (not published flight data)",
    )
    write_simulation_csv(output / "initial_response.csv", response)
    (output / "benchmark_results.json").write_text(json.dumps(report, indent=2) + "\n")
    with (output / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(report["comparisons"][0]))
        writer.writeheader()
        writer.writerows(report["comparisons"])
    if plots:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
        reference = np.array(report["eigenvalue_comparison"]["reference_real_imag"])
        computed = np.array(report["eigenvalue_comparison"]["matched_computed_real_imag"])
        axes[0].scatter(reference[:, 0], reference[:, 1], facecolors="none",
                        edgecolors="#d05b32", s=100, label="NASA rounded modal factors")
        axes[0].scatter(computed[:, 0], computed[:, 1], marker="x", s=40,
                        color="#0068b5", label="Existing builder + modal analysis")
        axes[0].set(xlabel="Real part [1/s]", ylabel="Imaginary part [rad/s]",
                    title="Independent modal reference comparison")
        axes[0].axvline(0, color="gray", lw=0.5)
        axes[0].legend(fontsize=8)
        axes[1].plot(response.time, np.rad2deg(response.states[:, 3]), color="#0068b5")
        axes[1].set(xlabel="Time [s]", ylabel="Pitch perturbation [deg]",
                    title="Diagnostic response; no reference flight trace")
        for ax in axes:
            ax.grid(alpha=0.25)
        fig.suptitle("NASA Test Case 1 | B-747 source F/C 4 | Mach 0.65, sea level")
        fig.text(0.5, 0.015, "Initial response: u = 0.1 m/s, pitch = 0.1 deg, zero input. "
                 "Modal benchmark only; see report for supplementary discrepancies.",
                 ha="center", fontsize=8)
        fig.tight_layout(rect=(0, 0.055, 1, 0.95))
        fig.savefig(output / "benchmark_overview.png", dpi=160)
        plt.close(fig)
    paths = [*ROOT.glob("src/fixed_wing_uav/*.py"), *Path(__file__).parent.glob("*.py"),
             CASE_PATH, ROOT / "tests/test_nasa_case1.py",
             CASE_PATH.with_name("source_extract.pdf")]
    manifest = {
        "benchmark_added_date": "2026-12-12", "case_id": case["case_id"],
        "run_time_utc": datetime.now(timezone.utc).isoformat(),
        "git_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                text=True).strip(),
        "git_status": subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT,
                                              text=True).splitlines(),
        "python": sys.version, "platform": platform.platform(),
        "dependencies": {n: importlib.metadata.version(n) for n in ("numpy", "scipy", "matplotlib")},
        "command": "PYTHONPATH=src MPLBACKEND=Agg python3 -m validation.nasa_case_1 --output-dir "
                   + shlex.quote(str(output))
                   + (" --no-plots" if not plots else ""),
        "source_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in sorted(paths)},
        "artifact_sha256": {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()},
        "simulation": {"duration_s": 600, "output_dt_s": 0.2, "initial_state_SI":
                       [0.1, 0, 0, float(np.deg2rad(0.1))], "input": "zero elevator",
                       "purpose": "Demonstration only; no published time-response reference"},
    }
    (output / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return report
