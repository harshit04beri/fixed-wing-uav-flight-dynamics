# Repository audit and requirements checklist

Reviewed 10 December 2026 for the 15 December application target. The supplied
brief was treated as requirements, not proof of implemented capabilities.
Author details were updated on 12 December 2026; numerical evidence remains
the 10 December run.

**12 December benchmark addendum:** [NASA Test Case 1](../validation/nasa_case_1/README.md)
now provides a separate published-reference longitudinal modal benchmark.
**Done:** four modal comparisons, independent equation assembly, seven regression
checks and reproducible evidence. **Blocked:** supplementary slow transfer-zero
agreement (2.279% discrepancy, cause unresolved). Physical UAV validation remains
blocked. The original audit and 10 December evidence below are historical; the
original UAV configuration and example artifacts have not been changed.

## Preservation and baseline

Root: `fixed-wing-uav-flight-dynamics`; starting HEAD:
`d700b7e` (full revision in the run manifest). No applicable AGENTS.md was found
in the repository or checked ancestor directories. Existing tracked and untracked
work was copied to `/tmp/uav-polish-original` before edits; this is a local
temporary safety copy, not a durable backup. Initial status is retained in
[baseline_record.json](../examples/application_case/baseline_record.json).
No reset, history rewrite, deletion, commit, push, publication or remote change
was performed. Existing generated results were left in place; fresh directories
were used. No model-behaviour changes were made during this task.

Baseline: the initial uninstalled-package commands failed; with `PYTHONPATH=src`,
the standard CLI and all 24 tests ran. CLI plots took 28.06 s, test execution
1.231 s excluding process startup. See [verification report](verification_report.md).

## Inventory, execution and capability classification

The compact [capability/evidence table](capability_evidence.csv) records each
claim's classification, status, source, contribution and caveat.

- **Implemented and runnable:** Python package in `src/fixed_wing_uav/`; bounded
  trim, explicit derivative conversion, two four-state linear models, modal
  analysis, initial and step responses, JSON/CSV and headless PNG/SVG reporting.
  Verified by the baseline CLI, tests and retained application example.
- **Implemented and runnable:** strict illustrative input configuration in
  `configs/illustrative_aircraft.toml`; `__main__.py` and `cli.py` are the CLI
  entry; `run_full_analysis.py` remains the legacy launcher. No manual processing
  step is needed for the illustrative case. Spyder/API use remains unchanged.
- **Prototype/partial, aircraft run blocked:** `src/fixed_wing_uav/openvsp/`
  and its CLI are pre-existing untracked integration work. Local OpenVSP module
  and executables are discoverable, but no geometry input or validated export
  is supplied. Static curves alone would be replaced; dynamic/control derivatives
  retain their illustrative inputs.
- **Planned only:** LQR/LQI/PID, handling-quality standards assessment and
  nonlinear six-degree-of-freedom models, as identified in existing roadmaps.
- **Absent from repository:** RK4, waypoint navigation, autonomous missions,
  MATLAB/Simulink models, notebooks, aircraft CAD/airfoil/CFD export files and
  physical test datasets. This is not an eight-state coupled nonlinear aircraft
  simulator merely because two four-state models exist.
- **Existing supporting material:** README; configuration, conventions,
  analysis, validation and design docs; 24 tests in three files; release/CI
  configuration; licence/citation/community files. Ignored caches, distribution
  artifacts and generated `results/` were preserved, not used as primary evidence.

The earlier descriptions mentioned in the brief include RK4 and control work,
which this checkout does not substantiate. No main CV was provided. Existing
README OpenVSP claims have been qualified; “validated data models” now means
schema/sanity checks rather than physical validation. Existing numerical baseline
values agree with the reproduced result.

## P0 checklist

- **Done — audit and baseline:** inventory, capability classification, entry
  order, initial status and pre-edit baseline above and in `baseline_record.json`.
- **Done — README orientation:** engineering question, actual scope, workflow,
  figure with units/caption, tested commands, output locations, environment,
  runtime, limitations, contribution and technical links.
- **Done — minimal organisation and preservation:** existing source layout and
  launchers retained; new script and documentation added without refactoring.
- **Done — coordinates/states/units:** [model.md](model.md) and existing
  [conventions.md](conventions.md); unknown physical rudder/aileron signs and
  absent navigation/rotation reconstruction explicitly identified.
- **Done — parameter inventory and known provenance status:** [parameters.csv](parameters.csv)
  covers numerical configuration values and units. **Blocked — original physical
  data provenance/uncertainty:** no measurement or export source supplied.
- **Done — equations, equilibrium, linearization and assumptions:** source map,
  rows of the state equations, normalizations, trim tolerances and limitations
  in model.md. **Not applicable — nonlinear dynamics documentation:** absent.
- **Done — stability/modes:** actual poles, open-loop interpretation and heuristic
  naming documented and exported. **Not applicable — closed-loop modes:** absent.
- **Done — numerical simulation settings:** algorithm, initial conditions,
  sample intervals, end times and commands in model.md and manifest.
  **Not applicable — controller design/Q/R/mixed rates:** no controller exists.
- **Done — representative reproduction:** fresh-process source-checkout commands,
  retained raw output, figure, metrics and source/artifact hashes. No randomness
  exists, so seeding is **Not applicable**. Hard-coded personal source paths were
  not found in the main workflow; the new script resolves the repository root.
- **Done — Python environment specification:** observed versions in
  requirements-tested.txt and manifest. **Blocked — clean installation/release
  tooling:** missing pip/build/ruff/pytest/twine in active interpreter.
  **Not applicable — MATLAB licence/release:** no MATLAB files present.
- **Done — honest evidence classification:** numerical verification, illustrative
  demonstration and missing physical validation separated in verification report.
- **Done — compact results and interpretation:** one inspected representative
  figure; trim, phugoid and spiral findings with units and reproducible source.
  No unsupported tracking, overshoot, robustness or flight-performance metrics.
- **Done — claims/contribution record:** [claim_evidence.md](claim_evidence.md)
  maps capabilities to source and evidence and records sole work with AI assistance.
  Existing licence preserved. **Blocked — precise historical division of AI/human
  implementation and original borrowed-data attribution:** not established.
- **Done — application brief and three CV candidates:** [project_brief.md](project_brief.md).
  **Done — project dates, academic context and supervision:** author confirmed
  September 2025–May 2026, BTech major project, completion alongside the final
  semester, supervised by an institute professor. The professor's name remains
  unspecified and is not needed for the current generic description.
- **Done — change summary, validation and remaining questions:** this file,
  verification report and brief. Nothing pushed or published.

## P1 checks and justified improvements

- **Done — finite values, dimensions, parameter sanity, signs and unit-sensitive
  assembly checks:** existing 24-test suite; no duplicate cosmetic tests added.
- **Done — equilibrium and zero-perturbation checks:** retained numerical evidence.
- **Done — independent integration algorithm comparison:** four DOP853 comparisons.
- **Done — dt/dt2/dt4 output-grid consistency:** aligned initial-response histories;
  correctly distinguished from RK time-step convergence.
- **Done — reproducible metrics and small structural improvement:** one safe
  evidence command, source/artifact hashes, new-directory guard, saved check report.
- **Not applicable — linear/nonlinear agreement, closed-loop stability, actuator
  demand and controller tracking:** corresponding models absent.
- **Deferred — sensitivity/uncertainty studies:** source uncertainty is missing
  and nonzero speed-derivative assumptions need reconciliation first.
- **Blocked — independent physical benchmark and aerodynamic validation:** no
  independent reference dataset supplied; shared matrices are acknowledged.
- **Deferred — broader release checks:** tools unavailable in this interpreter;
  remote CI status was not inspected or asserted.

## P2 and handoff

**Deferred:** new controllers, nonlinear models, richer animations, extra flight
scenarios, new packaging/CI infrastructure and website/presentation work. Existing
CI/package infrastructure remains intact. These are not needed for an honest
application-ready account of the current linear-model project.

The applicable repository P0 deliverables are complete with explicit blockers;
aircraft validation and the provenance of illustrative values are not complete.
The final review checks documentation links, baseline equivalence, repeated-run
numerical artifacts, output overwrite refusal and preservation of existing work.
See the verification report for measured outcomes.

Author confirmations now recorded: sole participation with AI assistance;
September 2025–May 2026 BTech major-project timeline; supervision by an institute
professor; and no real aircraft or flight data used. These need not be reconfirmed.
If available, the original source of the illustrative coefficient/inertia values
would still improve attribution. The supervisor's name may be added if the author
wants a named acknowledgement. The December polish is separate from the academic
project period; historical feature-by-feature completion dates are not established.
