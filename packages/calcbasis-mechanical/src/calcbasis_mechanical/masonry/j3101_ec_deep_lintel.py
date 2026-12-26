"""mechanical/J-3101 — composite lintel or deep masonry beam (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-3101"


def _formula(v, ctx):
    span, height = 1.15 * v["opening"], v["height"]
    if height < 0.5 * span * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            "the masonry is lower than half the effective span, so this is no deep beam.",
            "Use mechanical/J-3401 for a beam.",
        )
    arm = 1000.0 * min(0.7 * span, 0.4 * height + 0.2 * span)
    depth = 1.3 * arm
    most = (0.4 if v["unit_group"] == "group_1" else 0.3) * v["strength"] * v["width"] * depth**2 / 1e6
    resistance = min(v["bar_area"] * v["bar_strength"] * arm / 1e6, most)
    moment, shear = v["load"] * span**2 / 8.0, v["load"] * v["opening"] / 2.0
    out = {
        "utilization": moment / resistance,
        "moment_resistance": resistance,
        "moment": moment,
        "effective_span": span,
        "lever_arm": arm,
        "effective_depth": depth,
        "masonry_limit": most,
        "shear_force": shear,
        "crack_height": 0.5 * min(1000.0 * span, depth),
    }
    if v["shear_strength"] is not None:
        out["shear_resistance"] = v["shear_strength"] * v["width"] * depth / 1000.0
        out["utilization"] = max(out["utilization"], shear / out["shear_resistance"])
    if v["bearing"] is not None and v["bearing"] < 100.0 * (1.0 - 1e-9):
        ctx.warn("short_bearing", "A prefabricated lintel needs a bearing of at least 100 mm at each end.")
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The load is above what the lintel carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite lintel or deep masonry beam (Eurocode 6)",
        version="1.0.0",
        summary="Load that a reinforced or prefabricated lintel and the masonry above it carry together as a deep beam, in bending and in shear.",
        keywords=(
            "composite lintel",
            "deep beam",
            "prefabricated lintel",
            "lintel masonry above",
            "组合过梁",
            "砌体深梁",
            "预制过梁",
            "过梁承载力",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "load",
                "Design load on the lintel with its own wall.",
                unit="kN/m",
                symbol="q_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening", "Clear width of the opening.", unit="m", symbol="l_cl", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "height",
                "Height of the masonry above the opening that acts with the lintel.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Thickness of the masonry.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bar_area",
                "Area of the bars in the tension zone or in the prefabricated lintel.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars: the characteristic strength over 1.15.",
                unit="MPa",
                symbol="f_yd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "unit_group",
                "group_1: units of Group 1 that are not of lightweight aggregate. other: Groups 2 to 4 and lightweight aggregate units.",
                kind="choice",
                choices=("group_1", "other"),
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry (mechanical/J-1103 over the partial factor), for the check in shear.",
                unit="MPa",
                symbol="f_vd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing",
                "Length of the bearing at each end.",
                unit="mm",
                symbol="a_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("moment_resistance", "Moment that the lintel carries.", "kN*m", "M_Rd"),
            Output("moment", "Moment from the load.", "kN*m", "M_Ed"),
            Output("effective_span", "Effective span.", "m", "l_ef"),
            Output("lever_arm", "Lever arm.", "mm", "z"),
            Output("effective_depth", "Effective depth.", "mm", "d"),
            Output("masonry_limit", "Largest moment for the masonry in compression.", "kN*m", "M_max"),
            Output("shear_force", "Shear force at the edge of the support.", "kN", "V_Ed"),
            Output("shear_resistance", "Shear force that the masonry carries.", "kN", "V_Rd"),
            Output(
                "crack_height", "Height above the bottom up to which bed joints need bars against cracks.", "mm", "h_cr"
            ),
        ),
        formulas=(
            "l_ef = 1.15·l_cl, M_Ed = q_Ed·l_ef²/8",
            "z = min(0.7·l_ef, 0.4·h + 0.2·l_ef), d = 1.3·z",
            "M_Rd = A_s·f_yd·z ≤ M_max",
            "M_max = 0.4·f_d·b·d² for Group 1, else 0.3·f_d·b·d²",
            "V_Ed = q_Ed·l_cl/2 ≤ V_Rd = f_vd·b·d",
            "h_cr = 0.5·min(l_ef, d)",
        ),
        assumptions=(
            "The lintel rests freely at both ends and the load is spread evenly.",
            "All the load above the opening goes to the lintel.",
            "The bars run through and are anchored at the supports.",
        ),
        limitations=(
            EC_SCOPE,
            "The load on the bearings needs its own check (mechanical/J-2402).",
            "While it is being built the lintel carries wet masonry alone; prop it or check it for that.",
            "No opening or movement joint may cut the masonry above.",
        ),
        sources=(
            en1996(
                "5.5.2.3, 6.6.4, 6.6.5, 6.7.4",
                "Effective span of equation 5.12, lever arm of equations 6.29 and 6.30, limits 6.31, bearing and shear.",
            ),
        ),
        related=(
            "mechanical/J-3401",
            "mechanical/J-2402",
            "mechanical/J-3001",
            "mechanical/J-3403",
        ),
        formula=_formula,
    )
)
