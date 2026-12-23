"""mechanical/C-4109 — Top bars of a footing in uplift (GB 50135)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, YIELD, gb50007, gb50135, positive

CALC_ID = "mechanical/C-4109"


def _formula(v, ctx):
    b, length, bt, at = v["width"], v["length"], v["column_width"], v["column_length"]
    h, h0 = v["height"], v["effective_depth"]
    if bt >= b or at >= length or h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the base, and effective_depth smaller than height.",
            hint="column_width goes with width, column_length with length.",
        )
    p = 1.35 * v["holding_weight"] / (b * length)
    a1 = (b - bt) / 2.0
    m1 = a1**2 / 6.0 * (2.0 * length + at) * p
    m2 = (length - at) ** 2 * (2.0 * b + bt) * p / 24.0
    least = v["minimum_ratio"] / 100.0 * h * 1000.0
    s1 = m1 / length * 1e6 / (0.9 * v["steel_strength"] * h0)
    s2 = m2 / b * 1e6 / (0.9 * v["steel_strength"] * h0)
    if max(s1, s2) < least:
        ctx.warn("minimum_steel", "The smallest steel decides in both directions.")
    return {
        "steel_1": max(s1, least),
        "steel_2": max(s2, least),
        "top_pressure": p,
        "moment_1": m1,
        "moment_2": m2,
        "moment_steel_1": s1,
        "moment_steel_2": s2,
        "minimum_steel": least,
        "overhang": a1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Top bars of a footing in uplift (GB 50135)",
        version="1.0.0",
        summary="Bars at the top of a rectangular footing slab that is pulled upwards, from the weight of the footing and of the soil body on it, to GB 50135-2019, 7.3.6.",
        keywords=(
            "top reinforcement",
            "footing in tension",
            "uplift footing bars",
            "tower foundation",
            "上部配筋",
            "负弯矩钢筋",
            "抗拔基础",
            "顶面配筋",
            "GB 50135",
        ),
        inputs=(
            positive(
                "holding_weight",
                "Weight of the footing and of the soil body within the uplift angle, without partial factors.",
                "kN",
                "G",
            ),
            positive("width", "Side of the base.", "m", "b"),
            positive("length", "Other side of the base.", "m", "l"),
            positive("column_width", "Side of the pedestal along width.", "m", "b_t"),
            positive("column_length", "Side of the pedestal along length.", "m", "a_t"),
            positive("height", "Height of the slab at the pedestal.", "mm", "h"),
            positive("effective_depth", "Depth from the underside of the slab to the top bars.", "mm", "h_0"),
            YIELD,
            positive(
                "minimum_ratio",
                "Smallest steel ratio, on the full height.",
                "percent",
                "ρ_min",
                False,
                default=0.15,
                default_reason="GB 50007-2011, 8.2.1, for spread footings",
            ),
        ),
        outputs=(
            Output("steel_1", "Top bars along width, per metre of length.", "mm**2/m", "a_s1"),
            Output("steel_2", "Top bars along length, per metre of width.", "mm**2/m", "a_s2"),
            Output("top_pressure", "Even load on the top of the slab, design value.", "kPa", "p"),
            Output("moment_1", "Moment at the pedestal along width.", "kN*m", "M_1"),
            Output("moment_2", "Moment at the pedestal along length.", "kN*m", "M_2"),
            Output("moment_steel_1", "Steel for M_1 alone.", "mm**2/m", "a_m1"),
            Output("moment_steel_2", "Steel for M_2 alone.", "mm**2/m", "a_m2"),
            Output("minimum_steel", "Smallest steel.", "mm**2/m", "a_min"),
            Output("overhang", "Overhang of the slab along width.", "m", "a_1"),
        ),
        formulas=(
            "p = 1.35·G/(b·l)",
            "M_1 = a_1²·(2·l + a_t)·p/6, a_1 = (b − b_t)/2",
            "M_2 = (l − a_t)²·(2·b + b_t)·p/24",
            "a_m1 = M_1/(0.9·f_y·h_0·l), a_m2 = M_2/(0.9·f_y·h_0·b), a_min = ρ_min·h",
            "a_s1 = max(a_m1, a_min), a_s2 = max(a_m2, a_min)",
        ),
        assumptions=(
            "The weight is spread evenly over the slab and bends its overhangs downwards.",
            "The moments follow from the trapezoids of GB 50007, 8.2.11, with an even load.",
        ),
        limitations=(
            SCOPE,
            "The bars of the pedestal that carry the uplift down into the slab are not part of this.",
            "The code writes that G already contains the partial factors and explains that 1.35 is the partial factor of the weight. The factor is applied once here.",
        ),
        sources=(
            gb50135("7.3.6", "Load on the top of the slab, 1.35·G/A."),
            gb50007("8.2.11 and 8.2.12", "Moments of the trapezoids, and steel from the moment."),
        ),
        related=(
            "mechanical/C-2407",
            "mechanical/C-2408",
            "mechanical/C-4103",
            "mechanical/C-4104",
        ),
        formula=_formula,
    )
)
