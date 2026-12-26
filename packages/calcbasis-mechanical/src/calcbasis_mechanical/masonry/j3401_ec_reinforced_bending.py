"""mechanical/J-3401 — reinforced masonry in bending, with a small axial load (Eurocode 6)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, missing, scope_error

CALC_ID = "mechanical/J-3401"


def _compressed_width(v) -> tuple[float, float | None]:
    """Effective width and thickness of the flange; no thickness for a rectangle."""
    if v["section"] == "rectangular":
        return v["width"], None
    if v["flange_thickness"] is None or v["rib_width"] is None or v["clear_height"] is None:
        raise missing(
            CALC_ID, "a section with a flange needs more input.", "Give flange_thickness, rib_width and clear_height."
        )
    flange = min(v["flange_thickness"], 0.5 * v["effective_depth"])
    times, share = (12.0, 3.0) if v["section"] == "t_shaped" else (6.0, 6.0)
    return min(v["width"], v["rib_width"] + times * flange, 1000.0 * v["clear_height"] / share), flange


def _added_moment(v) -> float:
    force, thickness, height = v["axial_force"], v["wall_thickness"], v["effective_height"]
    if force == 0.0:
        return 0.0
    if thickness is None or height is None:
        raise missing(CALC_ID, "an axial force needs more input.", "Give wall_thickness and effective_height.")
    if 1000.0 * force / (v["width"] * thickness) > 0.3 * v["strength"] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the axial stress is above 0.3·f_d, so the section cannot be designed for bending alone.",
            "Use a full analysis of the section with axial force.",
        )
    return force * height**2 / (2.0 * thickness) if 1000.0 * height > 12.0 * thickness * (1.0 + 1e-9) else 0.0


def _formula(v, ctx):
    depth, strength, steel = v["effective_depth"], v["strength"], v["bar_strength"]
    width, flange = _compressed_width(v)
    if flange is None:
        most = (0.4 if v["unit_group"] == "group_1" else 0.3) * strength * width * depth**2 / 1e6
    else:
        most = strength * width * flange * (depth - 0.5 * flange) / 1e6
    block = strength * width * depth
    tension = v["bar_area"] * steel / block
    if tension >= 1.0:
        raise scope_error(CALC_ID, "the bars pull more than the whole section can press.", "Use fewer bars.")
    arm = min(1.0 - 0.5 * tension, 0.95) * depth
    resistance = min(v["bar_area"] * steel * arm / 1e6, most)
    moment = v["moment"] + _added_moment(v)
    ratio = v["bar_area"] / (width * depth)
    out = {
        "utilization": moment / resistance,
        "moment_resistance": resistance,
        "lever_arm": arm,
        "masonry_limit": most,
        "design_moment": moment,
        "effective_width": width,
        "bar_ratio": ratio,
    }
    relative = 1e6 * moment / (block * depth)
    if moment <= most and relative < 0.5:
        needed = min(0.5 * (1.0 + math.sqrt(1.0 - 2.0 * relative)), 0.95) * depth
        out["bars_needed"] = 1e6 * moment / (steel * needed)
    if ratio < 0.0005 * (1.0 - 1e-9):
        ctx.warn("few_bars", "The bars are below 0.05 % of the section, the least for bars that carry load.")
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The moment is above what the section carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry in bending, with a small axial load (Eurocode 6)",
        version="1.0.0",
        summary="Moment that a reinforced masonry beam or wall carries, rectangular or with flanges, and the area of bars that the moment needs.",
        keywords=(
            "reinforced masonry",
            "bending",
            "lever arm",
            "pocket wall",
            "flanged section",
            "additional moment",
            "配筋砌体",
            "受弯承载力",
            "口袋式挡土墙",
            "翼缘截面",
            "附加弯矩",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "moment",
                "Design moment on the width of the section.",
                unit="kN*m",
                symbol="M_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_area",
                "Area of the bars in tension.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the compressed face. For a wall with bars in pockets or ribs the distance between them.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_depth",
                "Distance of the bars from the compressed face.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars: the characteristic strength over 1.15.",
                unit="MPa",
                symbol="f_yd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "unit_group",
                "group_1: units of Group 1 that are not of lightweight aggregate. other: Groups 2 to 4 and lightweight aggregate units.",
                kind="choice",
                choices=("group_1", "other"),
            ),
            Param(
                "section",
                "rectangular, t_shaped or l_shaped.",
                kind="choice",
                choices=("rectangular", "t_shaped", "l_shaped"),
                required=False,
                default="rectangular",
                default_reason="most common",
            ),
            Param(
                "flange_thickness",
                "Thickness of the flange. At most half the effective depth counts.",
                unit="mm",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rib_width",
                "Width of the pocket or rib, for a section with a flange.",
                unit="mm",
                symbol="t_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_height",
                "Clear height of the wall, for a section with a flange.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Design axial force on the same width.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                default=0.0,
                default_reason="bending alone",
                hard_min=0.0,
            ),
            Param(
                "wall_thickness",
                "Full depth of the section, for the axial force.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height, for the axial force.",
                unit="m",
                symbol="h_ef",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment_resistance", "Moment that the section carries.", "kN*m", "M_Rd"),
            Output(
                "bars_needed", "Area of bars that the moment needs, if the masonry is strong enough.", "mm**2", "A_req"
            ),
            Output("lever_arm", "Lever arm.", "mm", "z"),
            Output("masonry_limit", "Largest moment for the masonry in compression.", "kN*m", "M_max"),
            Output("design_moment", "Moment with the part from the axial force.", "kN*m", "M_tot"),
            Output("effective_width", "Width that counts in compression.", "mm", "b_ef"),
            Output("bar_ratio", "Bars over the effective section.", "1", "ρ"),
        ),
        formulas=(
            "M_Rd = A_s·f_yd·z ≤ M_max",
            "z = d·(1 − 0.5·A_s·f_yd/(b_ef·d·f_d)) ≤ 0.95·d",
            "rectangle: M_max = 0.4·f_d·b·d² for Group 1, else 0.3·f_d·b·d²",
            "flange: M_max = f_d·b_ef·t_f·(d − 0.5·t_f)",
            "T: b_ef = min(b, t_r + 12·t_f, h/3)",
            "L: b_ef = min(b, t_r + 6·t_f, h/6)",
            "M_tot = M_Ed + N_Ed·h_ef²/(2000·t) for h_ef/t > 12",
        ),
        assumptions=(
            "The bars yield, and the masonry in tension carries nothing.",
            "The strength of the masonry holds in the direction of the compression: along the bed joints for a beam.",
        ),
        limitations=(
            EC_SCOPE,
            "Bars in pockets that are too far apart to count as a flanged section: use a width of at most three thicknesses.",
            "With an axial stress up to 0.3·f_d the force is left out of the resistance, on the safe side.",
            "Anchorage, cover against corrosion and the span to depth ratio need their own checks.",
        ),
        sources=(
            en1996("6.6.2", "Equations 6.22 to 6.26 with their limits."),
            en1996("6.6.3, 8.2.3", "Effective width of flanges, equation 6.28, and the least area of bars."),
        ),
        related=(
            "mechanical/J-3403",
            "mechanical/J-3101",
            "mechanical/J-3302",
            "mechanical/J-1101",
        ),
        formula=_formula,
    )
)
