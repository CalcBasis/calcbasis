"""mechanical/T-5102 — sliding of a tank in the wind."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, WATER, WIND_SPEED, api650, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-5102"


def _formula(v, ctx):
    d, h, level = v["diameter"], v["shell_height"], v["liquid_level"]
    if level > h * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid level is above the shell.",
            hint="liquid_level has to be at most shell_height.",
        )
    wind = (v["wind_speed"] / 190.0) ** 2
    side = 0.86 * wind * d * h
    lift = 1.44 * wind * plan_area(d) if v["roof"] == "fixed" else 0.0
    per_metre = v["specific_gravity"] * WATER * GRAVITY / 1000.0 * plan_area(d)
    normal = v["tank_weight"] + per_metre * level - lift
    needed = max((side / v["friction"] + lift - v["tank_weight"]) / per_metre, 0.0)
    result = {
        "side_force": side,
        "roof_uplift": lift,
        "normal_force": normal,
        "level_against_sliding": needed,
        "speed_at_sliding": v["wind_speed"]
        * math.sqrt((v["tank_weight"] + per_metre * level) / (side / v["friction"] + lift)),
    }
    if normal > 0.0:
        result["sliding_resistance"] = v["friction"] * normal
        result["utilization"] = 100.0 * side / result["sliding_resistance"]
    if normal <= 0.0:
        ctx.warn("lifted", "The wind lifts more than the tank weighs. The tank needs anchors or a liquid level.")
    elif side > result["sliding_resistance"] * (1.0 + 1e-9):
        ctx.warn("sliding", "The wind can push the tank away. Fill it to level_against_sliding or hold it in place.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind sliding of a storage tank",
        version="1.0.0",
        summary=(
            "Whether the wind can push an empty or partly filled storage tank off its place, and the liquid level that holds it."
        ),
        keywords=(
            "tank sliding wind",
            "wind friction empty tank",
            "empty tank blown away",
            "储罐风载滑移",
            "空罐抗滑移",
            "风推动储罐",
        ),
        inputs=(
            DIAMETER,
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            positive("tank_weight", "Weight of the empty tank with bottom and roof, corroded.", "kN", "W"),
            optional_zero("liquid_level", "Liquid level during the storm.", "m", "H", "empty tank"),
            positive(
                "specific_gravity",
                "Specific gravity of the liquid, water = 1.",
                None,
                "G",
                required=False,
                default=1.0,
                default_reason="water",
                hard_max=3.0,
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
            positive(
                "friction",
                "Friction between tank bottom and foundation, at most 0.4.",
                None,
                "μ",
                required=False,
                default=0.4,
                default_reason="the largest value that API 650 allows",
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("utilization", "Wind force over friction.", "percent", "η"),
            Output("side_force", "Wind force on the shell.", "kN", "F_s"),
            Output("sliding_resistance", "Force that friction can hold.", "kN", "F_f"),
            Output("roof_uplift", "Wind uplift on the roof.", "kN", "F_u"),
            Output("normal_force", "Force on the foundation, less the uplift.", "kN", "N"),
            Output("level_against_sliding", "Liquid level that just holds the tank.", "m", "H_min"),
            Output("speed_at_sliding", "Wind speed at which the tank starts to slide.", "km/hour", "V_s"),
        ),
        formulas=(
            "F_s = 0.86·(V/190)²·D·H_s, F_u = 1.44·(V/190)²·π·D²/4, lengths in m, V in km/h, forces in kN",
            "N = W + γ·H − F_u, γ = G·ρ_w·g·π·D²/4, ρ_w = 1000 kg/m³, g = 9.80665 m/s²",
            "F_f = μ·N, η = F_s/F_f",
            "H_min = (F_s/μ + F_u − W)/γ, not below 0",
            "V_s = V·√((W + γ·H)/(F_s/μ + F_u))",
        ),
        assumptions=("The tank slides as a whole on a flat foundation. V is a 3-second gust.",),
        limitations=(
            OTHER_EDITIONS,
            "Pipes and stairs are not counted as a hold. Overturning is a separate check, see mechanical/T-5101.",
        ),
        sources=(api650("5.2.1 k and 5.11.4", "Wind pressures and the friction of 0.40."),),
        related=("mechanical/T-5101", "mechanical/T-6010", "mechanical/T-1006"),
        formula=_formula,
    )
)
