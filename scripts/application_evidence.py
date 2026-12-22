"""Reproduce the illustrative case and independently check its LTI responses.

Run from the repository root with PYTHONPATH=src. Refuses an existing output
directory so reviewed evidence is never silently replaced.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import shlex
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from fixed_wing_uav.configuration import load_configuration
from fixed_wing_uav.simulation import simulate_initial_response, time_vector
from fixed_wing_uav.workflow import run_analysis

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify(results):
    """Compare propagation algorithms, not independently derived aircraft physics."""
    checks = {}
    models = {
        "longitudinal": results.longitudinal_model,
        "lateral": results.lateral_model,
    }
    for name, response in results.simulations.items():
        model = models[name.split("_")[0]]
        t = response.time
        # Split at the known step discontinuity. Never interpolate over it.
        is_step = name.endswith("step")
        reference = np.zeros_like(response.states)
        mask = t >= 1.0 if is_step else np.ones(t.size, dtype=bool)
        start = 1.0 if is_step else 0.0
        x0 = np.zeros(4) if is_step else response.states[0]
        command = response.inputs[-1]
        solution = solve_ivp(
            lambda _, x: model.A @ x + model.B @ command,
            (start, t[-1]), x0, t_eval=t[mask], method="DOP853",
            rtol=1e-11, atol=1e-13,
        )
        if not solution.success:
            raise RuntimeError(solution.message)
        reference[mask] = solution.y.T
        # Per-component SI errors; do not combine different units into one norm.
        errors = np.max(np.abs(response.states - reference), axis=0)
        limits = 1e-9 + 1e-8 * np.max(np.abs(reference), axis=0)
        checks[name] = {
            "check": "SciPy lsim/exponential versus adaptive DOP853",
            "state_order": list(model.state_names),
            "units": ["m/s", "m/s", "rad/s", "rad"] if name.startswith(
                "longitudinal") else ["m/s", "rad/s", "rad/s", "rad"],
            "maximum_absolute_error_by_state": errors.tolist(),
            "tolerance_by_state": limits.tolist(),
            "pass": bool(np.all(errors <= limits)),
        }
    for name, model in models.items():
        original = results.simulations[f"{name}_initial"]
        perturbations = dict(zip(model.state_names, original.states[0], strict=True))
        dt = float(original.time[1])
        aligned_errors = []
        for factor in (2, 4):
            refined = simulate_initial_response(
                model, time_vector(float(original.time[-1]), dt / factor), perturbations
            )
            aligned_errors.append(np.max(
                np.abs(refined.states[::factor] - original.states), axis=0
            ).tolist())
        zero = simulate_initial_response(model, original.time, {})
        checks[f"{name}_sampling"] = {
            "check": "dt, dt/2, dt/4 aligned output-grid consistency (not RK convergence)",
            "dt_s": dt, "state_order": list(model.state_names),
            "maximum_absolute_errors_by_state": aligned_errors,
            "absolute_tolerance_each_state_SI": 1e-9,
            "zero_perturbation_maximum_absolute_state": float(np.max(np.abs(zero.states))),
            "pass": bool(np.max(aligned_errors) < 1e-9 and np.all(zero.states == 0)),
        }
    checks["trim"] = {
        "force_residuals_N": list(results.trim.residual_forces),
        "pitch_moment_residual_N_m": results.trim.residual_pitch_moment,
        "maximum_qS_normalized_residual": results.trim.maximum_normalized_residual,
        "tolerance": 1e-8,
        "pass": results.trim.maximum_normalized_residual < 1e-8,
    }
    return checks


def plot_case(results, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    long = results.simulations["longitudinal_initial"]
    lat = results.simulations["lateral_initial"]
    axes[0].plot(long.time, np.rad2deg(long.states[:, 3]), label="Pitch perturbation")
    axes[1].plot(lat.time, np.rad2deg(lat.states[:, 3]), color="#b64b27",
                 label="Bank perturbation")
    axes[0].set(title="Longitudinal: weakly damped response", ylabel="Pitch perturbation [deg]")
    axes[1].set(title="Lateral: unstable spiral contribution", ylabel="Bank perturbation [deg]")
    for ax in axes:
        ax.set_xlabel("Time [s]")
        ax.axhline(0, color="grey", lw=0.6)
        ax.grid(alpha=0.25)
        ax.legend(loc="best")
    fig.suptitle("Illustrative UAV at 25 m/s | open-loop linear initial-condition responses")
    fig.text(0.5, 0.015, "Initial conditions: u = 1 m/s, pitch = 2 deg; "
             "v = 0.5 m/s, bank = 5 deg. Separate cases; no flight validation.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.055, 1, 0.95))
    fig.savefig(output / "representative_response.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    output = args.output_dir
    # Capture source identity before creating output files.
    source_paths = sorted([
        *ROOT.glob("src/**/*.py"), *ROOT.glob("scripts/*.py"),
        ROOT / "configs/illustrative_aircraft.toml", ROOT / "pyproject.toml",
    ])
    source_hashes = {str(p.relative_to(ROOT)): digest(p) for p in source_paths}
    status = git("status", "--porcelain")
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    configuration = load_configuration(ROOT / "configs/illustrative_aircraft.toml")
    results = run_analysis(configuration, output, generate_plots=False)
    checks = verify(results)
    plot_case(results, output)
    (output / "verification.json").write_text(json.dumps(checks, indent=2) + "\n")
    manifest = {
        "scenario": "Bundled illustrative aircraft; four open-loop diagnostic responses",
        "git_revision": git("rev-parse", "HEAD"), "working_tree_modified": bool(status),
        "git_status_before_run": status.splitlines(), "source_sha256": source_hashes,
        "command": "PYTHONPATH=src MPLBACKEND=Agg python3 " + shlex.join(sys.argv),
        "working_directory": "repository root", "python": sys.version,
        "platform": platform.platform(),
        "packages": {n: importlib.metadata.version(n) for n in ("numpy", "scipy", "matplotlib")},
        "elapsed_seconds": time.perf_counter() - started,
        "random_seed": None, "stochastic_inputs": False,
        "settings": {
            "longitudinal": {"duration_s": 30, "dt_s": 0.02,
                             "initial_state_SI": [1, 0, 0, float(np.deg2rad(2))],
                             "step": "-1 deg elevator at 1 s, zero initial perturbation"},
            "lateral": {"duration_s": 15, "dt_s": 0.01,
                        "initial_state_SI": [0.5, 0, 0, float(np.deg2rad(5))],
                        "step": "+1 deg rudder at 1 s, zero initial perturbation"},
        },
        "limitations": ["Illustrative inputs; no physical validation", "No controller or actuator dynamics",
                        "Modal names are heuristic", "Shared matrices limit independence of solver check",
                        "Growing lateral response may leave small-perturbation validity"],
        "artifact_sha256": {str(p.relative_to(output)): digest(p)
                            for p in sorted(output.rglob("*")) if p.is_file()},
    }
    (output / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    passed = all(check["pass"] for check in checks.values())
    print(f"{len(checks)} verification groups: {'PASS' if passed else 'FAIL'}; {output}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
