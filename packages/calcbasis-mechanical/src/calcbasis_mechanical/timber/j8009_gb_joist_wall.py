"""mechanical/J-8009 — floor joist with a wall near its support, and its overhang (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, wrong

CALC_ID = "mechanical/J-8009"


def _formula(v, ctx):
    depth, away = v["depth"], v["wall_distance"]
    if away > v["span"] / 2.0:
        raise wrong(
            CALC_ID, "the wall is nearer to the other support.", "Measure wall_distance from the nearer support."
        )
    counted = 0.0 if 1000.0 * away < depth * (1.0 - 1e-9) else v["wall_force"]
    shear = v["load"] * v["span"] / 2.0 + counted * (1.0 - away / v["span"])
    stress = 1500.0 * shear / (v["width"] * depth)
    largest = 0.0
    if v["width"] >= 40.0 and depth >= 185.0:
        largest = 0.61 if depth >= 235.0 else 0.40
    if v["overhang"] > largest * (1.0 + 1e-9):
        ctx.warn("long_overhang", "The overhang is longer than the code allows without calculation.")
    if v["overhang"] > 0.0 and v["overhang_direction"] == "across":
        if v["back_length"] is None:
            raise wrong(
                CALC_ID, "joists across the main ones need back_length.", "Give their length inside of the support."
            )
        if v["back_length"] < 6.0 * v["overhang"] * (1.0 - 1e-9):
            ctx.warn("short_back_length", "The part inside must be at least 6 times as long as the overhang.")
    if stress > v["shear_strength"] * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joist is overstressed in shear.")
    return {
        "utilization": stress / v["shear_strength"],
        "shear": shear,
        "stress": stress,
        "counted_force": counted,
        "largest_overhang": largest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor joist with a wall near its support, and its overhang (GB 50005)",
        version="1.0.0",
        summary="Shear of a timber floor joist that carries a wall across its span, where a wall closer to the support than the joist depth does not count, and the overhang that needs no calculation.",
        keywords=(
            "floor joist",
            "joist shear",
            "load bearing wall on joists",
            "cantilevered joist",
            "搁栅",
            "搁栅抗剪",
            "悬挑搁栅",
            "楼盖",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "span",
                "Span of the joist between supports.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("load", "Even design load on one joist.", unit="kN/m", symbol="q", hard_min=0.0),
            Param(
                "wall_force",
                "Design load of the wall on one joist.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no wall",
                hard_min=0.0,
            ),
            Param(
                "wall_distance",
                "Distance of the wall from the support.",
                unit="m",
                symbol="a_w",
                required=False,
                default=0.0,
                default_reason="over the support",
                hard_min=0.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overhang",
                "Overhang of the joist beyond its support.",
                unit="m",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="no overhang",
                hard_min=0.0,
            ),
            Param(
                "overhang_direction",
                "along: the joists themselves reach out. across: short joists at right angles to the main ones.",
                kind="choice",
                choices=("along", "across"),
                required=False,
                default="along",
                default_reason="joists that run through",
            ),
            Param(
                "back_length",
                "Length of the short joists inside of the support, for across.",
                unit="m",
                symbol="c_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("shear", "Shear force at the support.", "kN", "V"),
            Output("stress", "Largest shear stress.", "MPa", "τ"),
            Output("counted_force", "Part of the wall load that counts.", "kN", "P_c"),
            Output(
                "largest_overhang",
                "Overhang that needs no calculation and carries no other load; 0 for smaller joists.",
                "m",
                "c_max",
            ),
        ),
        formulas=(
            "P_c = 0 if a_w < h, else P",
            "V = q·l/2 + P_c·(1 - a_w/l)",
            "τ = 1.5·V/(b·h) ≤ f_v",
            "c_max = 400 mm for 40 mm × 185 mm, 610 mm from 40 mm × 235 mm",
        ),
        assumptions=(
            "The joist rests on two supports and has a full rectangular section.",
            "The wall runs at right angles to the joists.",
        ),
        limitations=(
            GB_SCOPE,
            "Only shear leaves out the wall next to the support. Count its load for bearing (mechanical/J-6007).",
            "Check bending and deflection on their own, and an overhang that carries a wall or a balcony by calculation.",
            "Sizes between the two printed ones take the smaller overhang.",
        ),
        sources=(
            gb50005(
                "9.2.2 and 9.6.11",
                "Wall within the joist depth from the support; overhangs of 400 and 610 mm; six times the length inside.",
            ),
        ),
        related=(
            "mechanical/J-6101",
            "mechanical/J-6102",
            "mechanical/J-6007",
            "mechanical/J-9201",
        ),
        formula=_formula,
    )
)
