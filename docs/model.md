# Implemented model and input provenance

This document describes the inspected working tree, not a proposed simulator.
Read [conventions](conventions.md) for the existing equations and
[analysis](analysis.md) for modal classification. All showcased data are illustrative.

## Scope and source map

The package constructs two decoupled, continuous-time, four-state linear models
about prescribed-speed straight-flight trim. It is not a nonlinear six-degree-
of-freedom model. There is no position integration, navigation frame, mission
logic, controller, estimator, quaternion or full Euler rotation sequence.

1. `configuration.load_configuration`: schema-checked TOML, degree-to-radian conversion.
2. `aerodynamic_data.AerodynamicData`: piecewise-linear static coefficient lookup
   and local segment slopes (right segment at interior knots); no extrapolation.
3. `trim.solve_level_trim`: bounded least-squares equilibrium.
4. `stability_derivatives.compute_all_derivatives` and
   `lateral_derivatives.compute_lateral_derivatives`: acceleration derivatives.
5. `longitudinal_model.build_longitudinal_model` and
   `lateral_model.build_lateral_model`: A/B matrices, C = identity, D = zero.
6. `eigen_analysis`: continuous-time poles, heuristic mode labels, participation.
7. `simulation` and `workflow.build_analysis`: four open-loop responses.

These module paths are relative to `src/fixed_wing_uav/`.

## States, controls and units

Longitudinal state order is `[u, w, q, theta]`: forward and downward velocity
perturbations in m/s, pitch rate in rad/s, and pitch perturbation in rad.
Lateral order is `[v, p, r, phi]`: rightward velocity perturbation in m/s,
roll and yaw rates in rad/s, and bank perturbation in rad.
The right-handed stability axes are forward along trim velocity, right, down.
Positive angular rates obey the right-hand rule; positive pitch is nose-up
and positive bank is right-wing-down. Forces X/Y/Z and moments L/M/N follow
these axes; upward lift contributes negative Z. Gravity uses positive g and
the trim flight-path angle in the matrix entries. No altitude state exists.

Longitudinal input order is `[elevator, throttle]`; lateral input order is
`[aileron, rudder]`. Surface commands are perturbations in radians; throttle
is a dimensionless perturbation. Positive elevator is trailing-edge down in
the example. Physical aileron/rudder surface directions are **not established**
by source data: positive input means the supplied B-column sign. For example,
positive rudder has positive CY and negative Cn in the configuration.
Do not infer a hardware convention from these coefficients.

All computation and original response CSV/plots use radians; TOML angles and
surface bounds use degrees. The application overview alone converts pitch and
bank to degrees, explicitly labelled. Coefficient angular slopes are per radian.
Rotary derivatives are with respect to pb/(2V), qc/(2V), rb/(2V), and the
alpha-rate terms use alpha_dot*c/(2V). Coefficients themselves are dimensionless.

These are perturbations, not absolute states. A local reconstruction uses
forward speed approximately V0+u, alpha approximately alpha0+w/V0, beta
approximately v/V0, pitch approximately pitch0+theta, elevator elevator0+de,
and throttle throttle0+dT. This reconstruction is interpretive, not a nonlinear
trajectory function. No runtime body-to-stability inertia transformation is
implemented: input inertias and derivatives must already use the analysis axes.

## Parameters and provenance

[parameters.csv](parameters.csv) lists every numerical TOML field, value, unit,
source and uncertainty status. [The configuration](../configs/illustrative_aircraft.toml)
is the executable source of truth. Main values: mass 13.5 kg; speed 25 m/s;
density 1.225 kg/m³; gravity 9.80665 m/s²; S 0.55 m²; b 2.90 m; c 0.19 m;
Ixx/Iyy/Izz/Ixz = 0.8244/1.135/1.759/0.1204 kg m²; maximum thrust 30 N.
Static curves span -4 to 10 deg, with a declared speed envelope of 20–30 m/s.
The demonstration is exclusively at 25 m/s; the envelope is an input constraint,
not evidence of validity at every speed.

No aircraft CAD/mesh/airfoil, raw aerodynamic export, mass measurement, flight
log or wind-tunnel dataset was found in the repository. The configuration
is consistent with the author's 12 December 2026 confirmation that no real
aircraft data or flight data were used in the project. It
explicitly describes inherited example values and provisional control derivatives.
Their original source and numerical uncertainty are unknown. No substitutions
were made during this polish. CG and aerodynamic reference x are optional and
absent in this case. Tail/fin/fuselage geometry fields are metadata; supplied
coefficient derivatives, rather than a geometry solver, drive these matrices.

The pre-existing optional OpenVSP adapter imports CLtot, CDtot and CMytot from
a VSPAERO alpha sweep and converts alpha degrees to radians. It retains all
rate/lateral/control derivatives from the input configuration. No `.vsp3` model
is supplied, so this path was not used or validated for the application result.
Axis, reference-point and moment-sign compatibility still require review.

## Equilibrium and dynamics

Rigid-body, small-perturbation, constant-atmosphere assumptions underpin the
decoupled models. Speed and flight-path angle are prescribed (25 m/s and zero
in the workflow). The bounded solver finds alpha, elevator and throttle from
L-W cos(gamma)=0, T-D-W sin(gamma)=0, and M=0. It uses L=qbar*S*CL,
D=qbar*S*CD, M=qbar*S*c*Cm, and T=throttle*Tmax. This is a simplified
straight-flight force balance, with thrust treated along the flight direction.
It is not full rigid-body maneuver trim.

Least-squares xtol/ftol/gtol are 1e-13, max_nfev is 1000. Acceptance uses
force residuals divided by weight and moment residual divided by weight*c,
with tolerance 1e-8. The reported `maximum_normalized_residual` instead uses
qbar*S and qbar*S*c; both normalizations are small for the showcased solution.

The governing equations are x_dot=A*x+B*du, y=C*x+D*du. The longitudinal
rows implement:

```
u_dot = Xu*u + Xw*w + Xq*q - g*cos(gamma0)*theta + X_controls*du
w_dot = (Zu*u + Zw*w + (V0+Zq)*q - g*sin(gamma0)*theta + Z_controls*du)/(1-Zw_dot)
q_dot = Mu*u + Mw*w + Mq*q + Mw_dot*w_dot + M_controls*du
theta_dot = q
```

Lateral rows implement:

```
v_dot = Yv*v + Yp*p + (Yr-V0)*r + g*cos(gamma0)*phi + Y_controls*du
p_dot = Lv*v + Lp*p + Lr*r + L_controls*du
r_dot = Nv*v + Np*p + Nr*r + N_controls*du
phi_dot = p + tan(gamma0)*r
```

L/N derivatives already include inversion of the coupled roll/yaw inertia
block, with determinant Ixx*Izz-Ixz². Force derivatives are divided by mass,
moment derivatives by the appropriate inertia. No second division occurs.
There is no automatic numerical Jacobian of a full nonlinear model.
Nonzero speed derivatives are accepted by the linearization but the trim
coefficient model does not implement matching speed dependence; restrict the
showcase to its zero speed-derivative inputs. This pre-existing limitation is
also tracked in [remaining-roadmap](remaining-roadmap.md).

## Integration, stability and practical limits

SciPy `signal.lsim` propagates an LTI system using matrix exponentials, with
linear interpolation for general sampled inputs. `simulate_step_response`
superposes ideal steps at their exact start times, using an augmented
exponential for starts between samples. **RK4 is not implemented.**
The fixed dt is an output sampling interval, not an explicit RK integration step.
The workflow uses 30 s / 0.02 s longitudinal and 15 s / 0.01 s lateral cases;
initial states and step commands are recorded in the run manifest. No random
inputs, early termination, controller sampling, or adaptive tolerances occur
in the production simulation. Non-finite result arrays are rejected.

There is no feedback controller, Q/R tuning, reference tracking, actuator
saturation/rate/delay, disturbance or noise model. Input limits constrain trim,
not the time simulation. Euler singularities are not handled; these local
kinematics are not intended for large-angle flight.

Mode labels are heuristic, supported by eigenvalues and normalized left/right
eigenvector participation, not experimentally identified modes. The illustrative
longitudinal model is asymptotically stable but lightly damped; the lateral model
has an unstable spiral pole. A growing bank response can leave the local
model's range, which is not quantified by the available data. There are no
handling-quality, robustness, hardware or flight-readiness conclusions.
