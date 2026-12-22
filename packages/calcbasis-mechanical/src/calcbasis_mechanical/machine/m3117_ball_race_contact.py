"""mechanical/M-3117 — contact stress and deflection between ball and raceways."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._contact import ALLOWABLE_PRESSURE, HERTZ, MATERIAL, effective_modulus, hertz_ellipse
from ._drive import positive

CALC_ID = "mechanical/M-3117"


def _formula(v, ctx):
    ball, pitch, load = v["ball_diameter"], v["pitch_diameter"], v["ball_load"]
    gamma = ball * math.cos(math.radians(v["contact_angle"])) / pitch
    if gamma >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the balls do not fit on a pitch diameter of {pitch:g} mm.",
            hint="pitch_diameter is the diameter of the circle of ball centres, larger than the ball diameter.",
        )
    modulus = effective_modulus(v)
    out, approach, worst = {}, 0.0, 0.0
    for side, race in (("inner", 1.0 / (1.0 - gamma)), ("outer", -1.0 / (1.0 + gamma))):
        groove = v[f"{side}_groove_radius"]
        if groove <= ball / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {side}_groove_radius is {groove:g} mm, not larger than the ball radius.",
                hint=f"The groove has to be wider than the ball: more than {ball / 2.0:g} mm.",
            )
        along = 2.0 / ball * (1.0 + gamma * race)
        across = 2.0 / ball - 1.0 / groove
        if across > along:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the {side} ring curves less across than along the running direction.",
                hint="This calculation is for grooved rings. Use mechanical/M-1403 for other shapes.",
            )
        a, b, pressure, near = hertz_ellipse(load, modulus, across, along)
        out[f"{side}_pressure"] = pressure
        out[f"{side}_half_length"] = a
        out[f"{side}_half_width"] = b
        out[f"{side}_approach"] = near * 1e3
        approach += near
        worst = max(worst, pressure)
    out["total_approach"] = approach * 1e3
    out["load_deflection_constant"] = load / approach**1.5
    out["contact_stiffness"] = 1.5 * load / approach / 1e3
    limit = v["allowable_pressure"]
    if limit is not None:
        out["utilization"] = worst / limit
        out["allowable_ball_load"] = load * (limit / worst) ** 3
        if worst > limit * (1.0 + 1e-9):
            ctx.warn("overloaded", "The largest contact pressure is above the allowable pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ball bearing contact stress and deflection",
        version="1.0.0",
        summary="Hertz pressure, contact ellipse and approach of the most loaded ball at the inner and the outer ring, with the "
        "load-deflection constant for the stiffness of the bearing.",
        keywords=(
            "ball bearing contact stress",
            "ball raceway Hertz pressure",
            "bearing contact ellipse",
            "ball race deflection",
            "bearing stiffness constant",
            "滚动体接触应力",
            "钢球与沟道接触",
            "轴承接触椭圆",
            "轴承接触变形",
            "轴承刚度系数",
        ),
        inputs=(
            positive(
                "ball_load",
                "Load on the most loaded ball, normal to the contact, for example from mechanical/M-3113.",
                "N",
                "Q",
            ),
            positive("ball_diameter", "Diameter of the balls.", "mm", "D_w"),
            positive("pitch_diameter", "Diameter of the circle of ball centres.", "mm", "D_pw"),
            positive(
                "inner_groove_radius",
                "Radius of the groove of the inner ring, across the running direction.",
                "mm",
                "r_i",
            ),
            positive(
                "outer_groove_radius",
                "Radius of the groove of the outer ring, across the running direction.",
                "mm",
                "r_e",
            ),
            Param(
                "contact_angle",
                "Contact angle under load.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="radial load on a deep groove ball bearing",
                hard_min=0.0,
                hard_max=90.0,
            ),
            *MATERIAL,
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("inner_pressure", "Largest pressure at the inner ring.", "MPa", "p_i"),
            Output("outer_pressure", "Largest pressure at the outer ring.", "MPa", "p_e"),
            Output("utilization", "Larger of the two pressures over allowable pressure.", "1", "u"),
            Output("allowable_ball_load", "Ball load at the allowable pressure.", "N", "Q_zul"),
            Output("total_approach", "Approach of the two rings at this ball.", "um", "δ"),
            Output("load_deflection_constant", "Constant K_n of Q = K_n·δ^1.5, in N/mm^1.5.", "1", "K_n"),
            Output("contact_stiffness", "Stiffness of ball and both contacts at this load.", "kN/mm", "c_n"),
            Output("inner_half_length", "Half axis of the ellipse across the groove, inner ring.", "mm", "a_i"),
            Output("inner_half_width", "Half axis in the running direction, inner ring.", "mm", "b_i"),
            Output("inner_approach", "Approach of ball and inner ring.", "um", "δ_i"),
            Output("outer_half_length", "Half axis of the ellipse across the groove, outer ring.", "mm", "a_e"),
            Output("outer_half_width", "Half axis in the running direction, outer ring.", "mm", "b_e"),
            Output("outer_approach", "Approach of ball and outer ring.", "um", "δ_e"),
        ),
        formulas=(
            "γ = D_w·cos α/D_pw",
            "inner ring: 1/R_x = 2/D_w·(1 + γ/(1 − γ)), 1/R_y = 2/D_w − 1/r_i",
            "outer ring: 1/R_x = 2/D_w·(1 − γ/(1 + γ)), 1/R_y = 2/D_w − 1/r_e",
            "a, b, δ_i and δ_e from the Hertz theory with the complete elliptic integrals",
            "p = 3·Q/(2·π·a·b), Q_zul = Q·(p_lim/p_max)³",
            "δ = δ_i + δ_e, K_n = Q/δ^1.5, c_n = 1.5·Q/δ",
        ),
        assumptions=(
            "Body 1 is the ball and body 2 stands for both rings.",
            "The surfaces are smooth, dry and elastic; the rings do not bend.",
            "The centrifugal force of the ball is small against the load.",
        ),
        limitations=(
            "The ellipse must not reach the edge of the groove; compare its length with the groove width.",
            "At high speed the ball presses harder on the outer ring than on the inner one.",
            "Life follows from the load rating, not from the pressure; see mechanical/M-3101.",
        ),
        sources=(HERTZ,),
        related=("mechanical/M-1403", "mechanical/M-3113", "mechanical/M-3214", "mechanical/M-3011"),
        formula=_formula,
    )
)
