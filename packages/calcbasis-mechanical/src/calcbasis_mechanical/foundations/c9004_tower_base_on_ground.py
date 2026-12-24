"""mechanical/C-9004 — Telecom tower on a precast base without embedment (GB 50135)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import base_pressure, gb50135, not_negative, positive, statics

CALC_ID = "mechanical/C-9004"
SCOPE = "Follows GB 50135-2019, 7.3.23 and 7.4.6. The loads come from the analysis of the tower."


def _formula(v, ctx):
    push, down, own = v["horizontal_force"], v["tower_weight"], v["base_weight"]
    width, length, grip = v["base_width"], v["base_length"], v["friction_coefficient"]
    weight = down + own
    moment = v["moment"] + push * v["base_height"]
    base = base_pressure(weight, moment, width, length, CALC_ID)
    open_share = 100.0 * (1.0 - base["contact"] / width)
    slide = weight * grip / push
    need = max(1.5 * push / grip, moment / (0.25 * width)) - down
    result = {
        "sliding_safety": slide,
        "sliding_utilization": 150.0 / slide,
        "lift_off": open_share,
        "eccentricity": base["e"],
        "largest_pressure": base["max"],
        "mean_pressure": base["mean"],
        "overturning_safety": weight * width / 2.0 / moment,
        "needed_base_weight": max(need, 0.0),
    }
    if slide < 1.5 * (1.0 - 1e-9):
        ctx.warn("slides", f"The safety against sliding is {slide:.4g}, below 1.5.")
    if open_share > 25.0 * (1.0 + 1e-9):
        ctx.warn("lifts_too_much", f"{open_share:.4g} % of the base lifts off. The standard allows 25 %.")
    limit = v["bearing_capacity"]
    if limit is not None:
        use = 100.0 * max(base["mean"] / limit, base["max"] / (1.2 * limit))
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The ground is used to {use:.4g} %.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Telecom tower on a precast base without embedment (GB 50135)",
        version="1.0.0",
        summary="Sliding, lift-off, ground pressure and overturning of a precast base that stands on the ground surface below a telecom tower, to GB 50135-2019, 7.3.23 and 7.4.6.",
        keywords=(
            "放在地面上的通信塔底座",
            "通信塔底座",
            "base of a mast on the ground",
            "telecom tower",
            "precast foundation",
            "foundation without embedment",
            "ballasted base",
            "sliding",
            "lift-off",
            "mast base",
            "portable tower",
            "通信塔",
            "无埋深基础",
            "预制基础",
            "装配式基础",
            "抗滑移",
            "基底脱开",
            "配重",
            "便携塔",
            "GB 50135",
        ),
        inputs=(
            positive(
                "horizontal_force",
                "Horizontal force of the tower at the top of the base, characteristic value.",
                "kN",
                "P_h",
            ),
            not_negative("moment", "Moment of the tower at the top of the base, characteristic value.", "kN*m", "M"),
            not_negative(
                "tower_weight",
                "Vertical force of the tower, the cabin and other weights that always stand on the base.",
                "kN",
                "N",
            ),
            positive("base_weight", "Weight of the precast base.", "kN", "G"),
            positive("base_height", "Height of the base.", "m", "h"),
            positive("base_width", "Side of the base in the direction of the force.", "m", "b"),
            positive("base_length", "Side of the base at right angles to the force.", "m", "l"),
            Param(
                "friction_coefficient",
                "Friction between the base and the ground.",
                unit="1",
                symbol="μ",
                hard_min=0.05,
                hard_max=0.8,
                default=0.25,
                default_reason="value of the standard without tests",
            ),
            positive("bearing_capacity", "Characteristic bearing capacity of the ground.", "kPa", "f_a", False),
        ),
        outputs=(
            Output("sliding_safety", "Safety against sliding, 1.5 or more.", "1", "K_s"),
            Output("sliding_utilization", "1.5 over the safety.", "percent", "η_s"),
            Output("lift_off", "Share of the base that lifts off, 25 % or less.", "percent", "r_o"),
            Output("eccentricity", "Distance of the resultant from the centre.", "m", "e"),
            Output("largest_pressure", "Largest ground pressure.", "kPa", "p_max"),
            Output("mean_pressure", "Mean ground pressure.", "kPa", "p_k"),
            Output("overturning_safety", "Moment that holds over moment that tips.", "1", "K_o"),
            Output(
                "needed_base_weight",
                "Weight of the base that meets the limits for sliding and lift-off.",
                "kN",
                "G_min",
            ),
            Output("utilization", "Pressure over bearing capacity.", "percent", "η"),
        ),
        formulas=(
            "K_s = (N + G)·μ/P_h",
            "e = (M + P_h·h)/(N + G)",
            "r_o = 1 − 3·(b/2 − e)/b, 0 for e below b/6",
            "G_min = max(1.5·P_h/μ, 4·(M + P_h·h)/b) − N",
        ),
        assumptions=(
            "The force acts at right angles to one side of the base.",
            "The pressure is linear and the ground takes no tension. A quarter of the base is open when e = b/4.",
        ),
        limitations=(
            SCOPE,
            "Check the wind along the diagonal too; the edge pressure and the lift-off are then larger.",
            "The pieces of the base must be joined so that they work as one block.",
            "The ground must be a firm layer. Water that washes out the edge or frost below the base makes it tip.",
            "The strength of the base needs the design loads (7.3.23, item 2).",
        ),
        sources=(
            gb50135("7.3.23 and 7.4.6", "Lift-off and sliding of a base without embedment."),
            statics,
        ),
        related=(
            "mechanical/C-2401",
            "mechanical/C-2402",
            "mechanical/C-9002",
        ),
        formula=_formula,
    )
)
