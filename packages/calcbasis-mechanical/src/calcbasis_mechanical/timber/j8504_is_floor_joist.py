"""mechanical/J-8504 — timber floor joist and boards (IS 3670)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is883, is3670, scope_error, sp33

CALC_ID = "mechanical/J-8504"


def _formula(v, ctx):
    span, gap, width, depth = 1000.0 * v["span"], v["spacing"], v["width"], v["depth"]
    if depth > 300.0:
        raise scope_error(CALC_ID, "joists deeper than 300 mm need a form factor.", "Use mechanical/J-6601.")
    if span <= 2.0 * depth:
        raise scope_error(CALC_ID, "the span must be above 2 depths.", "Check the units of span and depth.")
    area_load = (v["dead_load"] + v["live_load"]) / 1000.0
    load = area_load * gap
    bending = load * span**2 / 8.0 * 6.0 / (width * depth**2)
    shear = 1.5 * load * (span / 2.0 - depth) / (width * depth)
    lasting = load + (v["dead_load"] * gap / 1000.0 if v["creep"] == "yes" else 0.0)
    sag = 5.0 * lasting * span**4 / (32.0 * v["modulus"] * width * depth**3)
    board = 0.0 if v["board_thickness"] is None else 0.75 * area_load * gap**2 / v["board_thickness"] ** 2
    use = max(bending / v["bending_strength"], shear / v["shear_strength"], board / v["bending_strength"])
    limit = span / 360.0
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending or shear stress is above the permissible one.")
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above 1/360 of the span.")
    longest, widest = (3.0, 450.0) if v["floor"] == "ground" else (4.0, 400.0)
    if v["span"] > longest * (1.0 + 1e-9):
        ctx.warn("long_span", f"The code keeps joists to {longest:g} m here: set binders under them.")
    if not 300.0 * (1.0 - 1e-9) <= gap <= widest * (1.0 + 1e-9):
        ctx.warn("unusual_spacing", f"The code spaces joists 300 to {widest:g} mm apart.")
    if width < 50.0 or not 3.0 * (1.0 - 1e-9) <= depth / width <= 4.0 * (1.0 + 1e-9):
        ctx.warn("proportions", "Joists should be at least 50 mm wide and 3 to 4 times as deep as wide.")
    return {
        "utilization": max(use, sag / limit),
        "bending_stress": bending,
        "shear_stress": shear,
        "deflection": sag,
        "deflection_limit": limit,
        "board_stress": board,
        "guide_depth": 40.0 * v["span"] + 50.0,
        "strut_rows": math.ceil(v["span"] / 2.0 - 1e-9) - 1 if v["span"] > 2.5 else 0,
        "line_load": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber floor joist and boards (IS 3670)",
        version="1.0.0",
        summary="Bridging joist of a timber floor: bending, shear and deflection against 1/360 of the span, with the usual proportions, strutting and floor boards.",
        keywords=(
            "floor joist",
            "bridging joist",
            "timber floor",
            "floor boards",
            "strutting",
            "木楼盖",
            "搁栅",
            "木地板",
            "龙骨",
            "剪刀撑",
            "IS 3670",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param("span", "Effective span of the joists.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("spacing", "Distance between joists.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the joist.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the joist.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("dead_load", "Dead load of the floor with the joists.", unit="kN/m**2", symbol="g", hard_min=0.0),
            Param(
                "live_load",
                "Live load on the floor.",
                unit="kN/m**2",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Permissible bending stress, from mechanical/J-5201.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Permissible horizontal shear.",
                unit="MPa",
                symbol="f_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "board_thickness",
                "Thickness of the floor boards, to check them too.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor",
                "ground: spans up to 3 m on dwarf walls. upper: up to 4 m.",
                kind="choice",
                choices=("ground", "upper"),
                required=False,
                default="upper",
                default_reason="a floor over a room",
            ),
            Param(
                "creep",
                "yes: the dead load counts twice in the deflection.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="timber that is dry at first",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("bending_stress", "Bending stress in the joist.", "MPa", "f_ab"),
            Output("shear_stress", "Shear stress in the joist.", "MPa", "H"),
            Output("deflection", "Deflection.", "mm", "δ"),
            Output("deflection_limit", "Limit of the deflection, 1/360 of the span.", "mm", "δ_p"),
            Output("board_stress", "Bending stress in the boards, 0 without boards.", "MPa", "f_t"),
            Output("guide_depth", "Depth by the rule of thumb of the code.", "mm", "D_g"),
            Output("strut_rows", "Rows of strutting between the joists.", "1", "n_r"),
            Output("line_load", "Load along a joist.", "kN/m", "w"),
        ),
        formulas=(
            "w = (g + q)·s",
            "f_ab = 6·M/(b·D²), M = w·L²/8",
            "H = 3·V/(2·b·D), V = w·(L/2 - D)",
            "δ = 5·(2·g + q)·s·L⁴/(384·E·I) ≤ L/360",
            "f_t = 3·(g + q)·s²/(4·t²)",
            "D_g = 4·L + 5, in cm with L in m",
        ),
        assumptions=(
            "Joists on two supports with an even load.",
            "Loads within a depth of the support pass straight into it, as in IS 883.",
            "The boards are of the same strength as the joists and are taken as single spans, on the safe side.",
        ),
        limitations=(
            "A code of permissible stresses: forces are working values, without load factors.",
            "Vibration under walking is not checked; the code answers it with strutting and the limit of 1/360.",
            "Check the bearing on the wall plate with mechanical/J-6603.",
        ),
        sources=(
            is3670("8.1, 8.1.1, 9.1", "Spans, spacings, proportions, strutting and boards."),
            is883("7.5", "Bending, shear and deflection."),
            sp33("6.2.2", "Notes on timber floors."),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-6602",
            "mechanical/J-6603",
            "mechanical/J-8107",
        ),
        formula=_formula,
    )
)
