"""mechanical/J-6608 — nailed laminated timber beam (IS 4983)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is883, is4983, scope_error, whole_up

CALC_ID = "mechanical/J-6608"


# Table 1: beam width up to, nail diameter and length
_NAILS = ((70.0, 3.75, 75.0), (90.0, 4.0, 100.0), (120.0, 5.0, 125.0), (150.0, 5.0, 150.0))


def _formula(v, ctx):
    span, width, depth, count = 1000.0 * v["span"], v["width"], v["depth"], v["planks"]
    if not 20.0 * (1.0 - 1e-9) <= width / count <= 30.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "each plank must be 20 to 30 mm thick.", "Change the width or the number of planks.")
    if width > 150.0 or width < 50.0:
        raise scope_error(CALC_ID, "the table of nails covers beams 50 to 150 mm wide.", "Change the width.")
    if depth > 250.0:
        raise scope_error(CALC_ID, "planks may be at most 250 mm deep.", "Use glued laminated timber.")
    if 2.0 * v["first_joint"] >= v["span"]:
        raise scope_error(CALC_ID, "the first joint lies past midspan.", "Measure it from the nearer support.")
    _, thick, long = next(row for row in _NAILS if width <= row[0])
    if depth < (125.0 if thick == 5.0 else 100.0):
        raise scope_error(CALC_ID, "the beam is too shallow for its nails.", "Take 100 mm, or 125 mm with 5 mm nails.")
    if v["first_joint"] < 0.3 * (1.0 - 1e-9):
        ctx.warn("early_joint", "Joints should be 0.3 to 0.6 m apart, also from the support.")
    load = v["dead_load"] + v["live_load"]
    bending = load * span**2 / 8.0 * 6.0 / (width * depth**2)
    force = load * v["span"] / 2.0
    shear = 1500.0 * force / (width * depth)
    left = count / (count - 1.0)
    beside = shear * (1.0 - 2.0 * v["first_joint"] / v["span"]) * left
    inertia = width * depth**3 / 12.0
    sag = 5.0 * (2.0 * v["dead_load"] + v["live_load"]) * span**4 / (384.0 * v["modulus"] * inertia)
    limit = span / (480.0 if v["ceiling"] == "brittle" else 360.0)
    use = max(bending / v["bending_strength"], max(shear, beside) / v["shear_strength"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending or shear stress is above the permissible one.")
    elif bending * left > v["bending_strength"] * (1.0 + 1e-9):
        ctx.warn(
            "joint_at_midspan", "Keep joints out of the middle: with one plank missing the stress is too high there."
        )
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    if width < span / 50.0 * (1.0 - 1e-9):
        ctx.warn("narrow", "The beam should be at least 1/50 of the span wide.")
    nails = max(whole_up(force / v["nail_strength"]), 4)
    return {
        "utilization": max(use, sag / limit),
        "bending_stress": bending,
        "jointed_stress": bending * left,
        "shear_stress": shear,
        "jointed_shear": beside,
        "deflection": sag,
        "deflection_limit": limit,
        "nails": nails,
        "row_spacing": min(75.0, depth / whole_up(nails / 4.0)),
        "nail_diameter": thick,
        "nail_length": long,
        "camber": span / 160.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nailed laminated timber beam (IS 4983)",
        version="1.0.0",
        summary="Beam of upright planks nailed side by side with staggered joints: bending, shear beside a plank joint, deflection, nails and camber.",
        keywords=(
            "nailed laminated beam",
            "nail laminated",
            "planks",
            "built-up beam",
            "camber",
            "钉合梁",
            "叠层木梁",
            "拼合梁",
            "起拱",
            "IS 4983",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param("span", "Effective span.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of the beam: all planks together.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the beam, at most 250 mm.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "planks",
                "Planks side by side, each 20 to 30 mm thick.",
                symbol="n",
                required=True,
                hard_min=2.0,
                hard_max=7.0,
                whole=True,
            ),
            Param(
                "dead_load", "Dead load along the beam with its own weight.", unit="kN/m", symbol="w_d", hard_min=0.0
            ),
            Param(
                "live_load",
                "Live load along the beam.",
                unit="kN/m",
                symbol="w_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Permissible bending stress.",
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
                "nail_strength",
                "Shear strength of one nail for the species, Table 2 of the code.",
                unit="kN",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_joint",
                "Distance from the support to the first joint in a plank.",
                unit="m",
                symbol="x",
                required=False,
                default=0.3,
                default_reason="the smallest stagger of the joints",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ceiling",
                "brittle: carries gypsum, slates, tiles or asbestos sheets, limit 1/480. other: 1/360.",
                kind="choice",
                choices=("brittle", "other"),
                required=False,
                default="other",
                default_reason="no brittle finish",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("bending_stress", "Bending stress of the whole section.", "MPa", "f_ab"),
            Output("jointed_stress", "The same with one plank missing.", "MPa", "f_j"),
            Output("shear_stress", "Shear stress at the support.", "MPa", "H"),
            Output("jointed_shear", "Shear stress at the first joint, with one plank missing.", "MPa", "H_j"),
            Output("deflection", "Deflection, with twice the dead load.", "mm", "δ"),
            Output("deflection_limit", "Limit of the deflection.", "mm", "δ_p"),
            Output("nails", "Nails within a length equal to the depth, near the support.", "1", "n_n"),
            Output("row_spacing", "Spacing of the upright rows of four nails.", "mm", "s_1"),
            Output("nail_diameter", "Diameter of the nails, Table 1.", "mm", "d"),
            Output("nail_length", "Length of the nails, Table 1.", "mm", "l"),
            Output("camber", "Camber to build in.", "mm", "c"),
        ),
        formulas=(
            "f_ab = 6·M/(b·D²), M = (w_d + w_l)·L²/8",
            "H = 3·V/(2·b·D), V = (w_d + w_l)·L/2",
            "H_j = 3·V_x/(2·b·D)·n/(n - 1), V_x = V·(1 - 2·x/L)",
            "δ = 5·(2·w_d + w_l)·L⁴/(384·E·I)",
            "n_n = V/p, at least 4",
            "c = L/160",
        ),
        assumptions=(
            "Two supports and an even load.",
            "The joints are staggered by 0.3 to 0.6 m, so that only one plank is cut at any place.",
            "Between the widths of Table 1 the next larger nails count.",
        ),
        limitations=(
            "The standard is from 1968; no later edition was found. The permissible stresses are those of IS 883.",
            "A code of permissible stresses: forces are working values, without load factors.",
            "The code checks bending with the whole section. The stress with one plank missing comes as extra information.",
            "Near the joints of the planks the nail rows go down to 50 mm.",
        ),
        sources=(
            is4983("4, 5, 6, Tables 1 and 2, Appendix A", "Sizes, deflection, nails and a worked example."),
            is883("7.5", "Bending, shear and deflection."),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-6602",
            "mechanical/J-5201",
            "mechanical/J-7401",
        ),
        formula=_formula,
    )
)
