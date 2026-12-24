"""mechanical/R-8406 — Bending strength in a fire, 500 °C isotherm method (EN 1992-1-2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    ES,
    check_range,
)
from ._fire_en import (
    BAR_PROCESS,
    SCOPE_FIRE,
    en1992_fire,
    steel_in_fire,
)

CALC_ID = "mechanical/R-8406"
# Table B1: least width for a fire resistance in minutes, mm
WIDTH = {"none": 0.0, "R60": 90.0, "R90": 120.0, "R120": 160.0, "R180": 200.0, "R240": 280.0}


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    if f > 50.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only for concrete up to C50/60.",
            hint="EN 1992-1-2, 6.4.2.2, takes a further share off for stronger concrete.",
        )
    b, d, lost, side = v["width"], v["effective_depth"], v["isotherm_depth"], v["exposure"]
    if b < WIDTH[v["fire_resistance"]] * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the method needs a width of at least {WIDTH[v['fire_resistance']]:g} mm for {v['fire_resistance']}.",
            hint="See Table B1 of EN 1992-1-2.",
        )
    wide = b if side == "slab_from_below" else b - 2.0 * lost
    deep = d - lost if side == "pressed_side" else d
    if min(wide, deep) <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no concrete below 500 °C is left.", hint="Check isotherm_depth.")
    factor, _, modulus = steel_in_fire(v["bar_process"], v["bar_temperature"])
    stress = factor * fy
    if stress <= 0.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the bars have no strength left.", hint="Use more cover.")
    block = 0.8 * wide * f
    x = stress * v["steel_area"] / block
    limit = 0.0035 * deep / (0.0035 + stress / (modulus * ES))
    if x > limit:
        ctx.warn(
            "concrete_fails_first",
            "The concrete fails before the bars yield. The strength is taken with the pressed depth at that limit.",
        )
        x = limit
    moment = block * x * (deep - 0.4 * x) / 1e6
    result = {
        "moment_strength": moment,
        "bar_factor": factor,
        "hot_yield_strength": stress,
        "reduced_width": wide,
        "reduced_depth": deep,
        "pressed_depth": x,
        "lever_arm": deep - 0.4 * x,
    }
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / moment
        if v["moment"] > moment * (1.0 + 1e-9):
            ctx.warn(
                "overloaded",
                "The moment in the fire is above the strength. Use more cover, more steel or a wider section.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength in a fire, 500 °C isotherm method (EN 1992-1-2)",
        version="1.0.0",
        summary="Bending strength of a rectangular beam or slab in a fire to EN 1992-1-2, Annex B.1: concrete above 500 °C is left out and the bars keep the strength of their temperature.",
        keywords=(
            "fire resistance",
            "500 °C isotherm",
            "reduced section",
            "beam",
            "slab",
            "bending",
            "EN 1992-1-2",
            "Eurocode 2",
            "抗火",
            "500℃等温线法",
            "剩余截面",
            "火灾受弯承载力",
        ),
        inputs=(
            positive(
                "moment",
                "Design moment in the fire. It is often 0.7 of the design moment at normal temperature (2.4.2).",
                "kN*m",
                "M_Ed",
                False,
            ),
            Param(
                "exposure",
                "tensile_side: fire on both sides and on the pulled face, as at midspan. pressed_side: fire on both sides and on the pressed face, as over a support. slab_from_below: fire only on the pulled face of a slab.",
                kind="choice",
                choices=("tensile_side", "pressed_side", "slab_from_below"),
            ),
            positive("width", "Width of the beam, or of the strip of a slab.", "mm", "b"),
            positive("effective_depth", "Effective depth at normal temperature.", "mm", "d"),
            positive("steel_area", "Area of the bars in tension.", "mm**2", "A_s"),
            not_negative(
                "isotherm_depth",
                "Depth from the hot face to the place with 500 °C, from Annex A or a heat calculation. For a slab with fire on the pulled face it changes nothing.",
                "mm",
                "a_500",
            ),
            Param(
                "bar_temperature",
                "Mean temperature of the bars in tension.",
                unit="degC",
                symbol="θ_s",
                hard_min=20.0,
                hard_max=1200.0,
            ),
            CYLINDER,
            BAR_STRENGTH,
            BAR_PROCESS,
            Param(
                "fire_resistance",
                "Standard fire resistance in minutes, to check the least width of the method.",
                kind="choice",
                choices=("none", "R60", "R90", "R120", "R180", "R240"),
                default="none",
                default_reason="the width is not checked",
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength in the fire.", "kN*m", "M_Rd"),
            Output("utilization", "Moment over the strength.", "percent", "η"),
            Output("bar_factor", "Strength of the hot bars over their strength at 20 °C.", "1", "k_s"),
            Output("hot_yield_strength", "Strength of the hot bars.", "MPa", "f_sd"),
            Output("reduced_width", "Width of the concrete that counts.", "mm", "b_fi"),
            Output("reduced_depth", "Effective depth of the concrete that counts.", "mm", "d_fi"),
            Output("pressed_depth", "Depth of the neutral axis.", "mm", "x"),
            Output("lever_arm", "Lever arm.", "mm", "z"),
        ),
        formulas=(
            "tensile_side: b_fi = b − 2·a_500, d_fi = d",
            "pressed_side: b_fi = b − 2·a_500, d_fi = d − a_500",
            "slab_from_below: b_fi = b, d_fi = d",
            "f_sd = k_s·f_yk, with k_s from Table 3.2a",
            "0.8·x·b_fi·f_ck = A_s·f_sd, x ≤ 0.0035·d_fi/(0.0035 + f_sd/E_sθ)",
            "M_Rd = 0.8·x·b_fi·f_ck·z, z = d_fi − 0.4·x",
            "η = M_Ed/M_Rd",
        ),
        assumptions=(
            "Concrete above 500 °C carries nothing, and cooler concrete keeps its full strength.",
            "Bars outside the reduced section still count, with the strength of their temperature.",
            "The partial factors of concrete and steel are 1.0 in a fire.",
        ),
        limitations=(
            SCOPE_FIRE,
            "For the standard fire, or fires that heat the member in a similar way, and for concrete up to C50/60. Top bars in compression are left out, which is safe.",
            "The depth of the 500 °C line and the temperature of the bars must come from a chart or a heat calculation. This calculation does not find them.",
            "Shear, anchorage and spalling need their own checks.",
        ),
        sources=(
            en1992_fire("B.1, Table B1, Figures B.1 and B.2", "Method."),
            en1992_fire("3.2.3, Table 3.2a", "Strength of hot bars."),
        ),
        related=(
            "mechanical/R-8404",
            "mechanical/R-8405",
            "mechanical/R-2501",
        ),
        formula=_formula,
    )
)
