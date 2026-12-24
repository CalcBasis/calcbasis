"""mechanical/R-4503 — Second-order moment of a column by nominal stiffness (EN 1992-1-1)."""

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
    en_modulus,
    end_moments,
)

CALC_ID = "mechanical/R-4503"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    area, inertia = column_shape(v, CALC_ID)
    if v["steel_radius"] >= v["height"] / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_radius must be below half of height.",
            hint="For bars at two faces it is h/2 minus the distance of the bars from the edge.",
        )
    base, middle = end_moments(v, CALC_ID)
    force = v["axial_force"]
    shift = v["effective_length"] * 2.5 if v["imperfection"] is None else v["imperfection"]
    first = middle + force * shift / 1e3
    slender = v["effective_length"] * 1e3 / math.sqrt(inertia / area)
    use = force * 1e3 / (area * v["long_term_factor"] * f / 1.5)
    ratio = v["steel_area"] / area
    needed = 0.002 if v["method"] == "detailed" else 0.01
    if ratio < needed * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel is {100.0 * ratio:.3g} % of the section, and this method needs {100.0 * needed:g} %.",
            hint="Use more steel, or the detailed method from 0.2 %.",
        )
    if v["method"] == "detailed":
        size, load = math.sqrt(f / 20.0), min(use * slender / 170.0, 0.20)
        concrete, steel = size * load / (1.0 + v["creep_ratio"]), 1.0
    else:
        concrete, steel = 0.3 / (1.0 + 0.5 * v["creep_ratio"]), 0.0
    stiffness = concrete * en_modulus(f) / 1.2 * inertia + steel * ES * v["steel_area"] * v["steel_radius"] ** 2
    buckling = math.pi**2 * stiffness / (v["effective_length"] * 1e3) ** 2 / 1e3
    if force >= buckling:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is not below the buckling load of {buckling:.4g} kN.",
            hint="Use a larger section, more steel or a shorter effective length.",
        )
    beta = math.pi**2 / v["moment_shape"]
    enlarge = 1.0 + beta / (buckling / force - 1.0)
    total = enlarge * first
    least = force * max(v["height"] / 30.0, 20.0) / 1e3
    design = max(total, base + force * shift / 1e3, least)
    if design > total * (1.0 + 1e-9):
        ctx.warn(
            "end_or_least_moment",
            "The moment at the end of the column, or the one from the least eccentricity, is larger than the one in the middle.",
        )
    if enlarge > 2.0:
        ctx.warn(
            "large_second_order",
            "The moment more than doubles. Small changes of the stiffness then change the result a lot, so use a stiffer column.",
        )
    return {
        "design_moment": design,
        "middle_moment": total,
        "first_moment": first,
        "second_moment": total - first,
        "enlargement": enlarge,
        "buckling_load": buckling,
        "stiffness": stiffness / 1e9,
        "concrete_factor_used": concrete,
        "slenderness": slender,
        "relative_force": use,
        "steel_ratio": 100.0 * ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Second-order moment of a column by nominal stiffness (EN 1992-1-1)",
        version="1.0.0",
        summary="Design moment of a slender column by enlarging the first-order moment with the buckling load from a reduced stiffness, to EN 1992-1-1, 5.8.7.",
        keywords=(
            "nominal stiffness",
            "moment magnification",
            "second order moment",
            "buckling load",
            "slender column",
            "EN 1992",
            "Eurocode 2",
            "名义刚度法",
            "二阶弯矩",
            "弯矩增大",
            "欧标细长柱",
        ),
        inputs=(
            *COLUMN_SHAPE,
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
            positive(
                "steel_radius",
                "Radius of gyration of all long bars about the middle of the section. For bars at two faces it is h/2 minus the distance of the bars from the edge.",
                "mm",
                "i_s",
            ),
            zero(
                "creep_ratio",
                "Effective creep ratio: the creep coefficient times the moment from lasting loads over the design moment.",
                "1",
                "φ_ef",
                "creep does not count",
            ),
            Param(
                "method",
                "detailed counts the bars and the axial force. simple is for a first guess and needs 1 % steel.",
                kind="choice",
                choices=("detailed", "simple"),
                default="detailed",
                default_reason="the more exact way",
            ),
            Param(
                "moment_shape",
                "Shape of the first-order moment: 8 for a constant one, 9.6 for a parabola, 12 for a triangle with its peak in the middle.",
                unit="1",
                symbol="c_0",
                default=8.0,
                default_reason="constant moment, also for end moments that differ (5.8.7.3)",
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
            Output("second_moment", "Second-order part.", "kN*m", "M_2"),
            Output("enlargement", "Factor on the first-order moment.", "1", "k_M"),
            Output("buckling_load", "Buckling load for the nominal stiffness.", "kN", "N_B"),
            Output("stiffness", "Nominal stiffness.", "kN*m**2", "EI"),
            Output("concrete_factor_used", "Factor on the stiffness of the concrete.", "1", "K_c"),
            Output("slenderness", "Slenderness of the column.", "1", "λ"),
            Output("relative_force", "Axial force over the strength of the concrete section.", "1", "n"),
            Output("steel_ratio", "Long bars over the section.", "percent", "ρ"),
        ),
        formulas=(
            "M_m = k_M·M_0Ed, k_M = 1 + β/(N_B/N_Ed − 1), β = π²/c_0",
            "M_0Ed = max(0.6·M_02 + 0.4·M_01, 0.4·M_02) + N_Ed·e_i",
            "N_B = π²·EI/l_0²",
            "EI = K_c·E_cd·I_c + K_s·E_s·A_s·i_s², E_cd = E_cm/1.2",
            "detailed: K_c = k_1·k_2/(1 + φ_ef), K_s = 1, for ρ ≥ 0.2 %",
            "k_1 = √(f_ck/20), k_2 = min(n·λ/170, 0.20)",
            "simple: K_c = 0.3/(1 + 0.5·φ_ef), K_s = 0, for ρ ≥ 1 %",
            "n = N_Ed/(A_c·f_cd), f_cd = α_cc·f_ck/1.5, λ = l_0/√(I_c/A_c)",
            "E_cm = 22000·[(f_ck + 8)/10]^0.3 MPa, E_s = 200000 MPa",
            "M_Ed = max[M_m, M_02 + N_Ed·e_i, N_Ed·max(h/30, 20 mm)], M_2 = M_m − M_0Ed, ρ = A_s/A_c",
        ),
        assumptions=(
            "The column has the same section and the same axial force over its length.",
            "The moment in the middle uses one equal moment in place of two different end moments.",
        ),
        limitations=(
            SCOPE_EN,
            "The effective length and the effective creep ratio are inputs. They change the result a lot.",
            "For a column that can sway, both end moments also grow. Then take the first-order moment at the end as constant.",
            "The section itself must then carry M_Ed with N_Ed, see mechanical/R-4506.",
        ),
        sources=(
            en1992("5.8.7", "Method based on nominal stiffness."),
            en1992("5.8.8.2 (2)", "Equal first-order moment."),
            en1992("5.8.6 (3)", "Design value of the modulus."),
        ),
        related=(
            "mechanical/R-4501",
            "mechanical/R-4504",
            "mechanical/R-4506",
            "mechanical/R-1101",
        ),
        formula=_formula,
    )
)
