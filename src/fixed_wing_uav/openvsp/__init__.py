"""Optional OpenVSP and VSPAERO integration for aerodynamic curve generation.

This package is deliberately separate from the flight-dynamics equations.  It
loads a ``.vsp3`` model, runs a VSPAERO angle-of-attack sweep, and converts the
result into :class:`fixed_wing_uav.aerodynamic_data.AerodynamicData`.
"""

from .integration import (
    OpenVSPAnalysisResults,
    configuration_with_vspaero_polar,
    run_openvsp_analysis,
)
from .polar import VSPAeroPolar
from .runner import AlphaSweepSpec, OpenVSPError, run_alpha_sweep

__all__ = [
    "AlphaSweepSpec",
    "OpenVSPAnalysisResults",
    "OpenVSPError",
    "VSPAeroPolar",
    "configuration_with_vspaero_polar",
    "run_alpha_sweep",
    "run_openvsp_analysis",
]
