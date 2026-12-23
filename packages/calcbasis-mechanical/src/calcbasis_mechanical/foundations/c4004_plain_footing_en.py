"""mechanical/C-4004 — Height of a plain concrete footing (Eurocode 2)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._codes import check_range, en1992, en_mean_tension
from ._gb import positive

CALC_ID = "mechanical/C-4004"
SCOPE = "Follows EN 1992-1-1:2004 with its recommended values. The National Annex may set others."


def _formula(v, ctx):
    f, a = v["concrete_strength"], v["overhang"]
    check_range("en1992", f, None, CALC_ID)
    tension = v["tension_factor"] * 0.7 * en_mean_tension(f) / v["concrete_partial_factor"]
    ratio = math.sqrt(3.0 * v["ground_pressure"] / 1000.0 / tension) / 0.85
    result = {
        "required_height": ratio * a,
        "height_per_overhang": ratio,
        "simple_height": 2.0 * a,
        "design_tension": tension,
        "spread_angle": math.degrees(math.atan(ratio)),
    }
    h = v["height"]
    if h is not None:
        result["utilization"] = 100.0 * ratio * a / h
        result["maximum_overhang"] = h / ratio
        if ratio * a > h * (1.0 + 1e-9):
            ctx.warn("too_low", f"The footing is {h:g} mm high and needs {ratio * a:.4g} mm, or reinforcement.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Height of a plain concrete footing (Eurocode 2)",
        version="1.0.0",
        summary="Height that a strip or pad footing of plain concrete needs for its overhang and ground pressure, and the largest overhang for a given height, to EN 1992-1-1, 12.9.3.",
        keywords=(
            "plain concrete footing",
            "unreinforced footing",
            "EN 1992 12.9.3",
            "Eurocode 2",
            "strip footing",
            "pad footing",
            "素混凝土基础",
            "欧标素混凝土",
            "无筋基础",
            "基础高度",
        ),
        inputs=(
            positive("concrete_strength", "Characteristic cylinder strength of the concrete.", "MPa", "f_ck"),
            positive("ground_pressure", "Design ground pressure that bends the overhang.", "kPa", "σ_gd"),
            positive("overhang", "Overhang of the footing from the face of the wall or column.", "mm", "a"),
            positive("height", "Height of the footing, to check it.", "mm", "h_F", False),
            positive(
                "tension_factor",
                "Factor α_ct,pl for the tensile strength of plain concrete.",
                "1",
                "α_ct",
                False,
                default=0.8,
                default_reason="value that EN 1992-1-1, 12.3.1 recommends",
                hard_max=1.0,
            ),
            positive(
                "concrete_partial_factor",
                "Partial factor of the concrete.",
                "1",
                "γ_c",
                False,
                default=1.5,
                default_reason="persistent situations, EN 1992-1-1, Table 2.1N",
                soft_min=1.2,
                hard_max=2.0,
                range_reason="1.2 for accidental and 1.5 for persistent situations",
            ),
        ),
        outputs=(
            Output("required_height", "Height that is needed.", "mm", "h_req"),
            Output("height_per_overhang", "Height for each metre of overhang.", "1", "n"),
            Output("simple_height", "Height by the simple rule of twice the overhang.", "mm", "h_2"),
            Output("design_tension", "Design tensile strength of the plain concrete.", "MPa", "f_ctd"),
            Output("spread_angle", "Angle of the spread from the horizontal.", "deg", "θ"),
            Output("utilization", "Needed over given height.", "percent", "η"),
            Output("maximum_overhang", "Largest overhang that the given height allows.", "mm", "a_max"),
        ),
        formulas=(
            "n = √(3·σ_gd/f_ctd)/0.85, h_req = n·a",
            "f_ctd = α_ct·0.7·f_ctm/γ_c",
            "f_ctm = 0.30·f_ck^(2/3), above C50: 2.12·ln(1 + (f_ck + 8)/10)",
            "h_2 = 2·a, tan θ = n, η = h_req/h_F, a_max = h_F/n",
        ),
        assumptions=(
            "The load is centred, so the pressure is even.",
            "The pressure and the tensile strength are design values.",
        ),
        limitations=(
            SCOPE,
            "The simple rule h_F = 2·a may replace the formula. For high pressures it can give less height.",
            "Pads need the check in both directions, with the larger overhang deciding.",
            "The soil pressure itself is checked separately.",
        ),
        sources=(
            en1992("12.9.3, expression 12.13, 12.3.1 and Table 3.1", "Strip and pad footings of plain concrete."),
        ),
        related=(
            "mechanical/C-4001",
            "mechanical/C-4002",
            "mechanical/C-1402",
        ),
        formula=_formula,
    )
)
