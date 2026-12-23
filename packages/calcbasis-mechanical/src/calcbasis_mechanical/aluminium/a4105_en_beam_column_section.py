"""mechanical/A-4105 — place to check in aluminium beam-columns with unequal end moments (EN 1999-1-1)."""

from __future__ import annotations

from math import acos, pi, sin

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, EPS, bad, en1999, load, need, positive

CALC_ID = "mechanical/A-4105"


def _formula(v, ctx):
    chi, length = v["reduction_factor"], v["length"]
    out = {}
    if v["section_place"] is not None:
        place = v["section_place"]
        if place > length * (1.0 + EPS):
            raise bad(
                "The section lies outside the buckling length.",
                "Measure from a pinned end or a point of contraflexure.",
            )
    else:
        big, small = need(v, "larger_moment", "The place of the section"), v["smaller_moment"]
        full, force = (
            need(v, "moment_resistance", "The place of the section"),
            need(v, "force", "The place of the section"),
        )
        axial = need(v, "axial_resistance", "The place of the section")
        if abs(small) > big * (1.0 + EPS):
            raise bad("The smaller end moment is above the larger one.", "Swap the two moments.")
        if force <= 0.0:
            raise bad("The rule needs a compression force.", "Without it check the end with the larger moment.")
        steep = (big - small) / full * axial / force
        slack = pi * (1.0 / chi - 1.0)
        place = 0.0 if steep >= slack else acos(steep / slack) / pi * length
        out["section_moment"] = big - (big - small) * place / length
        if place == 0.0:
            ctx.warn(
                "end_governs", "The end with the larger moment governs: check the resistance of the section there."
            )
    wave = sin(pi * place / length)
    out |= {"section_distance": place, "column_factor": 1.0 / (chi + (1.0 - chi) * wave)}
    out["effective_reduction"] = chi * out["column_factor"]
    if v["lateral_factor"] is not None:
        side = v["lateral_factor"]
        out["lateral_section_factor"] = 1.0 / (side + (1.0 - side) * wave)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Governing section of aluminium beam-columns with unequal end moments (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Place along an aluminium beam-column where bending and buckling together are worst, and the "
            "factors for that section, by Eurocode 9."
        ),
        keywords=(
            "unequal end moments aluminium beam-column",
            "omega x design section factor aluminum",
            "studied section xs EN 1999 6.3.3.5",
            "铝合金 压弯 端弯矩不等 控制截面",
            "欧标 铝合金 ωx 系数",
        ),
        inputs=(
            positive(
                "reduction_factor",
                "Reduction factor for buckling in the plane of the moment (A-2202).",
                "1",
                "χ",
                hard_max=1.0,
            ),
            positive(
                "lateral_factor",
                "Reduction factor for sideways buckling (A-3102).",
                "1",
                "χ_LT",
                hard_max=1.0,
                required=False,
            ),
            positive("length", "Buckling length; the length of a member with pinned ends.", "mm", "l_c"),
            load(
                "section_place",
                (
                    "Distance of a section of your choice from a pinned end or point of contraflexure. Use it for "
                    "loads across the member."
                ),
                "mm",
                "x",
                required=False,
            ),
            positive("larger_moment", "Larger design end moment.", "kN*m", "M_1", required=False),
            Param(
                "smaller_moment",
                "Smaller design end moment; negative if it bends the other way.",
                unit="kN*m",
                symbol="M_2",
                default=0.0,
                default_reason="Moment at one end only.",
            ),
            positive("moment_resistance", "Bending resistance of the section.", "kN*m", "M_Rd", required=False),
            load("force", "Design compression force.", "kN", "N_Ed", required=False),
            positive(
                "axial_resistance", "Axial resistance of the section without buckling.", "kN", "N_Rd", required=False
            ),
        ),
        outputs=(
            Output(
                "section_distance",
                "Distance of the section from the end with the larger moment, or your own place.",
                "mm",
                "x_s",
            ),
            Output("column_factor", "Factor for buckling at this section.", "1", "ω_x"),
            Output("effective_reduction", "Product of factor and reduction factor.", "1", "χ·ω_x"),
            Output("lateral_section_factor", "Factor for sideways buckling at this section.", "1", "ω_xLT"),
            Output("section_moment", "Moment at the section.", "kN*m", "M_x"),
        ),
        formulas=(
            "cos(π·x_s/l_c) = (M_1 − M_2)/M_Rd·N_Rd/N_Ed/(π·(1/χ − 1)), x_s ≥ 0",
            "ω_x = 1/(χ + (1 − χ)·sin(π·x_s/l_c))",
            "ω_xLT = 1/(χ_LT + (1 − χ_LT)·sin(π·x_s/l_c))",
            "M_x = M_1 − (M_1 − M_2)·x_s/l_c",
        ),
        assumptions=(
            ("End moments: both ends are pinned, so that the moment runs straight over the buckling length."),
        ),
        limitations=(
            EN_NOTE,
            "Use the factors and the moment at this section in A-4103 and A-4104.",
            "With loads across the member check several places and take the worst.",
            "Frames free to sway need moments by second-order theory.",
        ),
        sources=(en1999("6.3.3.5", "Unequal end moments and transverse loads."),),
        related=(
            "mechanical/A-4103",
            "mechanical/A-4104",
            "mechanical/A-2202",
        ),
        formula=_formula,
    )
)
