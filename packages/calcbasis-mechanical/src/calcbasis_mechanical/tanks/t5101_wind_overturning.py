"""mechanical/T-5101 — wind overturning of a tank without anchors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, WIND_SPEED, api650, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-5101"


def _formula(v, ctx):
    d, h, arm = v["diameter"], v["shell_height"], v["diameter"] / 2.0
    level = v["liquid_level"]
    if level > h * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid level is above the shell.",
            hint="liquid_level has to be at most shell_height.",
        )
    wind = (v["wind_speed"] / 190.0) ** 2
    side = 0.86 * wind * d * h
    lift = 1.44 * wind * plan_area(d) if v["roof"] == "fixed" else 0.0
    overturning = side * h / 2.0 + lift * arm
    inside = v["internal_pressure"] * plan_area(d) * arm
    dead = v["shell_weight"] * arm
    roof = v["roof_weight"] * arm
    by_plate = 59.0 * v["bottom_thickness"] * math.sqrt(v["bottom_yield"] * level)
    by_level = 140.8 * level * d
    band = min(by_plate, by_level)
    liquid = band / 1000.0 * math.pi * d * arm
    first = (0.6 * overturning + inside) / (dead / 1.5 + roof)
    second = (overturning + v["pressure_factor"] * inside) / ((dead + liquid) / 2.0 + roof)
    projection = 0.0291 * v["bottom_thickness"] * math.sqrt(v["bottom_yield"] / level)
    if max(first, second) >= 1.0:
        ctx.warn(
            "anchors_needed",
            "The tank does not meet both criteria. Anchor it, or add weight or a thicker plate under the shell.",
        )
    if v["shell_thickness"] is not None and v["bottom_thickness"] > v["shell_thickness"]:
        ctx.warn(
            "plate_above_shell",
            "The thickness of the plate under the shell may not count for more than the corroded bottom shell course.",
        )
    return {
        "utilization": 100.0 * max(first, second),
        "first_ratio": 100.0 * first,
        "second_ratio": 100.0 * second,
        "wind_moment": overturning,
        "side_force": side,
        "roof_uplift": lift,
        "pressure_moment": inside,
        "shell_moment": dead,
        "roof_moment": roof,
        "liquid_moment": liquid,
        "liquid_weight": band / 1000.0,
        "ring_width": min(max(0.45, projection), 0.035 * d),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 wind overturning of an unanchored tank",
        version="1.0.0",
        summary=(
            "Whether a storage tank stands in the wind without anchors: overturning moment of wind and internal pressure against "
            "the weight of shell, roof and a band of liquid, by the two criteria of API 650."
        ),
        keywords=(
            "tank overturning",
            "unanchored tank wind",
            "tank anchorage needed",
            "wind uplift tank",
            "self-anchored tank",
            "储罐抗风倾覆",
            "非锚固储罐",
            "是否需要锚栓",
            "风倾覆",
            "罐体被风吹倒",
        ),
        inputs=(
            DIAMETER,
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            positive("liquid_level", "Design liquid level.", "m", "H"),
            positive("shell_weight", "Weight of the shell and of roof parts that the shell carries.", "kN", "W_s"),
            optional_zero(
                "roof_weight",
                "Weight of the roof plates and parts fixed to them.",
                "kN",
                "W_r",
                "not counted, on the safe side",
            ),
            positive("bottom_thickness", "Corroded thickness of the bottom plate under the shell.", "mm", "t_b"),
            positive("bottom_yield", "Specified minimum yield strength of this plate.", "MPa", "F_by"),
            positive(
                "shell_thickness",
                "Corroded thickness of the bottom shell course, for a check.",
                "mm",
                "t_s",
                required=False,
            ),
            WIND_SPEED,
            Param(
                "roof",
                "fixed for a tank with a roof, open for an open-top tank without uplift.",
                kind="choice",
                choices=("fixed", "open"),
                default="fixed",
                default_reason="wind lifts the roof, on the safe side",
            ),
            optional_zero(
                "internal_pressure",
                "Design internal pressure.",
                "kPa",
                "P_i",
                "tank without internal pressure",
                hard_max=18.0,
            ),
            Param(
                "pressure_factor",
                "Operating over design pressure, at least 0.4.",
                symbol="F_p",
                default=1.0,
                default_reason="the design pressure acts together with the wind, on the safe side",
                hard_min=0.4,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "utilization", "Larger of the two ratios; below 100 % the tank stands without anchors.", "percent", "η"
            ),
            Output(
                "first_ratio",
                "Criterion 1, reduced wind with full internal pressure, liquid not counted.",
                "percent",
                "η_1",
            ),
            Output("second_ratio", "Criterion 2, full wind with the weight of the liquid band.", "percent", "η_2"),
            Output("wind_moment", "Moment of the wind about the edge of the bottom.", "kN*m", "M_w"),
            Output("side_force", "Wind force on the shell.", "kN", "F_s"),
            Output("roof_uplift", "Wind uplift on the roof.", "kN", "F_u"),
            Output("pressure_moment", "Moment of the internal pressure.", "kN*m", "M_Pi"),
            Output("shell_moment", "Moment of the weight of the shell.", "kN*m", "M_DL"),
            Output("roof_moment", "Moment of the weight of the roof.", "kN*m", "M_DLR"),
            Output("liquid_moment", "Moment of the weight of the liquid band.", "kN*m", "M_F"),
            Output("liquid_weight", "Weight of the liquid that holds the shell down.", "kN/m", "w_L"),
            Output(
                "ring_width", "Width inside the shell of a plate that is thicker than the rest of the bottom.", "m", "L"
            ),
        ),
        formulas=(
            "F_s = 0.86·(V/190)²·D·H_s, F_u = 1.44·(V/190)²·π·D²/4, lengths in m, V in km/h, forces in kN",
            "M_w = F_s·H_s/2 + F_u·D/2, M_Pi = P_i·π·D³/8",
            "M_DL = W_s·D/2, M_DLR = W_r·D/2, M_F = w_L·π·D²/2",
            "w_L = min(59·t_b·√(F_by·H), 140.8·H·D) in N/m, t_b in mm, F_by in MPa",
            "η_1 = (0.6·M_w + M_Pi)/(M_DL/1.5 + M_DLR)",
            "η_2 = (M_w + F_p·M_Pi)/((M_DL + M_F)/2 + M_DLR)",
            "L = max(0.45, 0.0291·t_b·√(F_by/H)), but not more than 0.035·D, in m",
        ),
        assumptions=(
            "The tank tips as a rigid body about the edge of the shell on firm ground.",
            "V is a 3-second gust. The pressures are those of API 650 for open terrain.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 lets the uplift on the roof end at 1.6 times the design pressure of its Appendix F; this is not used here.",
            "Sliding, earthquake and the strength of anchors are separate checks.",
            "Insulation makes the area for the wind larger. Give corroded weights where the corroded tank is to be checked.",
        ),
        sources=(
            api650(
                "5.2.1 k, 5.11 and Appendix R, R.2",
                "Wind pressures, both uplift criteria, the liquid band and the width of a thicker ring in SI units.",
            ),
        ),
        related=("mechanical/T-1006", "mechanical/T-5002", "mechanical/T-3001"),
        formula=_formula,
    )
)
