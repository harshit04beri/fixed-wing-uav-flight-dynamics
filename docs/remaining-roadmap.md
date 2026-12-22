# Roadmap for remaining improvements

This roadmap follows the earlier implementation phases in design-scope.md; its
phase numbering describes the remaining work, not a replacement for that history.

## Phase 1: Repair demonstrated numerical behavior (completed)

- Correct ideal step timing, including start times between output samples.
- Initialize the trim solver within asymmetric elevator bounds.
- Verify both changes using an analytical integrator and a feasible trim case.

## Phase 2: Align physical models and assumptions

- Define the reference conditions and partial-derivative meaning of all
  speed-dependent aerodynamic and propulsion inputs. Make trim and
  linearization consistent with the chosen model, and check its Jacobian
  against independent numerical differentiation.
- Define the neutral point explicitly for static margin or rename the existing
  reference-point calculation; document conventions and test both cases.
- Review remaining equations, signs, limitations, and dimensional conversions
  against cited sources. Correct any issues found and update tests.

## Phase 3: Independent engineering benchmark

- Select a published or independently computed case with traceable inputs,
  sign conventions, reference quantities and expected results.
- Compare trim, dimensional derivatives, matrices and poles as available;
  explain discrepancies, tolerances and any missing evidence.
- Keep illustrative data labeled as such and avoid claims of physical validation
  beyond the evidence obtained.

## Phase 4: Sensitivity and uncertainty study

- Investigate operating speed and available uncertain derivatives, inertia and
  center of gravity using a model that supports those variations consistently.
- Present assumptions, ranges, reproducible figures, trends and limitations.
- Distinguish parameter sweeps from quantified uncertainty when input
  distributions or measurement uncertainty are unavailable.

## Phase 5: Reproducibility and application presentation

- Run lint, coverage, build, distribution and supported-Python CI checks;
  address failures and document the tested environment.
- Produce a concise case study with the problem, methods, benchmark,
  engineering interpretation, limitations and reproducible commands.
- Review project metadata and public-facing claims against the evidence.

Handling-quality assessment, controller synthesis and nonlinear 6-DoF
simulation are optional future extensions and depend on adequate model and
data validation. They are not prerequisites for the benchmark case study.
