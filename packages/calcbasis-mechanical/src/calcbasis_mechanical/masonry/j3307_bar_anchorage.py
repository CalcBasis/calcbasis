"""mechanical/J-3307 — anchorage, laps and least steel of bars in reinforced block walls (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import gb50003, gb55007, scope_error, wrong

CALC_ID = "mechanical/J-3307"


def _formula(v, ctx):
    bar, place = v["diameter"], v["place"]
    if place != "bed_joint" and bar > 25.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "bars in block walls are at most 25 mm thick (9.4.1).", "Use a thinner bar.")
    if place == "bed_joint" and bar > 6.0 * (1.0 + 1e-9):
        ctx.warn("thick_joint_bar", "A bar in a joint should be at most half as thick as the joint, 5 to 6 mm.")
    if v["wall_thickness"] <= bar:
        raise wrong(CALC_ID, "the bar is thicker than the wall.", "Check wall_thickness.")
    out = {}
    if place == "cavity":
        anchorage = max((30.0 if v["grade"] == "HRB335" else 35.0) * bar, 300.0)
        lap = (1.2 if v["close"] == "yes" else 1.1) * anchorage
        out |= {"compression_lap": max(0.7 * anchorage, 300.0), "cut_off": 20.0 * bar}
        if bar > 22.0 * (1.0 + 1e-9):
            ctx.warn("use_coupler", "Bars over 22 mm should be joined by couplers instead of laps.")
    elif place == "bond_beam":
        anchorage, lap = max(30.0 * bar, 300.0), max(35.0 * bar, 300.0)
        out["hook_length"] = max(15.0 * bar, 200.0)
    else:
        anchorage, lap = max(50.0 * bar, 300.0), max(55.0 * bar, 300.0)
        out["hook_length"] = max(20.0 * bar, 250.0)
    out |= {"anchorage": anchorage, "tension_lap": lap}
    if place != "bed_joint":
        steel = v["bars_per_layer"] * math.pi * bar**2 / 4.0
        out["least_spacing_steel"] = steel / (0.001 * v["wall_thickness"])
        if v["bar_spacing"] is not None:
            out["steel_ratio"] = steel / (v["wall_thickness"] * v["bar_spacing"])
            out["steel_utilization"] = 0.001 / out["steel_ratio"]
            if out["steel_utilization"] > 1.0 + 1e-9:
                ctx.warn("little_steel", "GB 55007 asks for at least 0.1 % of bars in each direction.")
            if v["bar_spacing"] > 900.0 * (1.0 + 1e-9):
                ctx.warn("wide_spacing", "Bars must stand at most 900 mm and a third of the wall apart.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage, laps and least steel of bars in reinforced block walls (GB 50003)",
        version="1.0.0",
        summary="Anchorage length and lap length of bars in grouted cavities, bond beams and bed joints, and the least steel of a wall.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "anchorage length",
            "lap length",
            "splice",
            "minimum reinforcement",
            "锚固长度",
            "搭接长度",
            "最小配筋率",
            "灌孔混凝土",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param("diameter", "Diameter of the bar.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "place",
                "cavity: vertical bar in a grouted cavity. bond_beam: horizontal bar in a grouted channel. bed_joint: bar in a mortar joint.",
                kind="choice",
                choices=("cavity", "bond_beam", "bed_joint"),
            ),
            Param(
                "grade",
                "Grade of a vertical bar.",
                kind="choice",
                choices=("HRB335", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="usual grade",
            ),
            Param(
                "close",
                "yes: bars that are spliced side by side are at most 75 mm apart and their splices are not shifted by 20 d.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="splices apart",
            ),
            Param(
                "bar_spacing",
                "Distance between the bars, to check the least steel.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bars_per_layer",
                "Bars at each such place.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one bar",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="b",
                required=False,
                default=190.0,
                default_reason="blocks of 190 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("anchorage", "Anchorage length in tension.", "mm", "l_a"),
            Output("tension_lap", "Lap length in tension.", "mm", "l_l"),
            Output("compression_lap", "Lap length in compression, vertical bars.", "mm", "l_lc"),
            Output("hook_length", "Least length of the bent part of a horizontal bar.", "mm", "l_h"),
            Output("cut_off", "Length past the section where a vertical bar is no longer needed.", "mm", "l_e"),
            Output("steel_ratio", "Bars over the section of the wall.", "1", "ρ"),
            Output(
                "least_spacing_steel", "Largest distance of the bars that still gives 0.1 % of steel.", "mm", "s_max"
            ),
            Output("steel_utilization", "0.1 % over the steel ratio. Enough up to 1.", "1", "u_ρ"),
        ),
        formulas=(
            "cavity: l_a = 30·d (HRB335), 35·d (HRB400), at least 300 mm",
            "tension lap 1.1·l_a, close splices 1.2·l_a; compression lap 0.7·l_a ≥ 300 mm",
            "bond beam: l_a = 30·d, lap 35·d, bend ≥ 15·d and 200 mm",
            "bed joint: l_a = 50·d, lap 55·d, bend ≥ 20·d and 250 mm",
            "ρ = n·π·d²/4/(b·s) ≥ 0.1 %",
        ),
        assumptions=(
            "The bar works at its full strength.",
            "The least length of 300 mm holds for every place, as 9.4.3 says for all bars and meshes.",
        ),
        limitations=(
            "GB 50003, 9.4.8, asked for 0.07 % of bars. GB 55007-2021, 4.4.3, has replaced it and asks for 0.1 % in each direction.",
            "Bars in joints that lap in different courses need 55·d and twice the distance of the joints.",
            "Frame-supported buildings have longer values: JGJ 248, B.0.8, gives 42·d and 48·d.",
            "For walls in earthquakes see mechanical/J-4013.",
        ),
        sources=(
            gb50003("9.4.1 to 9.4.5", "Anchorage and laps in cavities, channels and joints."),
            gb55007("4.4.3", "At least 0.1 % of bars in both directions, distances up to 900 mm."),
        ),
        related=(
            "mechanical/J-3301",
            "mechanical/J-3302",
            "mechanical/J-3304",
            "mechanical/J-4013",
        ),
        formula=_formula,
    )
)
