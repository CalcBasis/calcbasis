"""mechanical/C-5111 — Sump or lift pit in a raft foundation (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, not_negative, positive, statics, zero
from .c5105_beam_raft_slab import _formula as panel

CALC_ID = "mechanical/C-5111"
SCOPE = "Uses 8.4.12 of GB 50007-2011 for the bottom slab of the pit; moments and bar lengths are statics and geometry."
WATER = 9.80665  # kN/m3


def _formula(v, ctx):
    one, two = min(v["pit_width"], v["pit_length"]), max(v["pit_width"], v["pit_length"])
    drop, slope = v["pit_depth"], math.radians(v["slope_angle"])
    deeper = drop + (v["height"] - v["raft_height"]) / 1000.0
    if deeper < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the underside of the pit lies above the underside of the raft.",
            hint="pit_depth is the difference between the two top faces.",
        )
    p = v["net_pressure"] + (v["water_factor"] * WATER * deeper if v["water"] == "yes" else 0.0)
    found = panel(
        {
            "short_span": one,
            "long_span": two,
            "net_pressure": p,
            "panel": "two_way",
            "height": v["height"],
            "effective_depth": v["effective_depth"],
            "tensile_strength": v["tensile_strength"],
            "bar_edge": None,
        },
        ctx,
    )
    parts = one**4 + two**4
    across, along = p * two**4 / parts * one**2, p * one**4 / parts * two**2
    result = {
        "pressure": p,
        "punching_utilization": found["punching_utilization"],
        "shear_utilization": found["shear_utilization"],
        "needed_depth": found["needed_depth"],
        "top_moment_short": across / 8.0,
        "top_moment_long": along / 8.0,
        "end_moment_short": across / 12.0,
        "end_moment_long": along / 12.0,
        "slope_run": deeper / math.tan(slope),
        "slope_length": deeper / math.sin(slope),
        "slope_bar_length": deeper / math.sin(slope) + 2.0 * v["anchorage_length"] / 1000.0,
        "excavation_width": one + 2.0 * deeper / math.tan(slope),
    }
    if v["steel_strength"] is not None:
        least = 1.5 * v["height"]
        for name, moment in (("steel_short", across / 8.0), ("steel_long", along / 8.0), ("end_steel", across / 12.0)):
            result[name] = max(moment * 1e6 / (0.9 * v["steel_strength"] * v["effective_depth"]), least)
    if v["column_distance"] is not None:
        reach = v["raft_effective_depth"] if v["raft_effective_depth"] is not None else v["raft_height"]
        result["free_distance"] = reach / 1000.0
        if v["column_distance"] < reach / 1000.0 * (1.0 - 1e-9):
            ctx.warn(
                "column_near_pit",
                f"The punching cone of the column needs {reach / 1000.0:.4g} m and the pit is {v['column_distance']:.4g} m away. Leave that side out of the punching perimeter of the column (C-5102), or make the raft thicker there.",
            )
    if v["height"] < v["raft_height"] * (1.0 - 1e-9):
        ctx.warn(
            "thinner_than_raft",
            "The bottom of the pit is thinner than the raft. The bars and the moment of the raft must still pass around the pit.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sump or lift pit in a raft foundation (GB 50007)",
        version="1.0.0",
        summary="Bottom slab of a pit in a raft: punching and shear from the soil and water pressure, moments and bars, the sloped sides with the length of their bars, and the distance that a column must keep from the pit.",
        keywords=(
            "电梯基坑底板",
            "bottom of a lift pit",
            "lift pit",
            "elevator pit",
            "sump",
            "raft",
            "mat foundation",
            "step in raft",
            "sloped side",
            "punching",
            "uplift pressure",
            "集水坑",
            "电梯井",
            "电梯基坑",
            "降板",
            "筏板",
            "筏形基础",
            "坑底板",
            "斜坡配筋",
            "冲切",
            "GB 50007",
        ),
        inputs=(
            positive("pit_width", "Clear width of the pit.", "m", "l_1"),
            positive("pit_length", "Clear length of the pit.", "m", "l_2"),
            positive(
                "pit_depth", "Depth of the pit, from the top of the raft to the top of its bottom slab.", "m", "h_p"
            ),
            positive("height", "Thickness of the bottom slab of the pit.", "mm", "h"),
            positive("effective_depth", "Effective depth of this slab.", "mm", "h_0"),
            positive("raft_height", "Thickness of the raft.", "mm", "h_r"),
            positive("net_pressure", "Design net pressure below the raft, soil and water together.", "kPa", "p_n"),
            Param(
                "water",
                "Does ground water stand above the underside of the pit? The deeper base then gets more water pressure.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="dry pit, or net_pressure already holds for the level of the pit",
            ),
            positive(
                "water_factor",
                "Load factor for the extra water pressure.",
                "1",
                "γ_w1",
                default=1.3,
                default_reason="factor for permanent loads of GB 55001",
            ),
            positive("tensile_strength", "Design tensile strength of the concrete.", "MPa", "f_t"),
            positive("steel_strength", "Design strength of the bars.", "MPa", "f_y", False),
            Param(
                "slope_angle",
                "Angle of the sloped underside at the edge of the pit, from the level.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="usual slope; 60° is common in good soil",
                hard_min=20.0,
                hard_max=90.0,
            ),
            zero(
                "anchorage_length",
                "Anchorage length of the bars beyond each bend.",
                "mm",
                "l_a",
                "length without anchorage",
            ),
            not_negative(
                "column_distance",
                "Distance from the face of the nearest column to the edge of the pit.",
                "m",
                "s_c",
                False,
            ),
            positive("raft_effective_depth", "Effective depth of the raft at that column.", "mm", "h_r0", False),
        ),
        outputs=(
            Output("punching_utilization", "Punching force of the bottom slab over the capacity.", "percent", "η_p"),
            Output("shear_utilization", "Shear of the bottom slab over the capacity.", "percent", "η_v"),
            Output("needed_depth", "Effective depth that punching needs.", "mm", "h_0n"),
            Output("pressure", "Design pressure below the pit.", "kPa", "p"),
            Output(
                "top_moment_short",
                "Moment in the middle along the short side, free ends, tension at the top.",
                "kN*m/m",
                "M_1",
            ),
            Output("top_moment_long", "The same along the long side.", "kN*m/m", "M_2"),
            Output(
                "end_moment_short",
                "Moment at the ends of the short side, fixed ends, tension at the bottom.",
                "kN*m/m",
                "M_1e",
            ),
            Output("end_moment_long", "The same for the long side.", "kN*m/m", "M_2e"),
            Output("steel_short", "Top bars along the short side.", "mm**2/m", "A_1"),
            Output("steel_long", "Top bars along the long side.", "mm**2/m", "A_2"),
            Output("end_steel", "Bottom bars along the short side at the ends.", "mm**2/m", "A_1e"),
            Output("slope_run", "Width of the slope in plan.", "m", "b_s"),
            Output("slope_length", "Length of the slope.", "m", "l_s"),
            Output("slope_bar_length", "Length of a bar along the slope with its anchorage at both ends.", "m", "l_b"),
            Output("excavation_width", "Width of the pit at the level of the underside of the raft.", "m", "l_x"),
            Output("free_distance", "Distance that the punching cone of the column needs.", "m", "s_0"),
        ),
        formulas=(
            "p = p_n + γ_w1·γ_w·t, t = h_p + h − h_r (with ground water)",
            "p·(l_1 − 2·h_0)·(l_2 − 2·h_0) ≤ 0.7·β_hp·f_t·2·(l_1 + l_2 − 2·h_0)·h_0 (8.4.12)",
            "q_1 = p·l_2⁴/(l_1⁴ + l_2⁴), q_2 = p − q_1",
            "M_i = q_i·l_i²/8, M_ie = q_i·l_i²/12",
            "l_s = t/sin α, l_b = l_s + 2·l_a, b_s = t/tan α",
        ),
        assumptions=(
            "The bottom slab spans between the thick edges of the pit like a panel between beams.",
            "Middle moments are taken with free ends and end moments with fixed ends, so both are on the safe side.",
            "The least steel is 0.15 % of the section (8.2.1, 8.4.15).",
        ),
        limitations=(
            SCOPE,
            "The slope must be as thick, measured square to it, as the slab it continues.",
            "The moments of the raft itself around the pit come from the calculation of the raft (C-5107).",
            "Bars of the raft that end at the pit must be anchored from the slope on (C-1411).",
            "GB 50007 has no clause for pits; 8.4.12 is applied to the bottom slab as a panel.",
        ),
        sources=(
            gb50007("8.4.12", "Punching and shear of a panel of a raft slab."),
            statics,
        ),
        related=(
            "mechanical/C-5105",
            "mechanical/C-5102",
            "mechanical/C-5404",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
