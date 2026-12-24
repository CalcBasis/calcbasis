"""mechanical/R-4504 — Second-order moment of a column by nominal curvature (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CYLINDER,
    ES,
    SCOPE_EN,
    check_range,
    column_shape,
    en1992,
    end_moments,
)

CALC_ID = "mechanical/R-4504"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    area, inertia = column_shape(v, CALC_ID)
    d = v["effective_depth"]
    if not v["height"] / 2.0 < d < v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must lie between half of height and height.",
            hint="For bars all around the section it is h/2 plus the radius of gyration of the bars.",
        )
    base, middle = end_moments(v, CALC_ID)
    force = v["axial_force"]
    shift = v["effective_length"] * 2.5 if v["imperfection"] is None else v["imperfection"]
    first = middle + force * shift / 1e3
    slender = v["effective_length"] * 1e3 / math.sqrt(inertia / area)
    design_strength = v["long_term_factor"] * f / 1.5
    steel = fy / 1.15
    use = force * 1e3 / (area * design_strength)
    omega = v["steel_area"] * steel / (area * design_strength)
    most = 1.0 + omega
    if use >= most:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force alone is above the strength of the section.",
            hint="Use a larger section, stronger concrete or more steel.",
        )
    axial = min((most - use) / (most - 0.4), 1.0)
    beta = 0.35 + f / 200.0 - slender / 150.0
    creep = max(1.0 + beta * v["creep_ratio"], 1.0)
    curvature = axial * creep * steel / ES / (0.45 * d)
    bend = curvature * (v["effective_length"] * 1e3) ** 2 / v["curvature_shape"]
    second = force * bend / 1e3
    total = first + second
    least = force * max(v["height"] / 30.0, 20.0) / 1e3
    design = max(total, base + force * shift / 1e3, least)
    if design > total * (1.0 + 1e-9):
        ctx.warn(
            "end_or_least_moment",
            "The moment at the end of the column, or the one from the least eccentricity, is larger than the one in the middle.",
        )
    return {
        "design_moment": design,
        "middle_moment": total,
        "first_moment": first,
        "second_moment": second,
        "deflection": bend,
        "curvature": curvature * 1e3,
        "axial_factor": axial,
        "creep_factor": creep,
        "slenderness": slender,
        "relative_force": use,
        "steel_strength_ratio": omega,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Second-order moment of a column by nominal curvature (EN 1992-1-1)",
        version="1.0.0",
        summary="Design moment of a slender column from the largest curvature that its section can take, to EN 1992-1-1, 5.8.8.",
        keywords=(
            "nominal curvature",
            "second order moment",
            "deflection of a column",
            "slender column",
            "creep factor",
            "EN 1992",
            "Eurocode 2",
            "名义曲率法",
            "二阶弯矩",
            "附加挠度",
            "欧标细长柱",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive(
                "effective_depth",
                "Depth from the pressed edge to the bars in tension. For bars all around, h/2 plus the radius of gyration of the bars.",
                "mm",
                "d",
            ),
            positive("effective_length", "Effective length of the column, see mechanical/R-4501.", "m", "l_0"),
            positive("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            positive(
                "large_moment",
                "Larger one of the two end moments of the first-order analysis, always positive.",
                "kN*m",
                "M_02",
            ),
            Param(
                "small_moment",
                "Other end moment. Positive if it pulls on the same side of the column, negative if on the other side. Use the same value as large_moment for a moment that does not change, or for a column with a load between its ends.",
                unit="kN*m",
                symbol="M_01",
            ),
            not_negative(
                "imperfection",
                "Extra eccentricity for geometric imperfections. Without it, l_0/400 counts.",
                "mm",
                "e_i",
                False,
            ),
            CYLINDER,
            BAR_STRENGTH,
            positive("steel_area", "Area of all long bars.", "mm**2", "A_s"),
            zero(
                "creep_ratio",
                "Effective creep ratio: the creep coefficient times the moment from lasting loads over the design moment.",
                "1",
                "φ_ef",
                "creep does not count",
            ),
            Param(
                "curvature_shape",
                "Shape of the curvature: 10 in most cases, 8 if the first-order moment is constant.",
                unit="1",
                symbol="c",
                default=10.0,
                default_reason="the value for a constant section (5.8.8.2)",
                hard_min=8.0,
                hard_max=12.0,
            ),
            ALPHA_CC,
        ),
        outputs=(
            Output("design_moment", "Moment to design the section for.", "kN*m", "M_Ed"),
            Output(
                "middle_moment", "Moment in the middle part of the column, with the second-order part.", "kN*m", "M_m"
            ),
            Output("first_moment", "First-order moment there, with imperfections.", "kN*m", "M_0Ed"),
            Output("second_moment", "Second-order moment.", "kN*m", "M_2"),
            Output("deflection", "Deflection that gives this moment.", "mm", "e_2"),
            Output("curvature", "Curvature of the section.", "1/m", "κ"),
            Output("axial_factor", "Factor for the axial force.", "1", "K_r"),
            Output("creep_factor", "Factor for creep.", "1", "K_φ"),
            Output("slenderness", "Slenderness of the column.", "1", "λ"),
            Output("relative_force", "Axial force over the strength of the concrete section.", "1", "n"),
            Output("steel_strength_ratio", "Strength of the bars over the strength of the concrete section.", "1", "ω"),
        ),
        formulas=(
            "M_m = M_0Ed + M_2, M_2 = N_Ed·e_2",
            "M_0Ed = max(0.6·M_02 + 0.4·M_01, 0.4·M_02) + N_Ed·e_i",
            "e_2 = κ·l_0²/c",
            "κ = K_r·K_φ·ε_yd/(0.45·d), ε_yd = f_yd/E_s, f_yd = f_yk/1.15, E_s = 200000 MPa",
            "K_r = min[(1 + ω − n)/(1 + ω − 0.4), 1]",
            "ω = A_s·f_yd/(A_c·f_cd), n = N_Ed/(A_c·f_cd), f_cd = α_cc·f_ck/1.5",
            "K_φ = max(1 + β·φ_ef, 1), β = 0.35 + f_ck/200 − λ/150",
            "λ = l_0/√(I_c/A_c)",
            "M_Ed = max[M_m, M_02 + N_Ed·e_i, N_Ed·max(h/30, 20 mm)]",
        ),
        assumptions=(
            "The section, its bars and the axial force are the same over the length, and the bars are symmetric.",
            "The bars yield on both faces in the worst case, and K_r lowers the curvature when the axial force is high.",
        ),
        limitations=(
            SCOPE_EN,
            "This method is for single columns with a known effective length. For whole frames use mechanical/R-4503 or a full second-order analysis.",
            "The amount of steel is an input, so the design needs one or two rounds.",
            "For a column that can sway, take the first-order moment at the end as constant.",
            "The section itself must then carry M_Ed with N_Ed, see mechanical/R-4506.",
        ),
        sources=(
            en1992("5.8.8", "Method based on nominal curvature."),
            en1992("5.2 (7)", "Eccentricity for imperfections."),
        ),
        related=(
            "mechanical/R-4501",
            "mechanical/R-4503",
            "mechanical/R-4506",
            "mechanical/R-1101",
        ),
        formula=_formula,
    )
)
