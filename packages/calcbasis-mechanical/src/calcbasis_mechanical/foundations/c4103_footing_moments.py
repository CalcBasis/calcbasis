"""mechanical/C-4103 — bending moments of a footing at the column face or a step (GB 50007, 8.2.11)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import NET, SCOPE, gb50007, not_negative, positive, zero

CALC_ID = "mechanical/C-4103"


def _formula(v, ctx):
    b, length, bt, at = v["width"], v["length"], v["column_width"], v["column_length"]
    top = v["maximum_pressure"]
    low = top if v["minimum_pressure"] is None else v["minimum_pressure"]
    if bt >= b or at >= length or low > top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the base and minimum_pressure not above maximum_pressure.",
            hint="column_width goes with width, column_length with length.",
        )
    a1, a2 = (b - bt) / 2.0, (length - at) / 2.0
    ratio = max(a1, a2) / (v["height"] / 1000.0)
    if ratio > 2.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the overhang is {ratio:.3g} times the height; the formulas hold up to 2.5.",
            hint="Make the footing higher, or calculate it as a plate on elastic soil.",
        )
    g = v["footing_weight"] / (b * length)
    p = top - (top - low) * a1 / b
    m1 = a1**2 / 12.0 * ((2.0 * length + at) * (top + p - 2.0 * g) + (top - p) * length)
    m2 = (length - at) ** 2 * (2.0 * b + bt) * (top + low - 2.0 * g) / 48.0
    if m1 <= 0.0 or m2 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pressure is not larger than the weight of the footing and the soil.",
            hint="Give the pressures with the weight, or leave out footing_weight for net pressures.",
        )
    return {
        "moment_1": m1,
        "moment_2": m2,
        "moment_1_per_metre": m1 / length,
        "moment_2_per_metre": m2 / b,
        "section_pressure": p,
        "overhang": a1,
        "weight_pressure": g,
        "overhang_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending moments of a footing at the column face or a step (GB 50007)",
        version="1.0.0",
        summary=(
            "Design moments in both directions of a rectangular footing below a column, from the soil pressure on the "
            "trapezoid beside each section, for a centred load or a moment about one axis, to GB 50007-2011, 8.2.11."
        ),
        keywords=(
            "footing bending moment",
            "isolated footing moment",
            "moment at column face",
            "独立基础弯矩",
            "底板弯矩",
            "柱边弯矩",
            "变阶处弯矩",
            "GB 50007",
        ),
        inputs=(
            positive("width", "Side of the base in the direction in which the moment acts.", "m", "b"),
            positive("length", "Side of the base at right angles to it.", "m", "l"),
            positive("column_width", "Side of the column, or of the upper step, along width.", "m", "b_t"),
            positive("column_length", "Side of the column, or of the upper step, along length.", "m", "a_t"),
            positive("height", "Height of the footing at this section.", "mm", "h"),
            positive("maximum_pressure", "Largest soil pressure at the edge, design value.", "kPa", "p_max"),
            not_negative(
                "minimum_pressure",
                "Smallest soil pressure at the edge, design value. Without it the load is centred.",
                "kPa",
                "p_min",
                False,
            ),
            zero(
                "footing_weight",
                "Design weight of the footing and of the soil on it.",
                "kN",
                "G",
                "the pressures are taken as net pressures",
            ),
        ),
        outputs=(
            Output("moment_1", "Moment for the bars along width.", "kN*m", "M_1"),
            Output("moment_2", "Moment for the bars along length.", "kN*m", "M_2"),
            Output("moment_1_per_metre", "The first moment for each metre of length.", "kN*m/m", "m_1"),
            Output("moment_2_per_metre", "The second moment for each metre of width.", "kN*m/m", "m_2"),
            Output("section_pressure", "Soil pressure at the first section.", "kPa", "p"),
            Output(
                "overhang",
                "Overhang from the column to the edge with the largest pressure.",
                "m",
                "a_1",
            ),
            Output("weight_pressure", "Weight of footing and soil per area.", "kPa", "g"),
            Output("overhang_ratio", "Larger overhang over height, up to 2.5.", "1", "r", intermediate=True),
        ),
        formulas=(
            "M_1 = a_1²/12·[(2·l + a_t)·(p_max + p − 2·g) + (p_max − p)·l]",
            "M_2 = (l − a_t)²·(2·b + b_t)·(p_max + p_min − 2·g)/48",
            "a_1 = (b − b_t)/2, p = p_max − (p_max − p_min)·a_1/b, g = G/(b·l)",
            "m_1 = M_1/l, m_2 = M_2/b, r = max(a_1, (l − a_t)/2)/h ≤ 2.5",
        ),
        assumptions=(
            "The column stands in the middle and the whole base is in contact with the soil (e ≤ b/6).",
            NET,
        ),
        limitations=(
            SCOPE,
            "Not for footings on rock, nor for overhangs above 2.5 times the height.",
            "For a stepped footing, check the column face and every step, each with its own height.",
        ),
        sources=(
            gb50007(
                "8.2.11, expressions (8.2.11-1) and (8.2.11-2) with commentary",
                "Moments and the limits of the simplified method.",
            ),
        ),
        related=("mechanical/C-4104", "mechanical/C-4101", "mechanical/C-2001"),
        formula=_formula,
    )
)
