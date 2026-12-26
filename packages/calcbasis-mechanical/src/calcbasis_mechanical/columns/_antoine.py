"""The Antoine equation of the vapour pressure in any of its usual sets of units."""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import Param

from ._common import ZERO, own, scope_error

UNITS = {"mmHg": 0.133322387415, "kPa": 1.0, "bar": 100.0, "Pa": 0.001}

ANTOINE = own(
    "Antoine equation with its derivative",
    "The equation is a definition of the constants A, B and C; boiling point, slope and heat of vaporization are "
    "derived from it. The constants belong to the user, with their source.",
)

BASIS = (
    Param("pressure_basis", "Unit of the pressure for which the constants hold.", kind="choice", choices=tuple(UNITS)),
    Param("logarithm", "Logarithm of the constants.", kind="choice", choices=("log10", "ln")),
    Param(
        "temperature_basis",
        "Unit of the temperature for which the constants hold.",
        kind="choice",
        choices=("degC", "K"),
    ),
)


def constants(suffix: str = "", who: str = "") -> tuple[Param, Param, Param]:
    """Inputs A, B and C, with a suffix for one of several components."""
    tail = f"_{suffix}" if suffix else ""
    return (
        Param(f"antoine_a{tail}", f"Antoine constant A{who}.", symbol=f"A{tail}", hard_min=-100.0, hard_max=100.0),
        Param(
            f"antoine_b{tail}",
            f"Antoine constant B{who}, written with a plus sign.",
            symbol=f"B{tail}",
            hard_min=0.0,
            hard_min_exclusive=True,
            hard_max=1e5,
        ),
        Param(
            f"antoine_c{tail}",
            f"Antoine constant C{who}, with its sign.",
            symbol=f"C{tail}",
            hard_min=-1000.0,
            hard_max=1000.0,
        ),
    )


@dataclass(frozen=True)
class Antoine:
    """ln p = ln u + k·[A − B/(T + C)] with p in kPa; k is ln 10 or 1."""

    calc_id: str
    a: float
    b: float
    c: float
    unit: float
    k: float
    shift: float

    def log_pressure(self, t: float) -> float:
        below = t + self.shift + self.c
        if below <= 0.0:
            raise scope_error(
                self.calc_id,
                f"{t:.4g} °C lies below the pole of the Antoine equation.",
                "Check the constants and the units they belong to.",
            )
        return math.log(self.unit) + self.k * (self.a - self.b / below)

    def pressure(self, t: float) -> float:
        log = self.log_pressure(t)
        if log > 20.0:
            raise scope_error(
                self.calc_id,
                f"the vapour pressure at {t:.4g} °C is above any that the equation covers.",
                "Check the constants and the units they belong to.",
            )
        return math.exp(log)

    def temperature(self, pressure: float) -> float:
        rest = self.a - math.log(pressure / self.unit) / self.k
        if rest <= 0.0:
            raise scope_error(
                self.calc_id,
                f"the Antoine equation never reaches {pressure:.4g} kPa.",
                "Check the constants and the units they belong to.",
            )
        t = self.b / rest - self.c - self.shift
        if not -ZERO <= t <= 5000.0:
            raise scope_error(
                self.calc_id,
                f"the boiling point at {pressure:.4g} kPa would be {t:.4g} °C.",
                "Check the constants and the units they belong to.",
            )
        return t

    def slope(self, t: float) -> float:
        """d ln p/dT in 1/K."""
        return self.k * self.b / (t + self.shift + self.c) ** 2


def antoine(calc_id: str, v, row=None, suffix: str = "") -> Antoine:
    row, tail = row or v, f"_{suffix}" if suffix else ""
    return Antoine(
        calc_id,
        row[f"antoine_a{tail}"],
        row[f"antoine_b{tail}"],
        row[f"antoine_c{tail}"],
        UNITS[v["pressure_basis"]],
        math.log(10.0) if v["logarithm"] == "log10" else 1.0,
        ZERO if v["temperature_basis"] == "K" else 0.0,
    )
