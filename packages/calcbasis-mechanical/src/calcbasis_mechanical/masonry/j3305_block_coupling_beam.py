"""mechanical/J-3305 — coupling beam of reinforced blocks: bending and shear (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BAR_GRADES, GROUTED_STRENGTH, SCOPE, gb50003, scope_error, wrong

CALC_ID = "mechanical/J-3305"


def _formula(v, ctx):
    thick, strength, deep = v["width"], v["strength"], v["depth"] - v["bar_distance"]
    if deep <= 0.0:
        raise wrong(CALC_ID, "bar_distance is larger than the beam.", "Check depth and bar_distance.")
    fy, limit = BAR_GRADES[v["grade"]]
    depth = fy * v["bar_area"] / (strength * thick)
    if depth > limit * deep * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the bars need {depth:.4g} mm of masonry in compression, more than {limit * deep:.4g} mm.",
            "Use fewer bars or a deeper beam: the masonry would fail before the bars yield.",
        )
    shear = 0.2 * strength**0.55
    masonry = 0.8 * shear * thick * deep / 1000.0
    stirrups = v["stirrup_strength"] * v["stirrup_area"] / v["stirrup_spacing"] * deep / 1000.0
    most = 0.25 * strength * thick * deep / 1000.0
    moment = fy * v["bar_area"] * (deep - depth / 2.0) / 1e6
    out = {
        "utilization": max(v["shear_force"] / min(masonry + stirrups, most), v["moment"] / moment),
        "shear_capacity": masonry + stirrups,
        "section_limit": most,
        "moment_capacity": moment,
        "compression_depth": depth,
        "masonry_part": masonry,
        "stirrup_part": stirrups,
        "shear_strength": shear,
    }
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam carries less than the design forces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coupling beam of reinforced blocks: bending and shear (GB 50003)",
        version="1.0.0",
        summary="Moment and shear force that a coupling beam of reinforced grouted blocks between two shear walls carries.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "coupling beam",
            "bending",
            "shear",
            "stirrups",
            "连梁",
            "受弯承载力",
            "受剪承载力",
            "箍筋",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param("shear_force", "Design shear force.", unit="kN", symbol="V_b", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Design moment.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "width",
                "Width of the beam, the thickness of the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth of the beam.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bar_distance",
                "Distance from the middle of the bars to the edge in tension.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=70.0,
                default_reason="one layer of bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param(
                "grade",
                "Grade of the bars along the beam.",
                kind="choice",
                choices=("HPB300", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="usual grade",
            ),
            Param(
                "bar_area",
                "Area of the bars in tension.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stirrup_area", "Area of all legs of one stirrup.", unit="mm**2", symbol="A_sv", hard_min=0.0),
            Param(
                "stirrup_spacing",
                "Distance of the stirrups along the beam.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stirrup_strength",
                "Design strength of the stirrups.",
                unit="MPa",
                symbol="f_yv",
                required=False,
                default=270.0,
                default_reason="HPB300 stirrups",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the utilizations. Safe up to 1.", "1", "u"),
            Output("shear_capacity", "Shear force that masonry and stirrups carry.", "kN", "V_u"),
            Output("section_limit", "Largest shear force for this section, however many stirrups it has.", "kN", "V_m"),
            Output("moment_capacity", "Moment that the beam carries.", "kN*m", "M_u"),
            Output("compression_depth", "Depth of the masonry in compression.", "mm", "x"),
            Output("masonry_part", "Part of the masonry in the shear.", "kN", "V_g"),
            Output("stirrup_part", "Part of the stirrups.", "kN", "V_s"),
            Output("shear_strength", "Design shear strength of the grouted masonry.", "MPa", "f_vg"),
        ),
        formulas=(
            "V_b ≤ V_m = 0.25·f_g·b·h_0",
            "V_b ≤ V_u = 0.8·f_vg·b·h_0 + f_yv·A_sv/s·h_0",
            "f_vg = 0.2·f_g^0.55, h_0 = h - a_s",
            "M ≤ M_u = f_y·A_s·(h_0 - x/2), x = f_y·A_s/(f_g·b) ≤ ξ_b·h_0",
        ),
        assumptions=(
            "The whole beam is grouted.",
            "Bars in the pressed part of the beam are left out.",
        ),
        limitations=(
            SCOPE,
            "For bending the code points to the rules of GB 50010 with the strength of the grouted masonry; the limit depths are those of 9.2.4.",
            "Beams of ordinary concrete between block walls follow GB 50010.",
            "In earthquakes a block beam is allowed only up to a span of 2.5 times its depth (10.5.6), with reduced capacities.",
            "Least bars and stirrups (9.4.12) are not checked.",
        ),
        sources=(gb50003("3.2.2, 9.2.4, 9.3.2", "Equations 3.2.2, 9.3.2-1 and 9.3.2-2, and the note on bending."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3302",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
