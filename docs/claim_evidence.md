# Claims, sources and contribution record

Harshit Beri confirmed on 10 December 2026: “only i worked on this with ai
assistance”. Record this as an **individual project with AI assistance**, not
team work or unaided development. Repository author metadata and git history
are consistent with the named author but do not establish line-by-line authorship.
On 12 December 2026, he confirmed the project ran from September 2025 to May 2026
as his BTech major project, completed alongside his final semester, and was
supervised by a professor at his institute. The professor's name has not been
provided. He also confirmed that no real aircraft data or flight data were used.
The provenance of individual illustrative numerical values remains unestablished;
this is distinct from uncertainty over whether real aircraft data were involved.
No continuing institutional affiliation is claimed.

The confirmed academic timeline is author-reported. November repository commits
and December polishing records do not prove which current capabilities were in
the May submission. Present the December evidence checks and documentation as
later portfolio improvements, not original project-period achievements.

## Evidence mapping

- **Verified, scoped — NASA reference modal benchmark (12 December 2026).**
  [validation/nasa_case_1](../validation/nasa_case_1/README.md) passes four
  published modal comparisons and descriptor-equation assembly checks using
  separately sourced B-747 data. Seven new tests were added by Codex at the
  author's request. A supplementary slow pitch-transfer zero discrepancy remains;
  do not claim complete transfer-function or flight validation. This work is a
  later portfolio extension, not evidence of capabilities in the May submission.

See the machine-readable [capability and contribution table](capability_evidence.csv)
for the same mapping in tabular form.

- **Verified — illustrative parameter-to-model pipeline.**
  `configs/illustrative_aircraft.toml`, `configuration.py`, `workflow.py` and the
  retained `analysis_summary.json` establish configuration → trim → matrices.
  This is not a verified real-aircraft geometry-to-aerodynamics pipeline.
- **Verified — derivative processing and state-space analysis.**
  `stability_derivatives.py`, `lateral_derivatives.py`, model builders and
  `eigen_analysis.py`; matrices, poles and participation are exported in the
  example and covered by the existing tests. Modal assignments are heuristic.
- **Verified — linear simulation and ideal steps.** `simulation.py` uses SciPy
  lsim and expm. Four histories and seven numerical-check groups are reproduced
  by `scripts/application_evidence.py`. An RK4 implementation is **unsupported**.
- **Partial — OpenVSP/VSPAERO integration.** The pre-existing untracked `openvsp/`
  adapter replaces static curves only. No `.vsp3` or aerodynamic export is
  included; no aircraft-specific run or sign-convention validation is claimed.
- **Planned only — LQR/LQI/PID, nonlinear 6-DoF.** Listed in the roadmap, absent
  as runnable model/controller implementations. Do not claim them as completed.
- **Unsupported — autonomous missions, waypoint tracking, CFD validation,
  wind-tunnel testing, hardware testing or flight validation.** No implementation
  or data supporting these claims was found. The user's main CV was not supplied
  or edited, so no direct CV-text comparison was possible.

Reproduce verified numerical claims from the repository root:

```bash
PYTHONPATH=src MPLBACKEND=Agg python3 scripts/application_evidence.py --output-dir results/claims-review
PYTHONPATH=src MPLBACKEND=Agg python3 -m unittest discover -s tests -v
```

Use a previously nonexistent output directory. Exact values and constraints are
in [verification_report.md](verification_report.md).

## Work already present versus polishing work

The existing package, data structures, configuration, equations, mode analysis,
simulation, test suite and original documentation predate this review. At entry,
README, analysis/design/validation docs, packaging metadata, simulation.py,
trim.py and two test files were modified; OpenVSP files and two roadmap/integration
documents were untracked. In particular, exact step timing and feasible elevator
initialization were already implemented. No credit for those fixes is assigned
to this polishing session.

This Codex session added the evidence runner, DOP853 comparisons, grid/zero checks,
source/artifact manifest, compact figure, parameter inventory, audit, verification
report, project brief and CV candidates. It expanded the README and cross-linked
the existing validation page. No dynamics equations or historical tests were
changed, and no existing results were overwritten. The user's confirmation
covers project ownership; technical review and understanding of application
claims remain important before presenting them as personal experience.

## Third-party sources and licensing

NumPy supplies arrays and eigensolvers; SciPy supplies bounded optimization,
LTI propagation, matrix exponentials and the independent DOP853 check;
Matplotlib supplies plotting. Their installed versions are recorded in the
manifest; these algorithms are not original inventions of the project author.
OpenVSP/VSPAERO are separate third-party tools, not authored here.

The original repository's NASA references in [conventions.md](conventions.md)
are preserved as background references. This polishing run did not perform an
equation-by-equation verification against those publications and does not claim
that the illustrative aircraft values originate from them. No new literature
or dataset attribution has been invented. The aerodynamic input provenance
remains explicitly unresolved.

Existing GPL-3.0-or-later licence and copyright notices are preserved. This review
does not establish the original source or licence of every inherited numerical
value; resolving that provenance is separate from the repository's software licence.
