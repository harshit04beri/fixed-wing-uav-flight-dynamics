"""Direct, optional OpenVSP API adapter for VSPAERO alpha sweeps."""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import Any

import numpy as np

from ..aircraft_parameters import Aircraft
from .polar import VSPAeroPolar

_GEOMETRY_ANALYSIS = "VSPAEROComputeGeometry"
_SWEEP_ANALYSIS = "VSPAEROSweep"
_POLAR_RESULT = "VSPAERO_Polar"
_POLAR_FIELDS = ("Alpha", "CLtot", "CDtot", "CMytot")


class OpenVSPError(RuntimeError):
    """Raised when an OpenVSP analysis cannot produce a usable polar."""


class OpenVSPUnavailableError(OpenVSPError):
    """Raised when the optional ``openvsp`` Python package cannot be imported."""


@dataclass(frozen=True)
class AlphaSweepSpec:
    """One steady VSPAERO alpha sweep in degrees."""

    alpha_start_deg: float
    alpha_end_deg: float
    alpha_points: int
    wake_iterations: int = 5

    def __post_init__(self) -> None:
        if not all(isfinite(value) for value in (self.alpha_start_deg, self.alpha_end_deg)):
            raise ValueError("alpha sweep limits must be finite")
        if self.alpha_start_deg >= self.alpha_end_deg:
            raise ValueError("alpha_start_deg must be less than alpha_end_deg")
        if (
            isinstance(self.alpha_points, bool)
            or not isinstance(self.alpha_points, int)
            or self.alpha_points < 3
        ):
            raise ValueError("alpha_points must be an integer of at least three")
        if (
            isinstance(self.wake_iterations, bool)
            or not isinstance(self.wake_iterations, int)
            or self.wake_iterations < 1
        ):
            raise ValueError("wake_iterations must be a positive integer")


def _load_openvsp() -> Any:
    try:
        return importlib.import_module("openvsp")
    except ModuleNotFoundError as error:
        raise OpenVSPUnavailableError(
            "OpenVSP's Python API is unavailable. Install a build matching the active "
            "Python version, then ensure 'import openvsp' succeeds."
        ) from error


def _set_double(api: Any, analysis: str, name: str, value: float) -> None:
    api.SetDoubleAnalysisInput(analysis, name, [float(value)], 0)


def _set_integer(api: Any, analysis: str, name: str, value: int) -> None:
    api.SetIntAnalysisInput(analysis, name, [int(value)], 0)


def _configure_vortex_lattice(api: Any, analysis: str) -> None:
    """Select VSPAERO's thin-geometry vortex-lattice analysis explicitly."""

    _set_integer(api, analysis, "GeomSet", api.SET_NONE)
    _set_integer(api, analysis, "ThinGeomSet", api.SET_ALL)


def _polar_result_id(api: Any, sweep_result_id: str) -> str:
    result_ids = tuple(api.GetStringResults(sweep_result_id, "ResultsVec"))
    polar_ids = tuple(
        result_id
        for result_id in result_ids
        if api.GetResultsName(result_id) == _POLAR_RESULT
    )
    if len(polar_ids) != 1:
        raise OpenVSPError(
            f"expected one {_POLAR_RESULT} result, found {len(polar_ids)}"
        )
    return polar_ids[0]


def _series(api: Any, result_id: str, field: str, expected_size: int) -> np.ndarray:
    values = np.asarray(api.GetDoubleResults(result_id, field), dtype=float)
    if values.ndim != 1 or values.size != expected_size:
        raise OpenVSPError(
            f"VSPAERO result {field} has {values.size} values; expected {expected_size}"
        )
    return values


def _extract_polar(api: Any, sweep_result_id: str, expected_size: int) -> VSPAeroPolar:
    result_id = _polar_result_id(api, sweep_result_id)
    available = set(api.GetAllDataNames(result_id))
    missing = sorted(set(_POLAR_FIELDS) - available)
    if missing:
        raise OpenVSPError(f"VSPAERO polar is missing result fields: {missing}")
    alpha, lift, drag, pitching_moment = (
        _series(api, result_id, field, expected_size) for field in _POLAR_FIELDS
    )
    return VSPAeroPolar(alpha, lift, drag, pitching_moment)


def run_alpha_sweep(
    model_path: str | Path,
    aircraft: Aircraft,
    sweep: AlphaSweepSpec,
    *,
    vsp_api: Any | None = None,
) -> VSPAeroPolar:
    """Run VSPAERO and return ``CL``, ``CD``, and ``Cm`` curves from a ``.vsp3`` model.

    The supplied VSP model must already contain its complete aircraft geometry,
    reference axes, and any intended control-surface settings.  The model is
    loaded into OpenVSP's global session and that session is cleared before and
    after the sweep.  VSPAERO's normal solver artifacts are written beside the
    model by OpenVSP.
    """

    source = Path(model_path).expanduser().resolve()
    if source.suffix.lower() != ".vsp3":
        raise ValueError(f"OpenVSP model must have a .vsp3 extension: {source}")
    if not source.is_file():
        raise FileNotFoundError(f"OpenVSP model does not exist: {source}")

    api = vsp_api if vsp_api is not None else _load_openvsp()
    api.ClearVSPModel()
    try:
        api.ReadVSPFile(str(source))
        api.SetAnalysisInputDefaults(_GEOMETRY_ANALYSIS)
        _configure_vortex_lattice(api, _GEOMETRY_ANALYSIS)
        api.ExecAnalysis(_GEOMETRY_ANALYSIS)

        api.SetAnalysisInputDefaults(_SWEEP_ANALYSIS)
        _configure_vortex_lattice(api, _SWEEP_ANALYSIS)
        _set_double(api, _SWEEP_ANALYSIS, "Sref", aircraft.S)
        _set_double(api, _SWEEP_ANALYSIS, "bref", aircraft.b)
        _set_double(api, _SWEEP_ANALYSIS, "cref", aircraft.c)
        _set_double(api, _SWEEP_ANALYSIS, "Vinf", aircraft.reference_speed)
        _set_double(api, _SWEEP_ANALYSIS, "Rho", aircraft.air_density)
        if aircraft.center_of_gravity_x is not None:
            _set_double(api, _SWEEP_ANALYSIS, "Xcg", aircraft.center_of_gravity_x)
        _set_double(api, _SWEEP_ANALYSIS, "AlphaStart", sweep.alpha_start_deg)
        _set_double(api, _SWEEP_ANALYSIS, "AlphaEnd", sweep.alpha_end_deg)
        _set_integer(api, _SWEEP_ANALYSIS, "AlphaNpts", sweep.alpha_points)
        _set_integer(api, _SWEEP_ANALYSIS, "WakeNumIter", sweep.wake_iterations)

        sweep_result_id = api.ExecAnalysis(_SWEEP_ANALYSIS)
        if not sweep_result_id:
            raise OpenVSPError("VSPAERO sweep returned no result identifier")
        return _extract_polar(api, sweep_result_id, sweep.alpha_points)
    finally:
        api.ClearVSPModel()
