"""mechanical/T-1101 — allowable stresses of tank shell plate for product and hydrostatic test."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-1101"


def _formula(v, ctx):
    y, u = v["yield_strength"], v["tensile_strength"]
    if u <= y:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength has to be above the yield strength.",
            hint="Check that the two values are not swapped.",
        )
    design, test = min(2.0 * y / 3.0, 2.0 * u / 5.0), min(3.0 * y / 4.0, 3.0 * u / 7.0)
    result = {
        "design_stress": design,
        "test_stress": test,
        "design_yield_limit": 2.0 * y / 3.0,
        "design_tensile_limit": 2.0 * u / 5.0,
        "test_yield_limit": 3.0 * y / 4.0,
        "test_tensile_limit": 3.0 * u / 7.0,
        "test_level_factor": design / test,
    }
    if v["applied_stress"] is not None:
        result["utilization"] = 100.0 * v["applied_stress"] / design
        if v["applied_stress"] > design * (1.0 + 1e-9):
            ctx.warn(
                "overstressed", f"The stress of {v['applied_stress']:g} MPa is above the allowable {design:.4g} MPa."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 allowable shell stress, design and hydrostatic test",
        version="1.0.0",
        summary=(
            "Allowable stresses Sd for the stored product and St for the water test of tank shell plate, from the yield and "
            "tensile strength by the stress basis of API 650."
        ),
        keywords=(
            "API 650 allowable stress",
            "Sd St tank",
            "product design stress",
            "hydrostatic test stress",
            "tank shell plate stress",
            "储罐许用应力",
            "罐壁许用应力",
            "水压试验许用应力",
            "设计应力 Sd",
        ),
        inputs=(
            positive("yield_strength", "Specified minimum yield strength of the plate.", "MPa", "F_y"),
            positive("tensile_strength", "Specified minimum tensile strength of the plate.", "MPa", "F_u"),
            positive("applied_stress", "Stress from the product, to compare with Sd.", "MPa", "σ", required=False),
        ),
        outputs=(
            Output("design_stress", "Allowable stress for the product.", "MPa", "S_d"),
            Output("test_stress", "Allowable stress for the hydrostatic test.", "MPa", "S_t"),
            Output("design_yield_limit", "Two thirds of the yield strength.", "MPa", "S_dy", intermediate=True),
            Output("design_tensile_limit", "Two fifths of the tensile strength.", "MPa", "S_du", intermediate=True),
            Output("test_yield_limit", "Three quarters of the yield strength.", "MPa", "S_ty", intermediate=True),
            Output("test_tensile_limit", "Three sevenths of the tensile strength.", "MPa", "S_tu", intermediate=True),
            Output(
                "test_level_factor",
                "Specific gravity below which the water test governs without corrosion.",
                "1",
                "G_t",
            ),
            Output("utilization", "Applied over allowable product stress.", "percent", "η"),
        ),
        formulas=(
            "S_d = min(S_dy, S_du), S_dy = 2·F_y/3, S_du = 2·F_u/5",
            "S_t = min(S_ty, S_tu), S_ty = 3·F_y/4, S_tu = 3·F_u/7",
            "G_t = S_d/S_t, η = σ/S_d",
        ),
        assumptions=("Carbon steel plate that API 650 lists, at a design temperature of at most 93 °C.",),
        limitations=(
            OTHER_EDITIONS,
            "API 650 rounds the values in its tables and uses a lower tensile strength for some grades; the table of the standard decides.",
            "Warmer tanks, stainless steel and aluminium have their own appendices. Appendix A tanks use 145 MPa with a joint efficiency.",
        ),
        sources=(api650("5.6.2.1 and 5.6.2.2", "Stress basis: fractions of the yield and tensile strength."),),
        related=("mechanical/T-2001", "mechanical/T-2010", "mechanical/V-1102"),
        formula=_formula,
    )
)
