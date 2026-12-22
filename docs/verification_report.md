# Verification evidence — application review, 10 December 2026

## Reproduction and baseline

Run from the repository root:

```bash
PYTHONPATH=src MPLBACKEND=Agg python3 scripts/application_evidence.py --output-dir results/application-review
PYTHONPATH=src MPLBACKEND=Agg python3 -m unittest discover -s tests -v
```

Choose a new output directory on reruns. The checked-in evidence is in
[examples/application_case](../examples/application_case/). `run_manifest.json`
records the exact command, source revision and dirty-tree status, SHA-256 hashes
of source/configuration and artifacts, dependency versions, settings and runtime.
The source-checkout path needs installed NumPy/SciPy/Matplotlib; it does not require
installing the package itself. Optional installation instructions remain in README.
No fresh virtual-environment or wheel installation was tested: the system Python
has no pip, pytest, ruff, build or twine modules. This is an environment limitation,
not a claimed package installation failure.

Before any model edits, the ordinary CLI was run with the explicit configuration
and `--output-dir results/polish-baseline`. It generated four CSV histories, modal
CSV, JSON and six figures in both PNG/SVG, taking 28.06 s including plot generation.
The evidence runner produces only one compact figure and took 4.21 s. These are
different workloads, not a speedup comparison. The numerical model was not changed
during polishing. The retained baseline summary and environment are in
[baseline_record.json](../examples/application_case/baseline_record.json).

## Checks actually performed

**Existing regression suite: PASS, 24 tests.** Covers equilibrium, constraints,
finite values, dimensions, downwash assembly, cross-inertia conversion, modes,
analytical integrator steps (including between samples), configuration and reports.
See [the saved log](../examples/application_case/unittest.txt). The pre-existing
step-timing and bounded-trim corrections were already in the user's working tree;
they are not changes made during this polish.

**Independent integration algorithm: PASS, four cases.** `verification.json`
compares production lsim/exponential propagation with adaptive DOP853 using the
same A/B matrices. Step cases are integrated from exactly 1 s, avoiding a solver
step across the discontinuity. DOP853 uses rtol=1e-11 and atol=1e-13.
Per-state acceptance is absolute error <= 1e-9 + 1e-8*peak(abs(reference)), in
each state's SI unit. This permits accumulated roundoff but is far below the
displayed precision and disturbance scales; it is not an aircraft accuracy bound.
The largest velocity discrepancy is 1.03e-10 m/s; all angular-rate discrepancies
are below 1.3e-11 rad/s, and angle discrepancies below 3.8e-12 rad.
This tests numerical propagation, not independent physical equations: both
algorithms receive the same matrices and both implementations use SciPy.

**Output-grid refinement: PASS, both initial-condition cases.** Compare dt,
dt/2 and dt/4 on identical physical intervals, aligning refined samples to the
original grid. Per-component discrepancies are below 8e-14 in their SI units
(threshold 1e-9 in each unit). Matrix-exponential propagation is not an explicit
time-stepping RK method; no fourth-order convergence claim is made. This check
establishes output-grid consistency only.

**Zero perturbation: PASS.** Both models with zero initial conditions and zero
inputs produce exactly zero state histories. This checks the perturbation-model
equilibrium; it does not independently verify force equilibrium.

**Trim: PASS.** Lift and axial residuals are -2.84e-14 N and 8.88e-16 N;
pitch-moment residual is 0 N m. The reported qS-normalized maximum is 1.35e-16,
below 1e-8. See [model](model.md) for the solver's separate weight normalization.

**Failures encountered:** the initial commands without `PYTHONPATH=src` failed
with `ModuleNotFoundError: fixed_wing_uav`; the package was not installed. The
documented source-checkout command resolved this without modifying global Python.

**Final acceptance checks: PASS.** A second fresh-process evidence run into
`results/application-reproduction` reproduced every manifest-listed numerical,
check and PNG artifact byte-for-byte. All retained source and artifact SHA-256
hashes matched. The application JSON equalled the pre-polish baseline exactly.
An attempted run targeting the retained output directory raised FileExistsError
and left every file unchanged. All relative links in README, docs and the example
README resolved; `git diff --check` passed. At the 10 December review, the project brief contained 674 words and met the
requested 500–800-word range, excluding the separate CV candidates. Visual
inspection confirmed readable titles, units, legends and initial conditions.

Comparison against the initial working-tree snapshot confirmed that the only
pre-existing files edited during this polish were README.md and docs/validation.md.
All pre-existing source, configuration, tests and other uncommitted files remained
byte-identical. The rest of the polishing changes are new files. The retained
evidence occupies about 1.27 MB; existing results were not removed or replaced.

## Findings and interpretation

All findings use `configs/illustrative_aircraft.toml` at 25 m/s and the command above.

1. Trim alpha is 5.16565 deg, elevator -1.64889 deg, throttle 0.263162.
   Numerical equilibrium is accurate for the simplified illustrative force model.
2. The phugoid-labelled pair is -0.0120252 ± 0.484091i s⁻¹: damping ratio
   0.024833, period 12.9793 s. Its 57.6411 s modal half-amplitude time explains
   why a 30 s trace does not settle. A modal settling-time estimate is not measured
   tracking performance; no controller is present.
3. The spiral-labelled pole is +0.0779639 s⁻¹, with modal doubling time
   ln(2)/lambda = 8.89062 s. Bank participation is about 0.9914. This is an unstable
   open-loop illustrative model, not proof that a real UAV is unstable.

The other poles and participation vectors are retained in `analysis_summary.json`
and `tables/modal_summary.csv`. Mode names remain heuristic. Peak/min/max/final
metrics in the JSON are sample-based over 0–30 s longitudinal and 0–15 s lateral;
they are not continuous extrema. The lateral bank reaches roughly 16.69 deg by
15 s, making the local-model limitation especially relevant. No percentage
overshoot or tracking-error score is reported for these uncommanded attitude traces.

## Validation and checks not applicable

**Physical validation: Blocked.** No independent aircraft dataset, flight test,
wind-tunnel evidence or traceable numerical aircraft benchmark is supplied.
Smooth traces, small trim residuals and passing software tests do not establish it.

Linear/nonlinear local agreement and closed-loop tracking/actuator robustness are
**Not applicable** to the current implementation. Parameter sensitivity is
**Deferred** until provenance and the nonzero speed-derivative model mismatch are
resolved. Aircraft-specific OpenVSP integration is **Blocked** by missing geometry
and unreviewed source conventions, despite local software being present.
Release lint, coverage, distribution build and clean-install checks are **Blocked**
in the tested interpreter by missing tooling; no remote CI status is asserted.
