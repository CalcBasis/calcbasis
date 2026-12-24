"""mechanical/C-4503 — Anchor tension passed on to pedestal bars (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import INCH, YIELD_STRENGTH, aci318, check_range
from ._codes import SCOPE_CODES as SCOPE
from ._gb import positive
from .c1412_anchorage_by_code import _aci318 as development

CALC_ID = "mechanical/C-4503"


def _formula(v, ctx):
    f, fy, bar, count = v["concrete_strength"], v["yield_strength"], v["bar_diameter"], v["bar_count"]
    check_range("aci318_95", f, fy, CALC_ID)
    if (v["side_cover"] is None) != (v["bar_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give side_cover and bar_spacing together.",
            hint="Leave both out for the safe value.",
        )
    pull = v["tension"] * 1e3
    needed = pull / (0.90 * fy)
    given = count * math.pi * bar**2 / 4.0
    ends = {
        "cover": v["side_cover"],
        "spacing": v["bar_spacing"],
        "coating": "none",
        "position": "bottom",
        "lap_share": 100.0,
    }
    lap = development(ends, bar, f, fy, 1.0)["lap_length"]
    slope = math.tan(math.radians(v["strut_angle"]))
    drop = v["offset"] * slope
    depth = lap + drop + v["top_cover"]
    result = {
        "needed_depth": depth,
        "lap_length": lap,
        "strut_drop": drop,
        "needed_steel": needed,
        "provided_steel": given,
        "steel_utilization": 100.0 * needed / given,
        "tie_force": pull / 1e3 / slope,
    }
    if needed > given * (1.0 + 1e-9):
        ctx.warn("too_few_bars", f"The tension needs {needed:.4g} mm² of bars; {given:.4g} mm² are there.")
    if v["offset"] > min(lap / 5.0, 6.0 * INCH) * (1.0 + 1e-9):
        ctx.warn(
            "wide_gap",
            "The bars lie farther from the anchor than a fifth of the lap or 6 in., the limit for lapped bars that do not touch (12.14.2.3).",
        )
    real = v["anchor_depth"]
    if real is not None:
        room = real - drop - v["top_cover"]
        result["available_lap"] = max(room, 0.0)
        result["depth_utilization"] = 100.0 * depth / real
        if depth > real * (1.0 + 1e-9):
            ctx.warn(
                "anchor_too_short",
                f"The anchor needs a depth of {depth:.4g} mm. Go deeper or use more and thinner bars.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anchor tension passed on to pedestal bars (ACI 318-95)",
        version="1.0.0",
        summary="How deep an anchor bolt must go into a pedestal so that its tension passes to the upright bars by a lap, and the area of these bars, with the development length of ACI 318-95.",
        keywords=(
            "anchor bolt",
            "pedestal reinforcement",
            "anchor reinforcement",
            "non-contact lap splice",
            "tension transfer",
            "development length",
            "锚栓拉力",
            "墩柱钢筋",
            "搭接传力",
            "锚栓埋深",
            "美标锚栓",
            "ACI 318",
        ),
        inputs=(
            positive("tension", "Factored tension of the anchors that these bars take over.", "kN", "T_u"),
            positive("bar_diameter", "Diameter of the upright bars.", "mm", "d"),
            positive("bar_count", "Number of upright bars that take the tension.", "1", "n"),
            positive("concrete_strength", "Specified cylinder strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            positive("offset", "Distance across from the anchor to the bar, between their middles.", "mm", "g"),
            positive("top_cover", "Distance from the top of the pedestal to the top end of the bars.", "mm", "c_t"),
            Param(
                "strut_angle",
                "Angle of the strut from the anchor head to the bar, measured from the horizontal.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="a usual choice for struts in concrete; a flatter strut needs less depth but pushes harder on the ties",
                hard_min=25.0,
                hard_max=65.0,
                range_reason="struts outside 25 to 65 degrees are not reliable",
            ),
            positive(
                "anchor_depth",
                "Depth of the anchor head below the top of the pedestal, to check it.",
                "mm",
                "h_a",
                False,
            ),
            positive(
                "side_cover",
                "Clear cover of the bars at the side. With bar_spacing it can shorten the lap.",
                "mm",
                "c_s",
                False,
            ),
            positive("bar_spacing", "Clear distance between the bars.", "mm", "s_b", False),
        ),
        outputs=(
            Output("needed_depth", "Depth of the anchor head below the top of the pedestal.", "mm", "h_req"),
            Output("lap_length", "Lap length of the bars, class B.", "mm", "l_s"),
            Output(
                "strut_drop",
                "Height that the strut needs between the anchor head and the start of the lap.",
                "mm",
                "l_g",
            ),
            Output("needed_steel", "Area of upright bars for the tension.", "mm**2", "A_n"),
            Output("provided_steel", "Area of the given bars.", "mm**2", "A_st"),
            Output("steel_utilization", "Needed over given area.", "percent", "η_s"),
            Output("tie_force", "Push of the struts to the side, which the ties must hold.", "kN", "H_u"),
            Output("available_lap", "Lap that the given depth leaves.", "mm", "l_v"),
            Output("depth_utilization", "Needed over given depth.", "percent", "η_h"),
        ),
        formulas=(
            "A_n = T_u/(0.90·f_yk), A_st = n·π·d²/4, η_s = A_n/A_st",
            "l_s = 1.3·l_d ≥ 12 in (class B), l_d from 12.2.3",
            "l_g = g·tan θ",
            "h_req = l_s + l_g + c_t, η_h = h_req/h_a",
            "l_v = h_a − l_g − c_t",
            "H_u = T_u/tan θ",
        ),
        assumptions=(
            "The head of the anchor sends the force to the bars by straight struts; the lap starts where the strut meets the bar.",
            "The bars take the whole tension; the concrete takes none.",
            "All the bars carry the same share.",
        ),
        limitations=(
            SCOPE,
            "ACI 318-95 has no chapter on anchors. The path of the force is statics; later editions treat anchor reinforcement on their own and need to be checked where they apply.",
            "The steel of the anchor, its head and the side blow-out of the concrete are separate checks.",
            "Below the anchor the bars must be anchored in the footing for the same tension.",
            "The ties must hold H_u over the height of the lap and near the anchor head.",
        ),
        sources=(aci318("9.3.2, 12.2.3, 12.14.2.3, 12.15 and 12.17.2.3", "Development length and tension laps."),),
        related=(
            "mechanical/C-1412",
            "mechanical/C-4502",
            "mechanical/C-4204",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
