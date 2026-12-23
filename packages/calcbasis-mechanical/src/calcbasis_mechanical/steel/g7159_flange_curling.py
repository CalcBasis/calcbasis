"""mechanical/G-7159 — curling of a wide thin flange, AISI S100-16 L3."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100

CALC_ID = "mechanical/G-7159"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, width = v["depth"], v["flange_width"]
    base = 0.061 * v["thickness"] * d * E_STEEL / v["average_stress"]
    curl = d / 100.0 * (width**2 / base) ** 2
    out = {"curling": curl, "curling_ratio": curl / d, "reference_width": sqrt(base)}
    limit = v["curling_limit"]
    if limit is not None:
        out["width_limit"] = sqrt(base) * (100.0 * limit / d) ** 0.25
        out["utilisation"] = curl / limit
        if curl > limit:
            ctx.warn("too_wide", "The flange curls more than the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flange curling of cold-formed beams with wide thin flanges (AISI S100)",
        version="1.0.0",
        summary=(
            "Movement of a wide thin flange towards the neutral axis of a bent cold-formed beam, and the greatest flange width "
            "for a chosen limit of that movement."
        ),
        keywords=(
            "flange curling cold-formed beam",
            "wide thin flange movement toward neutral axis",
            "AISI S100 L3 flange width limit",
            "deck panel flange curl deflection",
            "翼缘卷曲 冷弯型钢 宽翼缘",
            "薄壁梁 翼缘 向中和轴 变形 AISI S100",
            "压型钢板 宽翼缘 卷曲 限值",
        ),
        inputs=(
            Param(
                "flange_width",
                "Flange width beyond the web, or half the distance between the webs of a box or hat.",
                unit="mm",
                symbol="w_f",
                **_POS,
            ),
            Param("thickness", "Flange thickness.", unit="mm", symbol="t", **_POS),
            Param("depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param(
                "average_stress",
                "Average stress over the full flange: greatest stress times effective over actual width.",
                unit="MPa",
                symbol="f_av",
                **_POS,
            ),
            Param(
                "curling_limit",
                "Allowed movement, for example 5 % of the depth.",
                unit="mm",
                symbol="c_lim",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("curling", "Movement of the flange.", "mm", "c_f"),
            Output("width_limit", "Greatest flange width for the limit.", "mm", "w_f,max"),
            Output("utilisation", "Movement over limit.", "1", "η"),
            Output("curling_ratio", "Movement over depth.", "1", "c_f/d", intermediate=True),
            Output(
                "reference_width", "Width at which the movement is 1 % of the depth.", "mm", "w_0", intermediate=True
            ),
        ),
        formulas=(
            "w_0 = √(0.061·t·d·E/f_av), E = 203000 MPa",
            "c_f = (d/100)·(w_f/w_0)⁴",
            "w_f,max = w_0·(100·c_lim/d)^0.25",
            "η = c_f/c_lim",
        ),
        assumptions=(
            "The flange is of constant thickness, in tension or compression, with or without edge stiffener.",
            "The formula of the specification for the width is solved for the movement.",
        ),
        limitations=(
            "An approximate rule for appearance and use. The specification sets no limit for the movement.",
            "Intermediate stiffeners reduce the movement and are not counted.",
        ),
        sources=(s100("L3"),),
        related=("mechanical/G-7119", "mechanical/G-7158", "mechanical/G-7160"),
        formula=_formula,
    )
)
