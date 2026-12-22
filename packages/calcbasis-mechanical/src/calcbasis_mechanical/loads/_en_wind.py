"""Shared pieces for EN 1991-1-4 wind actions."""

from __future__ import annotations

from collections.abc import Sequence

from calcbasis import CalcError, Param, Source

AIR_DENSITY = 1.25  # kg/m³, recommended value (4.5(1) and E.1.3.3)


def en1991_1_4(section: str, note: str) -> Source:
    return Source(
        title="EN 1991-1-4:2005+A1:2010, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note + " Recommended values; a National Annex may set others. Read from a public PDF copy.",
    )


def interpolate(points: Sequence[tuple[float, float]], x: float) -> float:
    """Piecewise linear value at x, held at the end values outside the points."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def need(v, calc_id: str, names: Sequence[str], why: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"{calc_id}: {why} needs {', '.join(missing)}.", hint=why)


def length(name: str, text: str, symbol: str, *, required: bool = True, zero: bool = False) -> Param:
    return Param(
        name, text, unit="m", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero
    )  # fmt: skip


def scruton(damping: float, mass: float, density: float, width: float) -> float:
    """Expression (E.4)."""
    return 2.0 * damping * mass / (density * width**2)


DAMPING = Param(
    "log_decrement",
    "Structural damping as logarithmic decrement (Annex F.5 or a measurement).",
    symbol="δ_s",
    hard_min=0.0,
    hard_min_exclusive=True,
    required=False,
)
MASS = Param(
    "equivalent_mass",
    "Equivalent mass per unit length of the mode (Annex F.4).",
    unit="kg/m",
    symbol="m_e",
    hard_min=0.0,
    hard_min_exclusive=True,
    required=False,
)
DENSITY = Param(
    "air_density",
    "Air density.",
    unit="kg/m^3",
    symbol="ρ",
    hard_min=0.0,
    hard_min_exclusive=True,
    default=AIR_DENSITY,
    default_reason="Recommended value of EN 1991-1-4.",
)
FREQUENCY = Param(
    "natural_frequency",
    "Natural frequency of the cross-wind bending mode.",
    unit="Hz",
    symbol="n_y",
    hard_min=0.0,
    hard_min_exclusive=True,
)
