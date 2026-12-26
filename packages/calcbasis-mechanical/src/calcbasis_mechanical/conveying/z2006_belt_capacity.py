"""mechanical/Z-2006 — capacity of a belt conveyor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    BELT_WIDTH,
    CENTRE_ROLL,
    IDLER_LENGTHS,
    IDLER_SET,
    SECTION,
    SLOPE,
    SURCHARGE,
    TROUGH,
    belt_code,
    density,
    scope_error,
    section_of,
    slope_factor,
)

CALC_ID = "mechanical/Z-2006"


def _formula(v, ctx):
    _, (lower, upper, _, _) = section_of(CALC_ID, v, ctx)
    area, reduction = lower + upper, slope_factor(v["slope"])
    load = v["bulk_density"] * area * reduction
    capacity = 3.6 * load * v["speed"]
    practical = capacity * (0.75 if v["belt_width"] <= 600.0 else 0.9)
    out = {
        "capacity": capacity,
        "volume_capacity": 1000.0 * capacity / v["bulk_density"],
        "practical_capacity": practical,
        "line_load": load,
        "area": area,
        "slope_reduction": reduction,
    }
    if v["slope"] < -12.0:
        ctx.warn("steep_downhill", "The code allows no more than 12 deg downhill.")
    if v["flow"] is not None:
        if capacity <= 0.0:
            raise scope_error(CALC_ID, "the belt holds no material.", "Give a surcharge angle or a trough angle.")
        out["filling"] = v["flow"] / capacity
        out["lowest_speed"] = v["speed"] * v["flow"] / practical
        if v["flow"] > capacity:
            ctx.warn("overloaded", "The flow is more than the full section carries: material falls off the belt.")
        elif v["flow"] > practical:
            ctx.warn("little_reserve", "The flow leaves less reserve for surges than the code advises.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a belt conveyor",
        version="1.0.0",
        summary="Tonnes per hour that a flat or troughed belt carries at a speed and slope, the reduced flow for uneven loading, and how full the belt is with a given flow.",
        keywords=(
            "belt conveyor capacity",
            "tonnes per hour belt",
            "belt width and speed",
            "slope factor",
            "degree of filling",
            "troughed belt",
            "带式输送机输送量",
            "皮带机运量",
            "带宽带速",
            "倾角系数",
            "充满率",
        ),
        inputs=(
            BELT_WIDTH,
            IDLER_SET,
            TROUGH,
            SURCHARGE,
            CENTRE_ROLL,
            density(),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            SLOPE,
            Param(
                "flow",
                "Flow to be carried, for the filling and the lowest speed.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Flow with a full section.", "t/h", "C"),
            Output("volume_capacity", "The same as volume.", "m**3/h", "C_v"),
            Output("practical_capacity", "Flow to plan with, for surges and uneven loading.", "t/h", "C_p"),
            Output("line_load", "Material per metre with a full section.", "kg/m", "m_G"),
            Output("area", "Cross section on the level.", "m**2", "A"),
            Output("slope_reduction", "Slope factor.", "1", "K"),
            Output("filling", "Flow over the full capacity.", "1", "φ"),
            Output("lowest_speed", "Speed at which the flow just meets the practical capacity.", "m/s", "V_min"),
        ),
        formulas=(
            "C = 3.6·ρ·A·V·K",
            "C_p = 0.9·C, or 0.75·C for B ≤ 600 mm",
            "m_G = ρ·A·K, φ = Q/C, V_min = V·Q/C_p",
        ),
        assumptions=(
            "The material moves with the belt and fills the whole section allowed by the edge margin.",
            "The slope factor of the code is read along straight lines between its values.",
        ),
        limitations=(
            "The slope factor was given for belts that go up; it is used here for the same slope down as well.",
            "The steepest slope depends on the material; at high slopes it slides back whatever the capacity.",
        ),
        sources=(
            belt_code(
                "Clauses 8.1.2 and 8.4, equation 1, tables 7 to 11",
                "Read for the capacity, the slope factor and the reserve of 10 and 25 %. The capacities of its tables serve as verification cases.",
            ),
            SECTION,
            IDLER_LENGTHS,
        ),
        related=(
            "mechanical/Z-2001",
            "mechanical/Z-2007",
            "mechanical/Z-2008",
            "mechanical/Z-2101",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
