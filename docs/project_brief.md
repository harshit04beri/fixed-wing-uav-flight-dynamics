# Fixed-Wing UAV Linear Dynamics and Stability Analysis

## Context, purpose and contribution

This individual engineering project investigates how a fixed-wing aircraft's
small disturbances evolve about straight-flight equilibrium. Harshit Beri
confirms that he worked on the project independently with AI assistance. It was
his BTech major project, undertaken from September 2025 to May 2026 and completed
alongside his final semester, under the supervision of a professor at his institute.
These details were confirmed by the author on 12 December 2026; the professor's
name has not been provided. Repository commits dated November 2026 and the
December 2026 application polish are later records, separate from the original
academic project period. They do not establish which current features existed
by May 2026. No real aircraft data or flight data were used.
The current status is a runnable Python analysis package using illustrative
aircraft data, with numerical verification but no physical aircraft validation.

The engineering motivation is to connect aerodynamic inputs to interpretable
stability behaviour through an explicit computational workflow. Instead of
judging stability from the appearance of a trajectory, the project exposes the
trim solution, dimensional derivatives, state-space matrices, eigenvalues and
time responses. This makes both stable behaviour and an unstable mode available
for inspection and provides a basis for identifying what additional evidence
would be needed before aircraft-specific conclusions could be drawn.

The repository contains an integrated implementation of input checking, bounded
trim, longitudinal and lateral matrix construction, modal classification and
open-loop response generation. Harshit's confirmed contribution is ownership of
the individual project with AI assistance; the available evidence does not assign
each historical line of code between human and AI work. The current Codex polish
added the application evidence runner, independent solver comparisons, parameter
inventory, presentation figure and application documentation. It preserved the
existing model equations and pre-existing uncommitted improvements.

## Methods and implementation

The representative configuration specifies a 13.5 kg illustrative aircraft at
25 m/s, with wing area 0.55 m² and span 2.90 m. Static lift, drag and pitching-moment
curves are interpolated piecewise linearly. A bounded least-squares calculation
solves for angle of attack, elevator deflection and throttle under simplified
straight-flight lift, axial-force and pitch-moment equilibrium conditions.

The package then constructs two decoupled four-state continuous-time models.
Longitudinal states are forward velocity, downward velocity, pitch rate and pitch
perturbations. Lateral states are side velocity, roll rate, yaw rate and bank
perturbations. Dimensionalization includes downwash-rate terms and roll–yaw
cross-inertia coupling. Eigenvalues and normalized left/right eigenvector
participation support conventional, explicitly heuristic mode labels. SciPy's
linear-system propagation produces initial-condition and ideal control-step
responses. The implementation uses matrix exponentials, not RK4; no feedback
controller or nonlinear six-degree-of-freedom simulator is present.

## Findings and verification

Three findings are supported by the retained example. First, the simplified trim
converges to angle of attack 5.16565 deg, elevator -1.64889 deg and throttle
0.263162. Its maximum reported normalized equilibrium residual is approximately
1.35e-16, showing numerical consistency of that equilibrium calculation.
Second, the longitudinal phugoid-labelled mode has damping ratio 0.024833 and
period 12.9793 s. Although stable, its 57.6411 s modal half-amplitude time explains
the persistent oscillation in a 30 s response. Third, the lateral spiral-labelled
pole is +0.0779639 s⁻¹, giving an 8.89062 s modal doubling time. The positive pole
is retained as an engineering finding rather than hidden as an unsuccessful run.

All 24 existing regression tests passed. Additional comparisons checked all four
response cases against an adaptive DOP853 integration of the same matrices;
velocity discrepancies were below 1.03e-10 m/s. Zero perturbations remained zero,
and refined output grids reproduced aligned samples within the declared
tolerances. These are software and numerical checks. Sharing the same matrices
limits their independence, and they do not validate the underlying aerodynamics.
No flight, wind-tunnel or hardware evidence was found in the repository.

A separate December 2026 extension benchmarks longitudinal matrix assembly and
modal analysis against NASA CR-2144's B-747 flight condition 4. Four modal
quantities agree within 0.361% under declared printed-resolution criteria;
seven additional tests pass. A supplementary slow transfer-zero discrepancy
of 2.279% remains unresolved. This [reference benchmark](../validation/nasa_case_1/README.md)
uses published aircraft data separately from the original illustrative UAV.

## Limitations, next steps and access

The bundled coefficients and inertias lack traceable external source data and
quantified uncertainty. The linear assumptions restrict interpretation to small
disturbances; the growing bank response eventually challenges that restriction.
Actuator dynamics, saturation during response simulation, disturbances and
closed-loop robustness are not modelled. An optional OpenVSP adapter exists,
but no aircraft geometry is supplied for an end-to-end aerodynamic demonstration.
The next priorities are traceable UAV inputs, reviewed frame and reference-point
conversions, and resolving the supplementary benchmark discrepancy before adding controllers.

The [README](../README.md) provides the tested source-checkout commands. The
[representative figure](../examples/application_case/representative_response.png),
[run manifest](../examples/application_case/run_manifest.json), and
[verification report](verification_report.md) connect these findings to source,
configuration, numerical histories and explicit limitations.

## CV bullet candidates

Suggested heading: **Fixed-Wing UAV Linear Dynamics and Stability Analysis —
BTech Major Project | September 2025–May 2026**. Include “individual project with
AI assistance” in the accompanying description. Identify December 2026 portfolio
improvements separately; the current checkout does not establish their presence
in the original submitted project.

- Developed a Python workflow for fixed-wing longitudinal and lateral linear
  dynamics, integrating bounded trim, state-space construction, modal analysis
  and reproducible open-loop simulations using illustrative aircraft data.
- Characterized a lightly damped longitudinal mode (damping ratio 0.0248) and an
  unstable lateral spiral mode (8.89 s doubling time) in a 25 m/s illustrative case.
- With AI assistance, documented model conventions and established reproducible
  numerical evidence through 24 regression tests and independent integration
  comparisons; explicitly distinguished numerical verification from flight validation.

The final bullet includes work completed during this polishing session. Do not
present it as a historical result predating this review. Do not add RK4, LQR,
autonomous flight, CFD validation or flight-test claims to these bullets.
