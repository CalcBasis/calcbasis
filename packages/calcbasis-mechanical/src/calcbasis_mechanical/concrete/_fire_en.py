"""Pieces that the calculations of fires and of tanks to EN 1992-1-2 and EN 1992-3 share."""

from __future__ import annotations

from calcbasis import Param

from ..foundations._gb import _read

__all__ = [
    "AGGREGATE",
    "BAR_PROCESS",
    "SCOPE_FIRE",
    "concrete_in_fire",
    "en1992_3",
    "en1992_fire",
    "interpolate",
    "steel_in_fire",
]

en1992_fire = _read(
    "EN 1992-1-2:2004 with AC:2008, Eurocode 2, Design of concrete structures, Structural fire design",
    "CEN",
    2004,
    "https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.2.2004.pdf",
)
en1992_3 = _read(
    "EN 1992-3:2006, Eurocode 2, Design of concrete structures, Liquid retaining and containment structures",
    "CEN",
    2006,
    "https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.3.2006.pdf",
)
SCOPE_FIRE = "Uses the values that EN 1992-1-2 recommends. A National Annex may change them."
_DEGREES = (20.0, *(100.0 * i for i in range(1, 13)))
# Table 3.1: strength of the concrete over f_ck
_CONCRETE = {
    "siliceous": (1.0, 1.0, 0.95, 0.85, 0.75, 0.60, 0.45, 0.30, 0.15, 0.08, 0.04, 0.01, 0.0),
    "calcareous": (1.0, 1.0, 0.97, 0.91, 0.85, 0.74, 0.60, 0.43, 0.27, 0.15, 0.06, 0.02, 0.0),
}
# Table 3.1: strain at the highest stress and at the end of the curve, in 1/1000. No values at 1200 °C
_PEAK = (2.5, 4.0, 5.5, 7.0, 10.0, 15.0, 25.0, 25.0, 25.0, 25.0, 25.0, 25.0)
_END = (20.0, 22.5, 25.0, 27.5, 30.0, 32.5, 35.0, 37.5, 40.0, 42.5, 45.0, 47.5)
# Table 3.2a, class N: yield strength, proportional limit and modulus over their values at 20 °C
_STEEL = {
    "hot_rolled": (
        (1.0, 1.0, 1.0, 1.0, 1.0, 0.78, 0.47, 0.23, 0.11, 0.06, 0.04, 0.02, 0.0),
        (1.0, 1.0, 0.81, 0.61, 0.42, 0.36, 0.18, 0.07, 0.05, 0.04, 0.02, 0.01, 0.0),
        (1.0, 1.0, 0.90, 0.80, 0.70, 0.60, 0.31, 0.13, 0.09, 0.07, 0.04, 0.02, 0.0),
    ),
    "cold_worked": (
        (1.0, 1.0, 1.0, 1.0, 0.94, 0.67, 0.40, 0.12, 0.11, 0.08, 0.05, 0.03, 0.0),
        (1.0, 0.96, 0.92, 0.81, 0.63, 0.44, 0.26, 0.08, 0.06, 0.05, 0.03, 0.02, 0.0),
        (1.0, 1.0, 0.87, 0.72, 0.56, 0.40, 0.24, 0.08, 0.06, 0.05, 0.03, 0.02, 0.0),
    ),
}
AGGREGATE = Param(
    "aggregate",
    "siliceous: gravel, granite, quartzite and similar. calcareous: at least 80 % limestone or other lime stone by mass.",
    kind="choice",
    choices=("siliceous", "calcareous"),
    default="siliceous",
    default_reason="it loses more strength, so it is the safe choice",
)
BAR_PROCESS = Param(
    "bar_process",
    "How the bars were made: hot_rolled or cold_worked.",
    kind="choice",
    choices=("hot_rolled", "cold_worked"),
    default="hot_rolled",
    default_reason="most ribbed bars",
)


def interpolate(points: tuple[tuple[float, float], ...], x: float) -> float:
    """Straight lines between the points, and the end values outside."""
    if x <= points[0][0]:
        return points[0][1]
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return points[-1][1]


def _row(values: tuple[float, ...], temperature: float) -> float:
    return interpolate(tuple(zip(_DEGREES, values, strict=False)), temperature)


def concrete_in_fire(aggregate: str, temperature: float) -> tuple[float, float, float]:
    """f_c,θ/f_ck, and the strains ε_c1,θ and ε_cu1,θ in 1/1000."""
    return _row(_CONCRETE[aggregate], temperature), _row(_PEAK, temperature), _row(_END, temperature)


def steel_in_fire(process: str, temperature: float) -> tuple[float, float, float]:
    """f_sy,θ/f_yk, f_sp,θ/f_yk and E_s,θ/E_s."""
    strength, limit, modulus = (_row(values, temperature) for values in _STEEL[process])
    return strength, limit, modulus
