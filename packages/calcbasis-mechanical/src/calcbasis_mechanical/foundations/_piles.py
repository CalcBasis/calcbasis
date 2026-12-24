"""Sections, soil layers and inputs shared by the pile calculations (IDs C-6xxx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._gb import not_negative, positive

SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."
TESTS = "GB 55003-2021, 5.2.5, asks for static load tests of piles. A value from soil data is for the first design and for planning the tests."
SOIL_VALUES = (
    "The resistances come from the soil report or from local experience. The tables of the code are not filled in here."
)
SAFETY = positive(
    "safety_factor",
    "Safety factor on the ultimate capacity.",
    "1",
    "K",
    default=2.0,
    default_reason="JGJ 94-2008, 5.2.2",
)


def layers(resistance: str, *more: Param, reach: str = "along the pile, from the head down") -> Param:
    """Table of the soil layers that the shaft passes."""
    return Param(
        "layers",
        f"Soil layers {reach}.",
        kind="table",
        min_rows=1,
        max_rows=40,
        fields=(
            positive("thickness", "Length of the pile in this layer.", "m", "l_i"),
            not_negative("side_resistance", resistance, "kPa", "q_si"),
            *more,
        ),
    )


def side_sum(rows: list[dict]) -> float:
    """Resistance per metre of perimeter, kN/m."""
    return sum(r["thickness"] * r["side_resistance"] for r in rows)


def solid(shape: str, size: float) -> tuple[float, float]:
    """Perimeter and area of a round or square section."""
    return (math.pi * size, math.pi * size**2 / 4.0) if shape == "round" else (4.0 * size, size**2)


def plug_factor(depth: float, bore: float) -> float:
    """Share of the tip resistance that the soil plug in an open pile gives (JGJ 94-2008, 5.3.7 and 5.3.8)."""
    return min(0.16 * depth / bore, 0.8)


def inner_diameter(outer: float, wall: float, calc_id: str) -> float:
    if 2.0 * wall >= outer:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: two walls of {wall:g} m do not fit into {outer:g} m.",
            hint="Give the wall thickness, not the inner diameter.",
        )
    return outer - 2.0 * wall


UNIT_WEIGHT = positive(
    "unit_weight", "Unit weight of the soil, the buoyant one below the water table.", "kN/m**3", "γ_i", hard_max=30.0
)
FACTOR = positive(
    "resistance_factor", "Resistance factor for LRFD. Use this or safety_factor.", "1", "φ", False, hard_max=1.0
)
FS = Param(
    "safety_factor",
    "Safety factor for allowable stress design. Use this or resistance_factor.",
    unit="1",
    symbol="F_S",
    required=False,
    hard_min=1.0,
)
LOAD = positive("load", "Load on the pile, factored for LRFD and unfactored with a safety factor.", "kN", "N", False)


def profile(*fields: Param, reach: str = "from the ground down to the tip") -> Param:
    """Table of soil layers with other fields than side_resistance."""
    return Param(
        "layers",
        f"Soil layers {reach}. Start a new layer at the water table.",
        kind="table",
        min_rows=1,
        max_rows=40,
        fields=(positive("thickness", "Thickness of the layer.", "m", "l_i"), *fields),
    )


def overburden(rows: list[dict], top: float = 0.0, critical: float = math.inf) -> tuple[list[float], float]:
    """Mean effective vertical stress of each layer and the stress at the bottom, kPa. It stops growing at the critical depth."""
    depth, stress, means = 0.0, top, []
    for r in rows:
        t = r["thickness"]
        grow = min(max(critical - depth, 0.0), t)
        end = stress + r["unit_weight"] * grow
        means.append(((stress + end) / 2.0 * grow + end * (t - grow)) / t)
        depth, stress = depth + t, end
    return means, stress


def usable(v: dict, total: float, ctx, calc_id: str) -> dict[str, float]:
    """Resistance with the resistance factor or the safety factor, and the check of the load."""
    factor, safety, load = v.get("resistance_factor"), v.get("safety_factor"), v.get("load")
    if factor is not None and safety is not None:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give resistance_factor or safety_factor, not both.",
            hint="resistance_factor belongs to factored loads, safety_factor to unfactored loads.",
        )
    if factor is None and safety is None:
        if load is not None:
            raise CalcError(
                "missing_input",
                f"{calc_id}: the check of the load needs resistance_factor or safety_factor.",
                hint="Take it from the project or from the way the piles are tested.",
            )
        return {}
    most = total * factor if factor is not None else total / safety
    result = {"usable_resistance": most}
    if load is not None:
        result["utilization"] = use = 100.0 * load / most
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance that may be used.")
    return result
