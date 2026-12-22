"""Validated VSPAERO polar data and conversion to the main workflow format."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ..aerodynamic_data import AerodynamicData

FloatArray = NDArray[np.float64]


def _coefficient_array(name: str, values: FloatArray, size: int) -> FloatArray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or array.size != size:
        raise ValueError(f"{name} must be a one-dimensional array of length {size}")
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} contains non-finite values")
    array = array.copy()
    array.setflags(write=False)
    return array


@dataclass(frozen=True)
class VSPAeroPolar:
    """Converged VSPAERO force and pitching-moment coefficients by angle.

    ``alpha_deg`` is retained in degrees because that is VSPAERO's public sweep
    interface.  The conversion to :class:`AerodynamicData` performs the single,
    explicit degrees-to-radians conversion required by the flight-dynamics model.
    """

    alpha_deg: FloatArray
    CL: FloatArray
    CD: FloatArray
    Cm: FloatArray

    def __post_init__(self) -> None:
        alpha = np.asarray(self.alpha_deg, dtype=float)
        if alpha.ndim != 1 or alpha.size < 3:
            raise ValueError("alpha_deg must contain at least three one-dimensional samples")
        if not np.all(np.isfinite(alpha)) or not np.all(np.diff(alpha) > 0.0):
            raise ValueError("alpha_deg samples must be finite and strictly increasing")
        alpha = alpha.copy()
        alpha.setflags(write=False)
        object.__setattr__(self, "alpha_deg", alpha)
        object.__setattr__(self, "CL", _coefficient_array("CL", self.CL, alpha.size))
        CD = _coefficient_array("CD", self.CD, alpha.size)
        if np.any(CD < 0.0):
            raise ValueError("VSPAERO polar contains negative CD values")
        object.__setattr__(self, "CD", CD)
        object.__setattr__(self, "Cm", _coefficient_array("Cm", self.Cm, alpha.size))

    def to_aerodynamic_data(
        self,
        template: AerodynamicData,
        *,
        provenance: str,
    ) -> AerodynamicData:
        """Replace only static curves while retaining supplied dynamic derivatives.

        VSPAERO's Phase 1 alpha sweep supplies ``CL``, ``CD``, and ``Cm``.  The
        existing rate, lateral, and control derivatives remain traceable to the
        input configuration until their dedicated VSPAERO analyses are added.
        """

        return AerodynamicData(
            provenance=provenance,
            speed_range=template.speed_range,
            alpha=np.deg2rad(self.alpha_deg),
            CL=self.CL,
            CD=self.CD,
            Cm=self.Cm,
            longitudinal=template.longitudinal,
            lateral=template.lateral,
        )

    def write_csv(self, path: str | Path) -> Path:
        """Write the imported curves as a compact review artifact."""

        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("alpha_deg", "CL", "CD", "Cm"))
            writer.writerows(zip(self.alpha_deg, self.CL, self.CD, self.Cm, strict=True))
        return destination.resolve()
