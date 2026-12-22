"""Shared pieces for EN 1998-1 seismic actions."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param, Source

GRAVITY = 9.80665  # m/s²


def en1998_1(section: str, note: str) -> Source:
    return Source(
        title="EN 1998-1:2004, Eurocode 8: Design of structures for earthquake resistance — Part 1: General rules, "
        "seismic actions and rules for buildings",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note
        + " Recommended values; a National Annex may set others. Read from a public PDF copy of the 2004 text with "
        "corrigendum AC1; amendment A1:2013 was not read.",
    )


class Shape(NamedTuple):
    """Soil factor and corner periods of a horizontal spectrum."""

    soil: float
    t_b: float
    t_c: float
    t_d: float


# Recommended parameters of Tables 3.2 and 3.3
SPECTRUM = {
    "type_1": {
        "A": Shape(1.0, 0.15, 0.4, 2.0),
        "B": Shape(1.2, 0.15, 0.5, 2.0),
        "C": Shape(1.15, 0.20, 0.6, 2.0),
        "D": Shape(1.35, 0.20, 0.8, 2.0),
        "E": Shape(1.4, 0.15, 0.5, 2.0),
    },
    "type_2": {
        "A": Shape(1.0, 0.05, 0.25, 1.2),
        "B": Shape(1.35, 0.05, 0.25, 1.2),
        "C": Shape(1.5, 0.10, 0.25, 1.2),
        "D": Shape(1.8, 0.10, 0.30, 1.2),
        "E": Shape(1.6, 0.05, 0.25, 1.2),
    },
}
CUSTOM = ("soil_factor", "period_tb", "period_tc", "period_td")


def spectrum_shape(v, calc_id: str) -> Shape:
    if v["ground_type"] != "custom":
        return SPECTRUM[v["spectrum_type"]][v["ground_type"]]
    missing = [n for n in CUSTOM if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{calc_id}: ground type custom needs {', '.join(missing)}.",
            hint="Take S, T_B, T_C and T_D from the National Annex or a site study.",
        )
    shape = Shape(*(v[n] for n in CUSTOM))
    if not shape.t_b <= shape.t_c <= shape.t_d:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the corner periods must satisfy T_B ≤ T_C ≤ T_D.",
            hint="Check the three corner periods.",
        )
    return shape


def elastic_spectrum(period: float, zero: float, plateau: float, shape: Shape) -> float:
    """Expressions (3.2) to (3.5) and (3.8) to (3.11): from `zero` at T = 0 to `plateau`, then falling."""
    if period < shape.t_b:
        return zero + (plateau - zero) * period / shape.t_b
    if period <= shape.t_c:
        return plateau
    if period <= shape.t_d:
        return plateau * shape.t_c / period
    return plateau * shape.t_c * shape.t_d / period**2


def design_spectrum(period: float, ground: float, shape: Shape, q: float, beta: float) -> tuple[float, bool]:
    """S_d of expressions (3.13) to (3.16) and whether the lower bound β a_g governs."""
    top = ground * shape.soil
    value = elastic_spectrum(period, 2.0 / 3.0 * top, 2.5 / q * top, shape)
    if period > shape.t_c and value < beta * ground:
        return beta * ground, True
    return value, False


def damping_factor(damping_percent: float) -> float:
    """η of expression (3.6)."""
    return max(math.sqrt(10.0 / (5.0 + damping_percent)), 0.55)


GROUND_ACCELERATION = Param(
    "ground_acceleration",
    "Design ground acceleration on type A ground, a_g = γ_I a_gR (mechanical/L-7002).",
    unit="m/s^2",
    symbol="a_g",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=10.0,
)
GROUND_TYPE = Param(
    "ground_type",
    "Ground type A to E of Table 3.1, or custom for your own S, T_B, T_C and T_D.",
    kind="choice",
    choices=("A", "B", "C", "D", "E", "custom"),
)
SPECTRUM_TYPE = Param(
    "spectrum_type",
    "type_1, or type_2 where the governing earthquakes have a surface-wave magnitude not above 5.5.",
    kind="choice",
    choices=("type_1", "type_2"),
    default="type_1",
    default_reason="Regions with larger earthquakes.",
)
PERIOD = Param("period", "Vibration period.", unit="s", symbol="T", hard_min=0.0)
BEHAVIOUR = Param(
    "behaviour_factor",
    "Behaviour factor of the structure in the direction considered (Sections 5 to 9).",
    symbol="q",
    hard_min=1.0,
    hard_max=10.0,
)
LOWER_BOUND = Param(
    "lower_bound_factor",
    "Lower bound factor of the horizontal design spectrum.",
    symbol="β",
    hard_min=0.0,
    hard_max=1.0,
    default=0.2,
    default_reason="Recommended value of 3.2.2.5(4).",
)


def _corner(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, unit="s", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=False
    )  # fmt: skip


CUSTOM_PARAMS = (
    Param(
        "soil_factor",
        "Soil factor, for ground type custom.",
        symbol="S",
        hard_min=0.0,
        hard_min_exclusive=True,
        required=False,
    ),
    _corner("period_tb", "Start of the constant acceleration branch, for ground type custom.", "T_B"),
    _corner("period_tc", "End of the constant acceleration branch, for ground type custom.", "T_C"),
    _corner("period_td", "Start of the constant displacement branch, for ground type custom.", "T_D"),
)
