# NASA Test Case 1: independent longitudinal modal benchmark

Added 12 December 2026 as a separate portfolio extension. **Modal benchmark:
PASS. Supplementary pitch-transfer check: one unresolved discrepancy.** This
is verification against published aircraft calculations, not physical validation
of the original illustrative UAV. The UAV inputs, code and retained outputs are
unchanged.

## Run and inspect

From the repository root, using the existing tested NumPy/SciPy/Matplotlib environment:

```bash
PYTHONPATH=src MPLBACKEND=Agg python3 -m validation.nasa_case_1 --output-dir results/nasa-case-1-review
PYTHONPATH=src MPLBACKEND=Agg python3 -m unittest tests.test_nasa_case1 -v
PYTHONPATH=src MPLBACKEND=Agg python3 -m unittest discover -s tests -v
```

Use a fresh output directory: existing directories are refused. Add `--no-plots`
to omit the figure. No network access, NASA download, OpenVSP, MATLAB or GPU is
needed to run the retained case. This is repository-only benchmark code, not a
new installed package entry point. Expected runtime is a few seconds on the
tested laptop environment. The command exits nonzero on modal/assembly failure;
supplementary discrepancies are printed and retained but do not change the
**modal-only** exit status. Consumers must inspect both report status fields.

- [case.json](case.json): transcribed source inputs, units, conditions, references
  and acceptance policy; kept separate from the UAV TOML schema.
- [benchmark.py](benchmark.py): unit adapter, existing builder call, independent
  implicit-equation check and comparisons.
- [results and figure](evidence/): numerical evidence and reproducible manifest.
- [regression tests](../../tests/test_nasa_case1.py): seven focused checks.
- [source extract](source_extract.pdf): eight unaltered NASA pages for offline review.

![NASA benchmark modal comparison and diagnostic response](evidence/benchmark_overview.png)

The left panel compares calculated poles against poles reconstructed from NASA's
rounded modal factors. The right panel is a new diagnostic simulation, not a NASA
time-response reference or flight trace. Its initial state is u=0.1 m/s,
w=q=0, theta=0.1 deg; input is zero; duration 600 s; output spacing 0.2 s.
Production LTI propagation is used unchanged. The long interval captures the
slow phugoid; no controller, actuator or disturbance model is introduced.

## Reference selection and compatibility

Source: R. K. Heffley and W. F. Jewell, *Aircraft Handling Qualities Data*,
NASA CR-2144, December 1972. [NASA catalogue](https://ntrs.nasa.gov/citations/19730003312)
and [complete PDF](https://ntrs.nasa.gov/api/citations/19730003312/downloads/19730003312.pdf).
NASA lists the report as public-use government work; the extract retains its
original page labels. Full-download SHA-256 is recorded in case.json; the
extract's checksum is recorded in each run manifest.

**Repository case number 1 is NASA B-747 flight condition 4**, not source F/C 1.
Table IX-3 specifies sea level, Mach 0.65, speed 726 ft/s = 221.2848 m/s,
alpha0=0 deg and gamma0=0 deg. Body and stability axes therefore coincide;
the source's W0 is zero and theta0=alpha0+gamma0=0. This avoids an unsupported
body/stability-axis transformation. This adapter rejects nonzero alpha or gamma.
The report's Boeing data came from simulator description D6-30643 (p. 211).
Do not call the benchmark a newly measured flight dataset or a UAV aircraft model.

NASA TM-78678 was considered first. Appendix G explicitly has no zero-wind-shear
dynamics check case for its first three programs. Those published cases were
not forced through this no-wind-shear model. The CR-2144 case uses compatible
four-state, bare-airframe longitudinal equations and published modal factors.

Source extract page map (extract page → complete PDF page → printed page):

1. 217 → 211: Boeing data provenance.
2. 235 → 229: Table IX-3, operating condition.
3. 236 → 230: Table IX-4, dimensional derivatives.
4. 237 → 231: Table IX-5, bare-airframe elevator transfer factors.
5. 327 → A-5: force axes and elevator sign.
6. 331 → A-9: parameter mnemonics.
7. 333 → A-11: factored polynomial notation.
8. 345 → C-1: longitudinal equations.

Values were read from rendered tables, not accepted from OCR alone. No separate
errata sheet occurs in the downloaded CR-2144 PDF; this is not a claim that no
external corrections exist. The TM-78678 errata do not apply to CR-2144.

## Input mapping and equations checked

State order is [u,w,q,theta], in [m/s,m/s,rad/s,rad]. Positive x is forward,
z downward, theta nose-up. Positive elevator is nose-down for the aft surface.
NASA's starred Xu/Zu/Mu are used directly as the supplied dimensional
acceleration derivatives: no additional mass/inertia division is performed.
Table IX-4 supplies the inputs in feet and seconds. Under 1 ft = 0.3048 m:

- Xu, Xw, Zu, Zw, Mq and Zw_dot retain their numerical values.
- Zq, X_delta_e and Z_delta_e multiply by 0.3048.
- Mu, Mw and Mw_dot divide by 0.3048.
- M_delta_e is unchanged; all angular inputs are radians.

The acceleration-derivative units in case.json follow the governing equations:
Zw_dot is dimensionless, Zq is ft/s and Mw_dot is 1/ft before conversion.
The mnemonic page has inconsistent unit labels for these terms; those labels
are not used to override dimensional consistency of Appendix C-1.

With d denoting the source derivatives, the independent check assembles:

```
E = [[1, 0,          0, 0],
     [0, 1-Zw_dot,  0, 0],
     [0, -Mw_dot,   1, 0],
     [0, 0,          0, 1]]
F = [[Xu, Xw, 0,       -g],
     [Zu, Zw, U0+Zq,    0],
     [Mu, Mw, Mq,       0],
     [0,  0,  1,        0]]
G = [X_delta_e, Z_delta_e, M_delta_e, 0]^T
E*x_dot = F*x + G*delta_e
```

The source neglects Xu_dot, Zu_dot, Mu_dot and Xw_dot in its reduced expressions.
No axial pitch-rate derivative is tabulated; Xq=0 is an explicit reduction.
We retain the tabulated Zq in the general state equations. Standard gravity
9.80665 m/s² is an explicit convention, not a fitted value. No trim is solved.

The benchmark calls the existing `build_longitudinal_model` using small views
containing only gravity, speed and gamma, which are the attributes it consumes.
No fictitious full aircraft geometry, mass or trim residuals are populated.
Only the elevator column is retained. The builder's unused zero throttle column
does not represent NASA thrust derivatives or a validated propulsion model.

The source equations are independently solved as a descriptor system in imperial
units. State scaling S=diag(0.3048,0.3048,1,1) converts its A/B to SI for comparison
with the production builder. Generalized eigenvalues of (F,E) also check the
explicit eigenvalue calculation. This is an independent assembly route from the
same equations, not a second physical reference. Published modal factors provide
the external numerical reference.

## Acceptance policy and results

The four modal scalar checks use **one last displayed decimal unit** as an
absolute agreement band: 0.001 for each damping ratio, 0.0001 rad/s for phugoid
frequency and 0.01 rad/s for short-period frequency. The printed tables provide
rounded inputs and outputs, so machine-precision agreement is inappropriate.
This conservative presentation-precision criterion is not a statistical
uncertainty interval, nor proof that all differences are caused by rounding.

NASA's factor convention is s²+2*zeta*omega_n*s+omega_n². Poles reconstructed
from its rounded factors are explicitly labelled **derived reference poles**.
One-to-one matching is independent of eigensolver output order. Pole tolerances
propagate the same scalar bands using a conservative derivative bound.
Matrix assembly tolerances are per-component atol=rtol=1e-12 in SI; generalized
pole comparison uses 1e-10 s⁻¹, allowing roundoff well below source precision.

Observed modal comparisons:

- Phugoid damping ratio: 0.110009424 versus 0.110; error 0.00857% — PASS.
- Phugoid natural frequency: 0.0368275484 versus 0.0368 rad/s;
  error 0.07486% — PASS.
- Short-period damping ratio: 0.637044596 versus 0.637; error 0.00700% — PASS.
- Short-period natural frequency: 1.63587660 versus 1.63 rad/s;
  error 0.3605% — PASS within the declared 0.01 rad/s band.

Both pole pairs are stable. The external reference agrees to within 0.361% for
these four quantities, under the stated acceptance criteria. This is not a
universal 0.361% model-accuracy claim. Full A/B, modes, matched poles and absolute
errors are retained in [benchmark_results.json](evidence/benchmark_results.json).

**Supplementary finding: unresolved slow pitch-transfer zero.** Using the same
model's theta/elevator transfer function gives gain -2.06238982 (NASA -2.07),
slow inverse time 0.0124105347 s⁻¹ (NASA 0.0127), and fast inverse time
0.952407697 s⁻¹ (NASA 0.952). Gain and fast factor meet the same last-digit rule.
The slow factor differs by 2.279%, exceeding its 0.0001 s⁻¹ band. The zero itself
is negative: -0.0124105347 s⁻¹. No parameter or expected value was adjusted to
hide this discrepancy. Rounded derivatives, source approximations or source
inconsistency remain possible explanations, not established causes. A full
transfer-function benchmark is **not passed**; resolving this would require
additional source detail. The modal-only scope is explicit in the CLI exit code,
report fields and application wording.

## Verification, preservation and scope

Seven new tests exercise published modal results, source-equation residuals,
unit-conversion covariance and elevator sign, eigenvalue matching, rejection of
unaligned axes, detection of an intentionally corrupted pitch derivative, and
output overwrite protection. With the 24 original tests, **31 tests pass**.
The supplementary factor discrepancy is a reported engineering finding, not
counted as a passing test of full transfer-function agreement.

The source-checkout environment remains Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4
and Matplotlib 3.6.3. No new dependency was needed. Only the new benchmark and
documentation were added/updated; production model equations were not changed.
The original config, retained application-case artifacts and pre-existing source
files are checked against pre-task SHA-256 hashes in the preservation record.

Final acceptance: [acceptance_record.json](evidence/acceptance_record.json) confirms
all 34 protected files are byte-identical and the original UAV summary reproduces
exactly. A fresh-process NASA rerun reproduced all runner-generated artifacts
byte-for-byte. The descriptor comparison's largest A-component discrepancy was
2.84e-14 in its SI units; B matched exactly; generalized poles differed by at most
7.69e-14 s⁻¹. The [test log](evidence/unittest.txt) records all 31 passing tests.
These two post-run context files are not included in the runner's artifact-hash
map; the manifest covers the generated report, comparison CSV, response and figure.

This checks dimensional-derivative mapping, longitudinal A/B assembly, units and
modal computation for **one compatible condition**. It does not verify the
coefficient-to-derivative pipeline, trim solver, lateral dynamics, aircraft
geometry, controller, nonlinear motion or physical flight performance. The
source data must not be substituted for the original illustrative UAV data.

Suitable application wording, explicitly dated as a December 2026 extension:

> Benchmarked longitudinal matrix assembly and modal analysis against a published
> NASA B-747 reference, reproducing four modal quantities within 0.361% and
> documenting an unresolved supplementary transfer-zero discrepancy.
