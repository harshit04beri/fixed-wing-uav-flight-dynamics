"""Bridge between an OpenVSP polar and the existing dynamics workflow."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

from ..configuration import AnalysisConfiguration
from ..workflow import AnalysisResults, run_analysis
from .polar import VSPAeroPolar
from .runner import AlphaSweepSpec, run_alpha_sweep


@dataclass(frozen=True)
class OpenVSPAnalysisResults:
    """The VSPAERO curve and the regular flight-dynamics analysis it drove."""

    analysis: AnalysisResults
    polar: VSPAeroPolar
    polar_path: Path


def configuration_with_vspaero_polar(
    configuration: AnalysisConfiguration,
    polar: VSPAeroPolar,
    model_path: str | Path,
) -> AnalysisConfiguration:
    """Return a normal analysis configuration with only static curves replaced."""

    model = Path(model_path).expanduser().resolve()
    provenance = (
        f"VSPAERO steady alpha sweep from {model}; CLtot, CDtot, and CMytot imported "
        "from the VSPAERO_Polar result. Rate, lateral, and control derivatives are "
        "retained from the input configuration."
    )
    status = (
        f"{configuration.data_status}; CL/CD/Cm imported from VSPAERO; remaining "
        "dynamic and control derivatives retain their input provenance"
    )
    return replace(
        configuration,
        aerodynamics=polar.to_aerodynamic_data(
            configuration.aerodynamics,
            provenance=provenance,
        ),
        data_status=status,
    )


def run_openvsp_analysis(
    configuration: AnalysisConfiguration,
    model_path: str | Path,
    sweep: AlphaSweepSpec,
    output_dir: str | Path = "results",
    *,
    generate_plots: bool = True,
    show_plots: bool = False,
) -> OpenVSPAnalysisResults:
    """Generate static curves with VSPAERO, then run the standard workflow."""

    polar = run_alpha_sweep(model_path, configuration.aircraft, sweep)
    vsp_configuration = configuration_with_vspaero_polar(
        configuration,
        polar,
        model_path,
    )
    analysis = run_analysis(
        vsp_configuration,
        output_dir,
        generate_plots=generate_plots,
        show_plots=show_plots,
    )
    polar_path = polar.write_csv(Path(output_dir) / "tables" / "openvsp_alpha_sweep.csv")
    return OpenVSPAnalysisResults(analysis, polar, polar_path)
