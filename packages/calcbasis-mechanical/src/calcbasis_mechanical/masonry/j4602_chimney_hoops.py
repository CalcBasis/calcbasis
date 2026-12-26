"""mechanical/J-4602 — brick chimney: steel hoops or ring bars for the heat in the wall (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CHIMNEY_SCOPE, gb50051, missing, on_line, wrong

CALC_ID = "mechanical/J-4602"


_ALPHA = 5.0e-6  # length change of brickwork for each degree
_HOOP_STRENGTH = 145.0  # MPa
_CREEP = ((200.0, 1.0 / 3.0), (350.0, 1.0 / 5.0))  # share of the modulus
_BETWEEN_CRACKS = ((200.0, 0.6), (350.0, 1.0))  # ψ_st
_ROWS = {"one": (30.0, 1.0), "two": (45.0, 1.05)}  # distance from the outer face in mm, η


def _formula(v, ctx):
    inner, hot = v["inner_radius"], v["inner_temperature"]
    out = {"hot_modulus": v["brick_modulus"] * on_line(_CREEP, hot)}
    if v["ties"] == "hoops":
        if v["joints"] is None:
            raise missing(CALC_ID, "hoops need the number of their joints.", "Give joints.")
        deep, share, partial, strength = v["wall"], 1.0, 1.6, _HOOP_STRENGTH
        radius = inner + deep
        out["hoop_modulus"] = v["steel_modulus"] / (1.0 + v["joints"] / (6.0 * radius / 1000.0))
        stretch = strength / out["hoop_modulus"]
    else:
        if v["bar_strength"] is None:
            raise missing(CALC_ID, "ring bars need their strength.", "Give bar_strength.")
        cover, share = _ROWS[v["bar_rows"]]
        deep, partial, strength = v["wall"] - cover, 1.4, v["bar_strength"]
        if deep <= 0.0:
            raise wrong(CALC_ID, "the wall is thinner than the distance of the bars.", "Check wall.")
        radius = inner + deep
        stretch = on_line(_BETWEEN_CRACKS, hot) * strength / v["steel_modulus"]
    free = partial * deep * _ALPHA * v["temperature_drop"] / (radius * math.log(radius / inner))
    short = free - stretch
    out |= {"outer_strain": free, "inner_strain": short, "steel_area": 0.0}
    if short <= 0.0:
        ctx.warn("least_steel", "The heat does not ask for steel. Use the least amount of the rules of the standard.")
        return out
    out["steel_area"] = (
        500.0 * radius * share / strength * short * out["hot_modulus"] * math.log(1.0 + deep * short / (inner * free))
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brick chimney: steel hoops or ring bars for the heat in the wall (GB 50051)",
        version="1.0.0",
        summary="Steel hoops around a round brick chimney, or ring bars in its joints, for each metre of height, so that the hot inner face does not burst the wall open.",
        keywords=(
            "brick chimney",
            "chimney",
            "砖烟囱",
            "烟囱筒壁",
            "GB 50051",
            "steel hoop",
            "ring reinforcement",
            "temperature difference",
            "thermal stress in wall",
            "环向钢箍",
            "环向钢筋",
            "温度差",
            "筒壁温度应力",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "ties",
                "hoops: steel hoops outside. bars: ring bars in the joints near the outer face.",
                kind="choice",
                choices=("hoops", "bars"),
            ),
            Param(
                "inner_radius",
                "Inner radius of the brick wall.",
                unit="mm",
                symbol="r_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Thickness of the brick wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "temperature_drop",
                "Temperature difference: from the inner to the outer face of the brick wall for hoops, from the inner face to the bars for bars.",
                unit="delta_degC",
                symbol="T_d",
            ),
            Param(
                "inner_temperature",
                "Temperature of the inner face of the brick wall.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "brick_modulus",
                "Modulus of elasticity of the brickwork, 1600·f for fired bricks and M5 or more.",
                unit="MPa",
                symbol="E_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity of the steel at its temperature.",
                unit="MPa",
                symbol="E",
                required=False,
                default=210000.0,
                default_reason="steel hoops below 100 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joints",
                "Number of joints in one hoop, for hoops.",
                symbol="n",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars at their temperature, for bars.",
                unit="MPa",
                symbol="f_yt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_rows",
                "Ring bars in one joint, for bars.",
                kind="choice",
                choices=("one", "two"),
                required=False,
                default="one",
                default_reason="common layout",
            ),
        ),
        outputs=(
            Output(
                "steel_area",
                "Steel for each metre of height, cut through one side of the wall. 0: the least amount of the rules is enough.",
                "mm**2",
                "A_h",
            ),
            Output("inner_strain", "Shortening of the inner face.", "1", "ε_m"),
            Output("outer_strain", "Free lengthening at the steel from the heat.", "1", "ε_t"),
            Output("hot_modulus", "Modulus of the brickwork in the heat, with creep.", "MPa", "E_mt"),
            Output("hoop_modulus", "Modulus of a hoop with the slip of its joints.", "MPa", "E_sh"),
        ),
        formulas=(
            "hoops: A_h = 500·r_2/f_at·ε_m·E_mt·ln(1 + t·ε_m/(r_1·ε_t))",
            "ε_t = γ_t·t·α_m·T_d/(r_2·ln(r_2/r_1)), ε_m = ε_t - f_at/E_sh, E_sh = E/(1 + n/(6·r_2))",
            "bars: t_0 = t - a and r_s = r_1 + t_0 for t and r_2, η and f_yt, ε_m = ε_t - ψ_st·f_yt/E",
        ),
        assumptions=(
            "Strength of a steel hoop 145 MPa, length change of brickwork 5·10⁻⁶ for each degree (6.3.1).",
            "Factor for the heat 1.6 for hoops and 1.4 for bars, as the standard gives them.",
            "Bars lie 30 mm from the outer face, or 45 mm for two bars in a joint.",
        ),
        limitations=(
            CHIMNEY_SCOPE,
            "The least steel of the rules of the standard still applies. Compare the result with it.",
            "The temperatures come from a heat flow calculation through lining, insulation and wall.",
        ),
        sources=(
            gb50051("6.3.1, 6.3.2", "Equations 6.3.1-1 to 6.3.1-4 for hoops."),
            gb50051("6.4.1, 6.4.2", "Equations 6.4.1-1 to 6.4.1-4 for ring bars."),
        ),
        related=(
            "mechanical/J-4601",
            "mechanical/J-4603",
        ),
        formula=_formula,
    )
)
