"""mechanical/J-3605 — reinforced masonry column or pilaster (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    US_LOADS,
    US_SCOPE,
    US_STEEL_MODULUS,
    US_STEEL_STRESS,
    US_STRENGTH,
    scope_error,
    tm5809,
    us_cracked,
    us_flexure_stress,
    us_modulus,
    us_rise,
    wrong,
)

CALC_ID = "mechanical/J-3605"


def _formula(v, ctx):
    width, thickness, depth = v["width"], v["thickness"], v["effective_depth"]
    if depth >= thickness or v["tension_steel"] > v["steel_area"]:
        raise wrong(CALC_ID, "the bars do not fit the section.", "Check effective_depth, steel_area and tension_steel.")
    factor = 1.0
    if v["effective_height"] is not None:
        slender = 1000.0 * v["effective_height"] / (40.0 * v["nominal_thickness"])
        if slender >= 1.0:
            raise scope_error(CALC_ID, "the column is 40 times as high as thick or more.", "Use a thicker one.")
        factor = 1.0 - slender**3
    strength, rise = v["masonry_strength"], us_rise(v)
    modular = US_STEEL_MODULUS / us_modulus(strength)
    share = v["steel_area"] / (width * thickness)
    if not 0.005 * (1.0 - 1e-9) <= share <= 0.04 * (1.0 + 1e-9):
        ctx.warn("steel_share", "The manual wants 0.5 to 4 percent of upright bars.")
    if v["nominal_thickness"] < 304.0:
        ctx.warn("too_thin", "The manual wants a nominal thickness of at least 12 inch.")
    axial = 1000.0 * v["axial_load"] / (width * thickness + (modular - 1.0) * v["steel_area"])
    allowed = (0.18 * strength + 0.65 * share * 0.4 * v["yield_strength"]) * factor * rise
    offset = 1000.0 * v["moment"] / v["axial_load"]
    pull = 0.0
    if offset <= thickness / 6.0 * (1.0 + 1e-9):
        bending = 6e6 * v["moment"] / (width * thickness**2)
    else:
        _, j, unit = us_cracked(modular * v["tension_steel"] / (width * depth))
        bending = 1e6 * v["moment"] / (unit * width * depth**2)
        pull = 1e6 * v["moment"] / (v["tension_steel"] * j * depth)
    most = us_flexure_stress(strength) * rise
    use = max(axial / allowed + bending / most, pull / (US_STEEL_STRESS * rise))
    if use > 1.0:
        ctx.warn("overloaded", "The column is overloaded.")
    return {
        "utilization": use,
        "axial_stress": axial,
        "allowed_axial_stress": allowed,
        "height_factor": factor,
        "bending_stress": bending,
        "allowed_bending_stress": most,
        "steel_stress": pull,
        "steel_share": share,
        "eccentricity": offset,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry column or pilaster (US manual, 1992)",
        version="1.0.0",
        summary="Reinforced masonry column or pilaster under an axial load and a moment by working stresses: axial stress, bending stress and tension in the bars.",
        keywords=(
            "column",
            "pilaster",
            "axial load",
            "ties",
            "combined stress",
            "砌体柱",
            "壁柱",
            "配筋砌体柱",
            "偏心受压",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param(
                "axial_load",
                "Axial load at the section, with the weight above it.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Moment at the section, from the eccentricity and from wind.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "width",
                "Real width of the section, across the bending.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Real thickness of the section, along the bending.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_thickness",
                "Least nominal dimension.",
                unit="mm",
                symbol="t_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_depth",
                "Compressed face to the centre of the bars in tension.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_area",
                "Area of all upright bars.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_steel",
                "Area of the bars in tension.",
                unit="mm**2",
                symbol="A_st",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height K·h. For a section at the very top or foot leave it out: buckling is then no concern.",
                unit="m",
                symbol="h_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param(
                "yield_strength",
                "Yield strength of the bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=413.685,
                default_reason="Grade 60, 60,000 psi",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=413.7,
            ),
            US_LOADS,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("axial_stress", "Axial stress.", "MPa", "f_a"),
            Output("allowed_axial_stress", "Allowable axial stress.", "MPa", "F_a"),
            Output("height_factor", "Factor for the height.", "1", "R"),
            Output("bending_stress", "Compressive stress from bending.", "MPa", "f_b"),
            Output("allowed_bending_stress", "Allowable compressive stress in bending.", "MPa", "F_b"),
            Output(
                "steel_stress", "Tension in the bars from bending. 0 for a section that does not crack.", "MPa", "f_s"
            ),
            Output("steel_share", "Share of the upright bars in the section.", "1", "p_g"),
            Output("eccentricity", "Moment over axial load.", "mm", "e_v"),
        ),
        formulas=(
            "f_a/F_a + f_b/F_b ≤ 1, f_a = P/(b·t + (n - 1)·A_s)",
            "F_a = (0.18·f_m + 0.65·p_g·0.4·f_y)·R, R = 1 - (h_e/(40·t_n))³",
            "e_v ≤ t/6: f_b = 6·M/(b·t²); else f_b = 2·M/(b·d²·j·k), f_s = M/(A_st·j·d)",
        ),
        assumptions=(
            "The bars are tied, so they help in compression.",
            "If the load leaves the middle sixth, bending works on a cracked section and the axial load does not relieve the bars, as in the example of the manual.",
        ),
        limitations=(
            US_SCOPE,
            "Check the top with the full moment of the eccentricity and mid-height with about half of it and all of the wind moment.",
            "A separate column needs the check about both axes. A pilaster is held by the wall in one direction.",
            "The largest bar in a column is No. 9 in this manual.",
        ),
        sources=(
            tm5809(
                "9-2 to 9-5, equations 9-1 to 9-8, Table 9-1",
                "Limits, axial and bending stresses and their combination.",
            ),
        ),
        related=(
            "mechanical/J-3601",
            "mechanical/J-3602",
            "mechanical/J-1111",
        ),
        formula=_formula,
    )
)
