"""mechanical/R-6402 — Lap zone of bars: staggering and cross bars (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)

CALC_ID = "mechanical/R-6402"


def _formula(v, ctx):
    bar, lap, share = v["bar_diameter"], v["lap_length"], v["lapped_share"]
    apart, area = v["bar_gap"], math.pi * v["bar_diameter"] ** 2 / 4.0
    allowed = min(4.0 * bar, 50.0)
    longer = lap + (apart if apart > allowed * (1.0 + 1e-9) else 0.0)
    pressed = v["force"] == "compression"
    needs = bar >= 20.0 * (1.0 - 1e-9) and share >= 25.0 * (1.0 - 1e-9)
    most = 100.0 if v["layers"] == "one" or pressed else 50.0
    result = {
        "used_lap": longer,
        "least_lap": max(15.0 * bar, 200.0),
        "stagger_gap": 0.3 * longer,
        "stagger_centres": 1.3 * longer,
        "neighbour_gap": max(2.0 * bar, 20.0),
        "share_limit": most,
        "share_factor": min(max(math.sqrt(share / 25.0), 1.0), 1.5),
        "cross_steel": area if needs else 0.0,
        "end_zone": longer / 3.0,
        "closed_links": 0.0,
    }
    if needs:
        size = v["cross_diameter"]
        result["bars_each_end"] = float(
            max(
                math.ceil(
                    max(area / 2.0 / (math.pi * size**2 / 4.0), longer / 3.0 / 150.0 + (0.0 if pressed else 1.0))
                    * (1.0 - 1e-9)
                ),
                1,
            )
        )
        if share > 50.0 * (1.0 + 1e-9) and v["lap_gap"] <= 10.0 * bar * (1.0 + 1e-9):
            result["closed_links"] = 1.0
            ctx.warn(
                "links_needed",
                "More than half of the bars lap close together, so the cross bars must be links or U-bars that are anchored in the section.",
            )
    else:
        ctx.warn(
            "no_extra_cross_bars",
            "The bars are thin or few of them lap, so the links or cross bars that are there for other reasons are enough.",
        )
    if pressed:
        result["outer_bar"] = 4.0 * bar
    if share > most * (1.0 + 1e-9):
        ctx.warn(
            "too_many_laps", "With bars in tension in more than one layer at most half of them may lap at one section."
        )
    if v["lap_gap"] < result["neighbour_gap"] * (1.0 - 1e-9):
        ctx.warn("laps_too_close", "The clear distance between laps next to each other is too small.")
    if lap < result["least_lap"] * (1.0 - 1e-9):
        ctx.warn("lap_too_short", "The lap is shorter than the least length of 15 diameters and 200 mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lap zone of bars: staggering and cross bars (EN 1992-1-1)",
        version="1.0.0",
        summary="Distance between laps, share of lapped bars, longer laps for bars that are apart, and the bars across a lap, to EN 1992-1-1, 8.7.2 to 8.7.4.",
        keywords=(
            "lap splice",
            "staggered laps",
            "transverse reinforcement",
            "lap zone",
            "splice",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "搭接",
            "横向钢筋",
            "错开搭接",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the lapped bars. For two sizes, the thicker one.", "mm", "φ"),
            positive("lap_length", "Design lap length, from mechanical/C-1412.", "mm", "l_0"),
            not_negative("bar_gap", "Clear distance between the two bars of a lap.", "mm", "c_l"),
            positive("lap_gap", "Clear distance between one lap and the next lap at the same section.", "mm", "a"),
            Param(
                "lapped_share",
                "Part of the bars that lap at one section: all laps whose centres are closer than 0.65·l_0.",
                unit="percent",
                symbol="ρ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "force",
                "Force in the bars.",
                kind="choice",
                choices=("tension", "compression"),
                default="tension",
                default_reason="on the safe side",
            ),
            Param(
                "layers",
                "Layers of the bars.",
                kind="choice",
                choices=("one", "more"),
                default="one",
                default_reason="the usual case",
            ),
            Param(
                "cross_diameter",
                "Diameter of the bars across the lap.",
                unit="mm",
                symbol="φ_t",
                default=10.0,
                default_reason="a common size",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "cross_steel",
                "Area of the cross bars over the whole lap. Zero if no extra bars are needed.",
                "mm**2",
                "A_st",
            ),
            Output("bars_each_end", "Number of cross bars at each end of the lap.", "1", "n_e"),
            Output("end_zone", "Length at each end where they stand.", "mm", "l_e"),
            Output("closed_links", "1 if they must be links or U-bars, else 0.", "1", "u"),
            Output(
                "outer_bar",
                "For compression: one more cross bar past each end of the lap, not farther than this.",
                "mm",
                "e_o",
            ),
            Output("used_lap", "Lap length with the addition for bars that are apart.", "mm", "l_u"),
            Output("least_lap", "Least lap length without regard to the anchorage length.", "mm", "l_min"),
            Output(
                "stagger_gap",
                "Least distance along the bars from the end of one lap to the start of the next.",
                "mm",
                "g_l",
            ),
            Output("stagger_centres", "The same from centre to centre.", "mm", "s_l"),
            Output("neighbour_gap", "Least clear distance between laps next to each other.", "mm", "a_min"),
            Output("share_limit", "Largest part of the bars that may lap at one section.", "percent", "ρ_max"),
            Output("share_factor", "Factor α_6 of the lap length for this part.", "1", "α_6"),
        ),
        formulas=(
            "l_u = l_0 + c_l if c_l > min(4·φ, 50 mm), else l_0",
            "l_min = max(15·φ, 200 mm)",
            "g_l = 0.3·l_u, s_l = 1.3·l_u, a_min = max(2·φ, 20 mm)",
            "φ ≥ 20 mm and ρ_1 ≥ 25 %: A_st = π·φ²/4, half of it within l_e = l_u/3 at each end, spaced at most 150 mm",
            "Tension: n_e = max(A_st/2/(π·φ_t²/4), l_e/150 mm + 1), rounded up; compression: l_e/150 mm without the 1",
            "Links or U-bars if ρ_1 > 50 % and a ≤ 10·φ",
            "e_o = 4·φ",
            "α_6 = √(ρ_1/25) from 1 to 1.5",
        ),
        assumptions=("The lap length already has the factor α_6.",),
        limitations=(
            SCOPE_EN,
            "The standard says 4·φ or 50 mm for the distance between the bars of a lap. The smaller one is used here.",
            "The least lap is also 0.3·α_6 of the anchorage length, which mechanical/C-1412 checks.",
            "Laps should not stand where the moments are large, such as in plastic hinges.",
            "For welded mesh other rules hold (8.7.5). For bars above 32 mm see 8.8.",
        ),
        sources=(
            en1992("8.7.2 and 8.7.3, Figures 8.7 and 8.8, Table 8.3", "Laps."),
            en1992("8.7.4, Figure 8.9", "Bars across the lap."),
        ),
        related=(
            "mechanical/C-1412",
            "mechanical/R-6401",
            "mechanical/R-6404",
            "mechanical/R-6407",
        ),
        formula=_formula,
    )
)
