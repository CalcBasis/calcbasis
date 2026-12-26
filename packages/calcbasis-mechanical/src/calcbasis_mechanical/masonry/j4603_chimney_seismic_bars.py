"""mechanical/J-4603 — brick chimney: upright bars for an earthquake (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CHIMNEY_SCOPE, gb50051, ring_section, scope_error, wrong

CALC_ID = "mechanical/J-4603"


_ALPHA = {"M5_or_more": 0.0015, "M2.5": 0.0020}


def _half_angle(ratio: float) -> float:
    """The root of θ = π - sin θ/a_c between 0 and π; there is one for a ratio below 1."""
    low, high = 0.0, math.pi * (1.0 - 1e-9)
    for _ in range(80):
        middle = 0.5 * (low + high)
        if middle - math.pi + math.sin(middle) / ratio < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    outer, wall = v["outer_diameter"], v["wall"] / 1000.0
    if 2.0 * wall >= outer:
        raise wrong(
            CALC_ID, "the wall is thicker than half the diameter.", "Give the wall in mm and the diameter in m."
        )
    area, _, _ = ring_section(outer, wall)
    radius = (outer - wall) / 2.0
    net = v["weight"] - 0.5 * v["upward_force"]
    moment = 1.3 * v["seismic_moment"] + 0.2 * 1.4 * v["wind_moment"]
    axial = 1.0 / (1.0 + _ALPHA[v["mortar"]] * (v["height_above"] / outer) ** 2)
    left = (axial * area * v["strength"] * 1000.0 - net) * radius
    ratio = moment / left if left > 0.0 else math.inf
    if ratio > 0.85 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the brickwork is too weak: a_c is above 0.85, where the chart of the standard ends.",
            "Make the wall thicker or the masonry stronger.",
        )
    angle = _half_angle(ratio)
    factor = angle / math.sin(angle)
    need = (factor * moment / radius - net) * 1000.0 / v["bar_strength"]
    if need <= 0.0:
        ctx.warn(
            "least_steel", "The weight keeps the section closed. Use the least amount of the rules of the standard."
        )
    return {
        "steel_area": max(need, 0.0),
        "moment": moment,
        "moment_factor": factor,
        "half_angle": math.degrees(angle),
        "section_ratio": ratio,
        "net_weight": net,
        "axial_factor": axial,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick chimney: upright bars for an earthquake (GB 50051)",
        version="1.0.0",
        summary="Upright bars that a level section of a round brick chimney needs in an earthquake, with a part of the wind.",
        keywords=(
            "brick chimney",
            "chimney",
            "砖烟囱",
            "烟囱筒壁",
            "GB 50051",
            "earthquake",
            "upright reinforcement",
            "ring section",
            "cracked section",
            "抗震竖向配筋",
            "竖向钢筋",
            "弯矩影响系数",
            "地震作用",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "seismic_moment",
                "Characteristic moment of the level earthquake load at the section.",
                unit="kN*m",
                symbol="M_Ek",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_moment",
                "Characteristic moment of the wind at the section.",
                unit="kN*m",
                symbol="M_Wk",
                hard_min=0.0,
            ),
            Param(
                "weight",
                "Characteristic weight above the section.",
                unit="kN",
                symbol="G_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upward_force",
                "Characteristic axial force of the upright earthquake load at the section. 0 where it need not be counted.",
                unit="kN",
                symbol="F_Evk",
                required=False,
                default=0.0,
                default_reason="upright earthquake load not counted",
                hard_min=0.0,
            ),
            Param(
                "outer_diameter",
                "Outer diameter of the brick wall at the section.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Thickness of the brick wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height_above",
                "From the section to the top of the chimney.",
                unit="m",
                symbol="h_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength",
                "Design compressive strength of the brickwork.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar.",
                kind="choice",
                choices=("M5_or_more", "M2.5"),
                required=False,
                default="M5_or_more",
                default_reason="common for chimneys",
            ),
            Param(
                "bar_strength",
                "Design strength of the bars at their temperature.",
                unit="MPa",
                symbol="f_yt",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "steel_area",
                "Area of all upright bars in the section. 0: the least amount of the rules is enough.",
                "mm**2",
                "A_s",
            ),
            Output("moment", "Design moment.", "kN*m", "M"),
            Output("moment_factor", "Factor for the moment.", "1", "β"),
            Output("half_angle", "Half angle of the part in compression.", "deg", "θ"),
            Output("section_ratio", "Ratio a_c, the moment over what the brickwork has left.", "1", "a_c"),
            Output("net_weight", "Weight less the upright earthquake load, with their factors.", "kN", "N_n"),
            Output("axial_factor", "Factor for the height with a central load.", "1", "φ_0"),
        ),
        formulas=(
            "A_s = (β·M - N_n·r_p)/(r_p·f_yt), N_n = G_k - 0.5·F_Evk",
            "M = 1.3·M_Ek + 0.2·1.4·M_Wk",
            "β = θ/sin θ, θ = π - sin θ/a_c, a_c = M/(φ_0·r_p·A·f - N_n·r_p)",
        ),
        assumptions=(
            "The bars lie on the mean radius of the wall, spread evenly.",
            "The level earthquake load leads: factors 1.3 for it and 0.5 for the upright one (Table 3.1.8-1), 1.0 for the weight and 0.2·1.4 for the wind.",
            "The factor β follows from its two equations, not from the chart; the two agree.",
        ),
        limitations=(
            CHIMNEY_SCOPE,
            "The chart of the standard ends at a_c = 0.85, and so does this calculation.",
            "Bars that go up need ring bars as well (6.5.3), see mechanical/J-4602. The least steel of the rules still applies.",
        ),
        sources=(
            gb50051("6.5.1 to 6.5.3", "Equations 6.5.1-1 to 6.5.1-5 and the chart of Figure 6.5.1."),
            gb50051("3.1.8, 6.2.1", "Partial factors for earthquake loads, and φ for a central load."),
        ),
        related=(
            "mechanical/J-4601",
            "mechanical/J-4602",
        ),
        formula=_formula,
    )
)
