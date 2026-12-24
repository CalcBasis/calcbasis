"""mechanical/R-2206 — Frame column in compression or tension with shear and torsion (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    core,
    crushing,
    gb50010,
    part_steel,
    plastic_torsion,
    stirrup_strength,
    torsion_factor,
    web_factor,
)

CALC_ID = "mechanical/R-2206"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the tie and half a bar.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy, fyv = STEEL[v["steel"]][1], stirrup_strength(v["stirrup_steel"])
    shear, torsion = v["shear"] * 1000.0, v["torsion"] * 1e6
    pressed = v["axial_kind"] == "compression"
    axial = v["force"] * 1000.0
    if pressed:
        axial = min(axial, 0.3 * fc * b * h)
    slope = min(max(v["shear_span_ratio"], 1.0), 3.0)
    plastic = plastic_torsion(b, h)
    ratio = v["steel_ratio"]
    if h0 / b > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the section is deeper than six times its width.",
            hint="6.4.1 covers up to six.",
        )
    limit = web_factor(h0 / b) * crushing(v["concrete"]) * fc
    stress = shear / (b * h0) + torsion / (0.8 * plastic)
    small = max(0.175 * ft + (0.035 if pressed else -0.1) * axial / (b * h), 0.0) * plastic
    ignore = torsion <= small
    share = 0.5 if ignore else torsion_factor(shear, torsion, plastic, b, h0, slope)
    helps = (0.07 if pressed else -0.2) * axial
    concrete = max(((1.0 if ignore else 1.5 - share) * (1.75 / (slope + 1.0) * ft * b * h0 + helps)), 0.0)
    twist = max(share * (0.35 * ft + (0.07 if pressed else -0.2) * axial / (b * h)) * plastic, 0.0)
    area, around = core(h, b, v["core_cover"], CALC_ID)
    ties = max(shear - concrete, 0.0) / (fyv * h0)
    if not pressed and shear > 0.0:
        ties = max(ties, 0.36 * ft * b / fyv)
    leg, along = (0.0, 0.0) if ignore else part_steel(torsion, twist, area, around, ratio, fy, fyv)
    outer = ties / v["legs"] + leg
    bar = math.pi * v["tie_diameter"] ** 2 / 4.0
    result = {
        "outer_leg": 1000.0 * outer,
        "shear_steel": 1000.0 * ties,
        "torsion_leg": 1000.0 * leg,
        "torsion_bars": along,
        "torsion_factor": share,
        "concrete_shear": concrete / 1000.0,
        "concrete_torsion": (small if ignore else twist) / 1e6,
        "small_torsion": small / 1e6,
        "utilization": 100.0 * stress / limit,
        "torsion_ignored": 1.0 if ignore else 0.0,
    }
    if outer > 0.0:
        result["largest_spacing"] = bar / outer
    if stress > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "Shear and torsion together are above the limit of the section (6.4.1). Make the column larger.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Frame column in compression or tension with shear and torsion (GB/T 50010)",
        version="1.0.0",
        summary="Ties and bars along a rectangular frame column that carries an axial force, shear and torsion together, to GB/T 50010, 6.4.14 to 6.4.19.",
        keywords=(
            "column torsion",
            "shear and torsion",
            "axial force and torsion",
            "ties",
            "corner column",
            "框架柱受扭",
            "压弯剪扭",
            "拉弯剪扭",
            "剪扭承载力",
            "柱箍筋",
            "受扭纵筋",
        ),
        inputs=(
            positive("force", "Design axial force that belongs to the shear force and the torsion.", "kN", "N"),
            Param("axial_kind", "compression or tension.", kind="choice", choices=("compression", "tension")),
            not_negative("shear", "Design shear force.", "kN", "V"),
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            positive("width", "Shorter side of the column, across the shear force.", "mm", "b"),
            positive("height", "Side along the shear force.", "mm", "h"),
            positive("effective_depth", "Effective depth along the shear force.", "mm", "h_0"),
            positive(
                "shear_span_ratio",
                "Shear span ratio. For a frame column with the zero moment within the storey it is H_n/(2·h_0). Counted from 1 to 3.",
                "1",
                "λ",
            ),
            Param(
                "core_cover",
                "Distance from the edge to the inner face of the outer tie.",
                unit="mm",
                symbol="c_c",
                default=35.0,
                default_reason="25 mm cover and a 10 mm tie",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
            Param(
                "legs",
                "Number of tie legs along the shear force.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed tie",
                hard_min=2.0,
                hard_max=16.0,
            ),
            Param(
                "steel_ratio",
                "Strength of the torsion bars along the column over that of the torsion ties, 0.6 to 1.7.",
                unit="1",
                symbol="ζ",
                default=1.2,
                default_reason="the usual choice",
                hard_min=0.6,
                hard_max=1.7,
            ),
        ),
        outputs=(
            Output(
                "outer_leg", "Steel needed in one outer leg for each metre, for shear and torsion.", "mm**2/m", "a_1"
            ),
            Output("largest_spacing", "Largest spacing of the ties for this need.", "mm", "s"),
            Output("shear_steel", "Ties for shear for each metre, all legs.", "mm**2/m", "a_sv"),
            Output("torsion_leg", "Ties for torsion for each metre, one outer leg.", "mm**2/m", "a_st1"),
            Output(
                "torsion_bars", "Extra bars along the column for torsion, spread around the section.", "mm**2", "A_stl"
            ),
            Output("torsion_factor", "Factor for the concrete under shear and torsion.", "1", "β_t"),
            Output("concrete_shear", "Shear force that needs no ties.", "kN", "V_c"),
            Output("concrete_torsion", "Torsion that needs no ties.", "kN*m", "T_c"),
            Output("small_torsion", "Torsion up to which it may be left out.", "kN*m", "T_0"),
            Output("utilization", "Stress from shear and torsion over the limit of the section.", "percent", "η"),
            Output("torsion_ignored", "1: the torsion is small and left out. 0: it counts.", "1", "k_0"),
        ),
        formulas=(
            "β_t = 1.5/[1 + 0.2·(λ + 1)·V·W_t/(T·b·h_0)], 0.5 to 1",
            "compression: V_c = (1.5 − β_t)·[1.75/(λ + 1)·f_t·b·h_0 + 0.07·N]",
            "compression: T_c = β_t·(0.35·f_t + 0.07·N/A)·W_t, N ≤ 0.3·f_c·A",
            "tension: −0.2·N in place of 0.07·N in both, V_c ≥ 0, T_c ≥ 0",
            "a_sv = (V − V_c)/(f_yv·h_0), in tension at least 0.36·f_t·b/f_yv",
            "a_st1 = (T − T_c)/(1.2·√ζ·f_yv·A_cor), A_stl = ζ·f_yv·a_st1·u_cor/f_y",
            "a_1 = a_sv/n + a_st1, s = π·d_v²/(4·a_1)",
            "T_0 = (0.175·f_t + 0.035·N/A)·W_t, in tension (0.175·f_t − 0.1·N/A)·W_t",
            "T ≤ T_0: torsion left out, V_c without the factor (1.5 − β_t)",
            "W_t = b²·(3·h − b)/6, η = [V/(b·h_0) + T/(0.8·W_t)]/(0.25·β_c·f_c)",
        ),
        assumptions=("The outer tie carries the torsion around the core A_cor with the perimeter u_cor.",),
        limitations=(
            SCOPE,
            "Without an earthquake. The bars for axial force and bending come on top of the torsion bars.",
            "The least ties of 6.3.14 for tension are used here with torsion too. This is on the safe side.",
            "Least ties and bars and their spacing follow the rules for columns (9.3).",
            "For h_0/b above 4 the 0.25 of the limit falls in a line to 0.20 at 6.",
        ),
        sources=(
            gb50010("6.4.14 to 6.4.19", "Columns with axial force, shear and torsion."),
            gb50010("6.3.12 and 6.3.14", "Shear of columns."),
            gb50010("6.4.1, 6.4.4 and 6.4.8", "Limit of the section, core and factor of the concrete."),
        ),
        related=(
            "mechanical/R-2204",
            "mechanical/R-2202",
            "mechanical/R-2205",
        ),
        formula=_formula,
    )
)
