# OpenVSP and VSPAERO integration

This package isolates all OpenVSP work in `fixed_wing_uav.openvsp`.  The main
trim, derivative, state-space, simulation, and reporting modules continue to
consume the same validated `AerodynamicData` object.

## Phase 1: implemented

`uav-vsp-aero` loads an existing OpenVSP `.vsp3` aircraft model and runs a
steady VSPAERO angle-of-attack sweep. It maps the final `VSPAERO_Polar` result
fields as follows:

| VSPAERO field | Flight-dynamics curve |
| --- | --- |
| `Alpha` (degrees) | `alpha` (radians) |
| `CLtot` | `CL` |
| `CDtot` | `CD` |
| `CMytot` | `Cm` |

The supplied TOML file is a **baseline configuration**. Its aircraft geometry,
mass properties, speed envelope, and the rate, lateral, and control
derivatives remain inputs. Its `CL`, `CD`, and `Cm` arrays are replaced by the
VSPAERO sweep before the ordinary flight-dynamics workflow runs.

Run an eight-point sweep from -4 to 10 degrees:

```bash
uav-vsp-aero \
  --config configs/illustrative_aircraft.toml \
  --model path/to/aircraft.vsp3 \
  --alpha-start-deg -4 \
  --alpha-end-deg 10 \
  --alpha-points 8 \
  --output-dir results-from-vsp
```

OpenVSP's compiled Python API must match the interpreter that launches this
command. The locally installed OpenVSP build is for Python 3.12. During source
development, use `PYTHONPATH=src python3 -m fixed_wing_uav.openvsp.cli` before
the command above; an editable project installation exposes the same command as
`uav-vsp-aero`.

The normal artifacts are written to the output directory. The imported curve
is also saved as `tables/openvsp_alpha_sweep.csv`, and its source is recorded
in `analysis_summary.json` through aerodynamic provenance and data status.

The VSP model must contain the intended aircraft geometry and reference setup.
Phase 1 explicitly uses VSPAERO's thin-geometry vortex-lattice method for the
steady sweep; fuselage viscous and profile-drag effects are therefore outside
this estimate.
The sweep sets `Sref`, `bref`, and `cref` from the baseline configuration. If
that configuration declares `center_of_gravity_x_m`, it also sets VSPAERO's
`Xcg`; otherwise, the model's saved VSPAERO CG setting is retained. `CMytot`
must therefore represent a positive nose-up pitching moment about the same CG
used by the flight-dynamics configuration. OpenVSP's API clears its global
model session before and after the run, and VSPAERO writes its native solver
files beside the supplied `.vsp3` file.

VSPAERO is a potential-flow analysis. Treat its output as a traceable estimate
to validate against appropriate CFD, wind-tunnel, or flight-test data before
using it as an aircraft prediction.

## Later phases

1. Run VSPAERO stability and control-surface analyses to supply rate, lateral,
   and control derivatives with explicit axis and sign conversion.
2. Add a versioned TOML `openvsp` source section so static curves no longer
   need placeholder arrays in the baseline configuration.
3. Add geometry construction and design-variable studies from project input.

The implementation keeps these phases outside the flight-dynamics equations,
so their review and validation can proceed independently.

## References

- [OpenVSP Python API documentation](https://openvsp.org/pyapi_docs/latest/)
- [OpenVSP VSPAERO example](https://github.com/OpenVSP/OpenVSP/tree/main/vspaero_ex/Swept_Wing_API)
