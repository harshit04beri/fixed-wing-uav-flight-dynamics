# Fixed-Wing UAV Linear Dynamics and Stability Analysis

[![CI](https://github.com/harshit04beri/fixed-wing-uav-flight-dynamics/actions/workflows/ci.yml/badge.svg)](https://github.com/harshit04beri/fixed-wing-uav-flight-dynamics/actions/workflows/ci.yml)
[![License: GPL v3+](https://img.shields.io/badge/License-GPL_v3%2B-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](pyproject.toml)

A Python project for building and inspecting linear longitudinal and
lateral-directional models of a fixed-wing aircraft about a converged trim
condition.

**Engineering question:** how do small disturbances evolve about straight-flight
trim, and which modes decay or grow? The bundled 13.5 kg **illustrative** aircraft
at 25 m/s has a stable, lightly damped longitudinal model and an unstable lateral
spiral pole. This is an open-loop modelling and numerical-verification project;
there is no implemented LQR controller, RK4 integrator or nonlinear 6-DoF simulator.

![Illustrative open-loop pitch and bank responses](examples/application_case/representative_response.png)

Separate initial-condition cases: u = 1 m/s, pitch = 2 deg; v = 0.5 m/s,
bank = 5 deg. The growing bank response illustrates the positive spiral pole
(+0.077964 s⁻¹, modal doubling time 8.891 s). It is not a flight measurement;
large responses can leave the small-perturbation model's validity range.

## Reviewed application example

Workflow: explicit TOML inputs → bounded trim → dimensional derivatives →
longitudinal/lateral matrices → modes and open-loop responses → CSV, JSON and figure.

From the repository root, with NumPy, SciPy and Matplotlib available:

```bash
PYTHONPATH=src MPLBACKEND=Agg python3 scripts/application_evidence.py --output-dir results/application-review
PYTHONPATH=src MPLBACKEND=Agg python3 -m unittest discover -s tests -v
```

Use a new output directory for each evidence run; the script refuses existing
directories. The retained [reviewed example](examples/application_case/) includes
raw histories, matrices, modes, seven numerical-check groups and a source-hashed
run manifest. It took approximately 4.2 seconds on the tested Linux CPU environment
(Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, Matplotlib 3.6.3). All 24 existing tests
passed. This source-checkout path was tested; a fresh pip installation was not.
[requirements-tested.txt](requirements-tested.txt) records the observed versions.
No GPU, MATLAB licence or OpenVSP model is needed for this example.

Start with the [application project brief and CV candidates](docs/project_brief.md),
[model and units](docs/model.md), [verification report](docs/verification_report.md),
[audit/checklist](docs/project_audit.md), and [claims/contributions](docs/claim_evidence.md).
The author confirms this was an individual project with AI assistance; the
polishing contributions and unresolved data provenance are recorded explicitly.
The original BTech major project ran from **September 2025 to May 2026**, ending
with the author's final semester, under an institute professor's supervision.
No real aircraft data or flight data were used. The December 2026 portfolio
polish and verification records are separate from that academic project period.

> **Project status:** Phase 3 installable analysis package. The bundled aircraft and
> aerodynamic values are illustrative and are not flight validated. Do not use
> the generated models, responses, or future controller gains in a flight
> vehicle without an independent engineering verification program.

## Implemented

### Separate NASA reference benchmark

[NASA Test Case 1](validation/nasa_case_1/README.md) benchmarks longitudinal
matrix assembly and modal analysis against NASA CR-2144's B-747 flight condition
4. All four modal quantities agree within 0.361%, inside the declared
printed-resolution bands. A supplementary slow pitch-transfer zero differs by
2.279% and remains unresolved; full transfer-function validation is not claimed.
This December 2026 extension uses published reference data separately from the
original illustrative UAV, whose configuration and results are unchanged.

```bash
PYTHONPATH=src MPLBACKEND=Agg python3 -m validation.nasa_case_1 --output-dir results/nasa-case-1-review
PYTHONPATH=src python3 -m unittest tests.test_nasa_case1 -v
```

The complete suite now contains 31 tests (24 original + 7 benchmark checks).

### Original UAV capabilities

- Schema- and sanity-checked aircraft, inertia, propulsion, control-limit, and aerodynamic data
  models
- Bounded straight-flight trim for angle of attack, elevator, and throttle
- Explicit conversion from non-dimensional coefficients to SI acceleration
  derivatives
- Complete longitudinal and lateral $A,B,C,D$ state-space matrices
- Downwash-rate terms and $I_{xz}$ roll/yaw cross-inertia coupling
- Structured open-loop modal analysis with damping, frequency, period, and
  time-domain metrics
- Eigenvector participation factors and conventional mode identification
- Initial-condition and control-step simulations
- Optional OpenVSP/VSPAERO adapter for `CL`, `CD`, and `Cm` curves;
  aircraft-specific execution is unverified because no `.vsp3` input is included
- Deterministic JSON, CSV, PNG, and SVG analysis artifacts
- Strict, versioned TOML configuration with explicit units
- Installable `fixed_wing_uav` package and `uav-dynamics` command
- Automated tests and configuration for linting, distribution builds and CI;
  lint/build/coverage tools were not available in the polishing environment
- Open-source contribution, security, citation, and release documentation
- GNU General Public License v3.0 or later

The exact coordinate, sign, rate-normalization, and dimensional-derivative
definitions are in [docs/conventions.md](docs/conventions.md). The larger
project scope is tracked in [docs/design-scope.md](docs/design-scope.md). Modal
metrics and classification rules are documented in
[docs/analysis.md](docs/analysis.md).

## Installation

Python 3.10 or newer is required. Clone the repository and install it in an
isolated environment:

```bash
git clone https://github.com/harshit04beri/fixed-wing-uav-flight-dynamics.git
cd fixed-wing-uav-flight-dynamics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Command-line usage

Run the bundled illustrative case:

```bash
uav-dynamics
```

Run an explicit TOML configuration, choose an output directory, or omit plots:

```bash
uav-dynamics --config configs/illustrative_aircraft.toml
uav-dynamics --output-dir my-results
uav-dynamics --no-plots
```

For a headless run that still creates figures:

```bash
MPLBACKEND=Agg uav-dynamics
```

## OpenVSP aerodynamic curves

When an OpenVSP `.vsp3` model is available, run `uav-vsp-aero` to generate the
static `CL`, `CD`, and `Cm` curves with VSPAERO before the regular trim and
linear-dynamics analysis. The remaining rate, lateral, and control derivatives
stay explicit inputs in this first integration phase. See
[docs/openvsp-integration.md](docs/openvsp-integration.md) for the command and
data mapping.

The legacy `python run_full_analysis.py` launcher remains available in a
repository checkout after installation. Run `uav-dynamics --help` for every
option. The configuration schema and unit rules are documented in
[docs/configuration.md](docs/configuration.md).

## Current model

The straight-flight trim solver prescribes airspeed and flight-path angle and
solves:

$$
L-W\cos\gamma_0=0,\qquad
T-D-W\sin\gamma_0=0,\qquad
M=0.
$$

The resulting small-disturbance models are

$$
x_{lon}=[u,w,q,\theta]^T,\quad
u_{lon}=[\delta_e,\delta_T]^T,
$$

$$
x_{lat}=[v,p,r,\phi]^T,\quad
u_{lat}=[\delta_a,\delta_r]^T.
$$

Each builder returns a validated continuous-time state-space object containing
$A,B,C,D$, state names, input names, and output names.

## Generated artifacts

The default run produces:

```text
results/
├── analysis_summary.json
├── figures/
│   ├── longitudinal_modes.{png,svg}
│   ├── lateral_modes.{png,svg}
│   ├── longitudinal_{initial,elevator_step}.{png,svg}
│   └── lateral_{initial,rudder_step}.{png,svg}
└── tables/
    ├── modal_summary.csv
    └── *.csv
```

The JSON report contains the trim point, derivative sets, complete state-space
matrices, modal results, and simulation summaries. Simulation CSV files retain
the full input, state, and output histories for independent plotting or review.

## Python API

```python
from fixed_wing_uav import default_configuration, run_analysis

results = run_analysis(
    default_configuration(),
    output_dir="results",
    generate_plots=False,
)
print(results.lateral_analysis.stability)
```

Public data objects are validated dataclasses, and state-space and simulation
arrays are immutable after construction.

## Example-data warning

The values returned by `get_aircraft()` and
`get_example_aerodynamics()` preserve the prototype as an executable
example. Missing control derivatives were added only to exercise the complete
matrix interface. Replace the example with traceable wind-tunnel, CFD, system
identification, or flight-test data before interpreting the results as an
aircraft prediction.

## Roadmap

1. VSPAERO stability and control-surface derivatives, with reviewed axis/sign
   conversions
2. Handling-quality assessment against a precisely cited applicable standard
3. LQR/LQI/PID synthesis after controllability and model validation
4. Nonlinear 6-DoF dynamics and maneuver trim

## Development and licensing

Install the development tools and run the local checks with:

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest --cov=fixed_wing_uav --cov-report=term-missing --cov-fail-under=80
python -m build
twine check dist/*
```

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). This project
is copyright 2026 Harshit Beri and distributed under the
[GNU General Public License v3.0 or later](LICENSE). Distributed derivative
works must follow the license's source and copyleft requirements.

See [docs/validation.md](docs/validation.md) for current verification coverage
and remaining evidence requirements.
