"""mechanical/R-9003 — Walls and hopper of a rectangular concrete silo (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    STEEL,
)
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9003"


def _formula(v, ctx):
    slope_a, slope_b = math.radians(v["slope_a"]), math.radians(v["slope_b"])
    top_a, top_b, low_a, low_b = v["width_a"], v["width_b"], v["section_width_a"], v["section_width_b"]
    if low_a > top_a or low_b > top_b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hopper is wider at the section than at its top.",
            hint="Give the inner widths of both plates at the section.",
        )
    if v["section_load"] > v["total_load"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: section_load is larger than total_load.",
            hint="total_load hangs at the top of the hopper, section_load below the section.",
        )
    k = math.tan(math.pi / 4.0 - math.radians(v["friction_angle"]) / 2.0) ** 2
    own = v["dead_factor"] * v["unit_weight"] * v["thickness"] / 1000.0
    stored = v["goods_factor"] * v["vertical_pressure"]

    def press(slope):
        """pressure at right angles to a plate, from the goods and from the plate itself"""
        goods = stored * (math.cos(slope) ** 2 + k * math.sin(slope) ** 2)
        return goods, goods + own * math.cos(slope)

    goods_a, press_a = press(slope_a)
    goods_b, press_b = press(slope_b)
    flat_a = press_b * low_b * math.sin(slope_a) / 2.0
    flat_b = press_a * low_a * math.sin(slope_b) / 2.0
    thick = v["thickness"] / 1000.0
    axis_a, axis_b = low_a + thick / math.sin(slope_b), low_b + thick / math.sin(slope_a)
    round_ = 2.0 * (axis_a + axis_b)
    down_a = v["section_load"] / (round_ * math.sin(slope_a))
    down_b = v["section_load"] / (round_ * math.sin(slope_b))
    wide_a, wide_b = top_a + thick, top_b + thick
    hang = v["total_load"] / (2.0 * (wide_a + wide_b))
    fy = STEEL[v["steel"]][1]
    result = {
        "plate_pull_a": flat_a,
        "plate_pull_b": flat_b,
        "slope_pull_a": down_a,
        "slope_pull_b": down_b,
        "flat_bars": 1000.0 * max(flat_a, flat_b) / fy,
        "slope_bars": 1000.0 * max(down_a, down_b) / fy,
        "wall_hang": hang,
        "pressure_a": press_a,
        "pressure_b": press_b,
        "side_ratio": k,
    }
    if v["wall_pressure"] is not None:
        side = v["goods_factor"] * v["wall_pressure"]
        result["wall_pull_a"] = side * top_b / 2.0
        result["wall_pull_b"] = side * top_a / 2.0
    if v["corner_share"] is not None:
        first, second = hang / math.sin(slope_a), hang / math.sin(slope_b)
        result["corner_pull"] = v["corner_share"] * (wide_a * first + wide_b * second) / 2.0
    if min(v["slope_a"], v["slope_b"]) < v["friction_angle"] + 5.0:
        ctx.warn(
            "flat_hopper", "The hopper is hardly steeper than the friction angle of the goods. They may stay on it."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Walls and hopper of a rectangular concrete silo (GB 50077)",
        version="1.0.0",
        summary="Pulls in the walls and in the sloping plates of the pyramid hopper of a rectangular concrete silo from the pressure of the goods and the weights, and the bars for them, to GB 50077, annex K.",
        keywords=(
            "rectangular silo",
            "pyramid hopper",
            "bunker",
            "hopper plate",
            "corner tension",
            "矩形筒仓",
            "角锥形漏斗",
            "漏斗壁",
            "仓壁拉力",
            "GB 50077",
        ),
        inputs=(
            positive("width_a", "Inner width of wall A at the top of the hopper.", "m", "a_n"),
            positive("width_b", "Inner width of wall B there.", "m", "b_n"),
            positive(
                "section_width_a", "Inner width of plate A of the hopper at the section that is checked.", "m", "a_nh"
            ),
            positive("section_width_b", "Inner width of plate B there.", "m", "b_nh"),
            Param(
                "slope_a",
                "Slope of plate A from the horizontal.",
                unit="deg",
                symbol="α_a",
                hard_min=20.0,
                hard_max=85.0,
            ),
            Param(
                "slope_b",
                "Slope of plate B from the horizontal.",
                unit="deg",
                symbol="α_b",
                hard_min=20.0,
                hard_max=85.0,
            ),
            positive(
                "vertical_pressure",
                "Vertical pressure of the goods at the section, characteristic value (R-9004).",
                "kPa",
                "p_v",
            ),
            Param(
                "friction_angle",
                "Angle of inner friction of the goods.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=60.0,
            ),
            positive("thickness", "Thickness of the hopper plates and of the walls.", "mm", "t"),
            positive(
                "total_load",
                "Design load that hangs at the top of the hopper: goods, hopper and machines.",
                "kN",
                "G_1",
            ),
            positive(
                "section_load",
                "Design load that hangs at the section: goods above and below it, hopper and machines below it.",
                "kN",
                "G_2",
            ),
            positive(
                "wall_pressure",
                "Side pressure on the walls at the level that is checked, characteristic value.",
                "kPa",
                "p_h",
                False,
            ),
            Param(
                "corner_share",
                "Share c of figure K.1.4-2 for the pull in the corner ribs of a hopper on columns.",
                unit="1",
                symbol="c",
                required=False,
                hard_min=0.1,
                hard_max=0.6,
            ),
            BARS,
            Param(
                "goods_factor",
                "Partial factor of the stored goods.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="GB 50077, 4.1.6",
                hard_min=1.0,
                hard_max=1.6,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=0.9,
                hard_max=1.5,
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ_c",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("plate_pull_a", "Level pull in plate A, per metre along its slope.", "kN/m", "S_a"),
            Output("plate_pull_b", "Level pull in plate B, per metre along its slope.", "kN/m", "S_b"),
            Output("slope_pull_a", "Pull down the slope of plate A, per metre of width.", "kN/m", "N_inca"),
            Output("slope_pull_b", "Pull down the slope of plate B, per metre of width.", "kN/m", "N_incb"),
            Output("flat_bars", "Level bars for the larger pull, both faces together.", "mm**2/m", "A_s1"),
            Output("slope_bars", "Bars down the slope for the larger pull, both faces together.", "mm**2/m", "A_s2"),
            Output("wall_hang", "Vertical pull in the walls at the top of the hopper.", "kN/m", "N_v"),
            Output("wall_pull_a", "Level pull in wall A from the pressure on wall B.", "kN/m", "N_ha"),
            Output("wall_pull_b", "Level pull in wall B from the pressure on wall A.", "kN/m", "N_hb"),
            Output("corner_pull", "Pull at the top of each corner rib.", "kN", "N_t"),
            Output("pressure_a", "Design pressure at right angles to plate A, with its own weight.", "kPa", "p_a"),
            Output("pressure_b", "Design pressure at right angles to plate B, with its own weight.", "kPa", "p_b"),
            Output("side_ratio", "Side pressure over vertical pressure.", "1", "k"),
        ),
        formulas=(
            "S_a = p_b·b_nh·sin(α_a)/2, S_b = p_a·a_nh·sin(α_b)/2",
            "p_a = γ_Q·p_v·(cos²(α_a) + k·sin²(α_a)) + γ_G·γ_c·t·cos(α_a), and p_b with α_b",
            "k = tan²(45° − φ/2)",
            "N_inca = G_2/[2·(a_h + b_h)·sin(α_a)], a_h and b_h on the axes of the plates",
            "N_v = G_1/[2·(a + b)]",
            "N_ha = γ_Q·p_h·b_n/2, N_hb = γ_Q·p_h·a_n/2",
            "N_t = c·(a·N_v/sin(α_a) + b·N_v/sin(α_b))/2",
            "A_s1 = max(S_a, S_b)/f_y, A_s2 = max(N_inca, N_incb)/f_y",
        ),
        assumptions=(
            "The silo and its hopper are symmetric. Plate A meets plate B at all four corners.",
            "The axis of a plate lies half of its thickness outside the inner face. So the widths on the axes are a_nh + t/sin(α_b) and b_nh + t/sin(α_a).",
            "The pull of a wall is constant over its thickness.",
        ),
        limitations=(
            SCOPE_SILO,
            "The plates also bend out of their plane (K.1.5 to K.1.8), and walls on columns bend like deep beams. Add the bars for that.",
            "Read the share c from the figure of the code. It depends on the height of the hopper with its edge beam over its width.",
            "The pressures come from R-9004. For a deep silo the vertical pressure at the top of the hopper acts at all levels.",
        ),
        sources=(gb50077("4.2.7 and annex K", "Pressures on the plates and the pulls of a rectangular silo."),),
        related=(
            "mechanical/R-9002",
            "mechanical/R-9004",
            "mechanical/R-9001",
        ),
        formula=_formula,
    )
)
