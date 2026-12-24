"""mechanical/K-5011 — tower crane on a cross base with ballast."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-5011"


def _formula(v, ctx):
    side, mast = v["corner_distance"], v["mast_width"]
    if mast >= side:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mast is wider than the base.",
            hint="The corner distance is the side of the square between the supports.",
        )
    block = v["ballast_mass"] * GRAVITY
    down = v["mast_force"] + block + v["base_mass"] * GRAVITY
    moment = v["mast_moment"] + v["side_force"] * v["base_height"]
    wide = side * math.sqrt(2.0)
    safety = down * side / 2.0 / moment
    if safety <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the crane tips over, the safety is {safety:.2f}.",
            hint="Add ballast or make the base wider.",
        )
    low = down / 4.0 - moment / wide
    if low >= 0.0:
        high, middle = down / 4.0 + moment / wide, down / 4.0
    else:
        # One corner lifts. The opposite corner and the two at the sides carry all.
        high = 2.0 * moment / wide
        middle = (down - high) / 2.0
        ctx.warn(
            "corner_lifts", "With the jib over a corner, the opposite corner lifts. Three supports carry the crane."
        )
    edge = down / 4.0 + moment / (2.0 * side)
    lever = (wide - mast * math.sqrt(2.0)) / 2.0
    share = v["ballast_mass"] * GRAVITY / 4.0
    bend = high * lever - share * v["ballast_lever"]
    if safety < v["safety"]:
        ctx.warn("too_little_ballast", "The safety against tipping is below the value you asked for.")
    need = v["safety"] * moment * 2.0 / side
    result = {
        "total_force": down,
        "base_moment": moment,
        "tipping_safety": safety,
        "largest_corner": high,
        "smallest_corner": max(0.0, low),
        "side_corner": middle,
        "edge_corner": edge,
        "least_ballast": max(0.0, need - down + block) / GRAVITY,
        "beam_moment": bend,
    }
    if v["beam_modulus"] is not None:
        result["beam_stress"] = bend * 1000.0 / v["beam_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane on a cross base with ballast",
        version="1.0.0",
        summary="Loads of the four corners of a tower crane that stands on a cross base with central ballast, the safety against tipping, the ballast it needs, and the moment in the cross beams.",
        keywords=(
            "tower crane cruciform base ballast",
            "tower crane undercarriage corner load",
            "cross beam base crane stability",
            "塔机 十字底梁 压重 底架",
            "塔吊 底架 支点 反力",
            "塔机 压重 抗倾覆 十字梁",
        ),
        inputs=(
            positive("mast_force", "Vertical force of the crane above the base.", "kN", "V"),
            positive("mast_moment", "Moment at the mast foot.", "kN*m", "M"),
            Param(
                "side_force",
                "Horizontal force at the mast foot.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "base_height",
                "Height of the mast foot above the supports.",
                unit="m",
                symbol="h",
                default=0.0,
                default_reason="at the supports",
                hard_min=0.0,
            ),
            positive("ballast_mass", "Mass of the ballast on the base.", "t", "m_B"),
            Param(
                "base_mass",
                "Mass of the base.",
                unit="t",
                symbol="m_0",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            positive("corner_distance", "Distance of two neighboring supports. The base is a square.", "m", "s"),
            positive("mast_width", "Width of the mast between its leg axes.", "m", "b"),
            Param(
                "ballast_lever",
                "Distance on a cross beam from the mast leg out to the center of its share of ballast.",
                unit="m",
                symbol="e",
                default=0.0,
                default_reason="no relief of the beam",
                hard_min=0.0,
            ),
            Param(
                "safety",
                "Safety against tipping that your code asks for.",
                symbol="ν",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive("beam_modulus", "Section modulus of a cross beam.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("total_force", "Weight on all four supports.", "kN", "G"),
            Output("base_moment", "Moment at the level of the supports.", "kN*m", "M_0"),
            Output("tipping_safety", "Safety against tipping over an edge.", "1", "ν_K"),
            Output("largest_corner", "Largest corner load, jib over this corner.", "kN", "R_1"),
            Output("smallest_corner", "Load of the opposite corner then.", "kN", "R_3"),
            Output("side_corner", "Load of each of the other two corners then.", "kN", "R_2"),
            Output("edge_corner", "Load of each of two corners, jib square to an edge.", "kN", "R_e"),
            Output("least_ballast", "Least ballast for the asked safety.", "t", "m_min"),
            Output("beam_moment", "Moment in a cross beam at the mast leg.", "kN*m", "M_b"),
            Output("beam_stress", "Bending stress there.", "MPa", "σ"),
        ),
        formulas=(
            "G = V + (m_B + m_0)·g, M_0 = M + H·h, ν_K = G·s/(2·M_0)",
            "R_1 = G/4 + M_0/(√2·s), R_3 = G/4 − M_0/(√2·s), R_2 = G/4",
            "If R_3 < 0: R_1 = √2·M_0/s, R_2 = (G − R_1)/2, R_3 = 0",
            "R_e = G/4 + M_0/(2·s)",
            "m_min = (2·ν·M_0/s − V)/g − m_0",
            "M_b = R_1·(s − b)/√2 − m_B·g·e/4, σ = M_b/W",
        ),
        assumptions=(
            "The base is stiff, the supports are level, and ballast and mast stand in the middle.",
            "Each cross beam carries its corner load alone back to the mast leg, without struts.",
        ),
        limitations=(
            "Struts from the corners up to the mast make the moment in the beams much smaller.",
            "Check work, storm and erection, each with the moment from the manual of the crane.",
            "The ground or foundation below each corner needs its own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5001", "mechanical/K-7002", "mechanical/K-7013", "mechanical/K-7001"),
        formula=_formula,
    )
)
