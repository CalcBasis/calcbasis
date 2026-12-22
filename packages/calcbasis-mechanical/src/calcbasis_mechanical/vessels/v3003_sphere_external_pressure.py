"""mechanical/V-3003 — allowable external pressure of a spherical shell (ASME VIII-1 UG-28(d))."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-3003"

UG28D = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-28(d): spherical shells under "
    "external pressure",
    license_status="method_cited",
    note="The rule: factor A = 0.125/(R_o/t); with A enter the external pressure chart of the material "
    "(Section II, Part D) for factor B; the allowable pressure is P_a = B/(R_o/t). Where A falls to the left "
    "of the material line (elastic range) P_a = 0.0625·E/(R_o/t)², which is the same thing with B = A·E/2. "
    "The code text was not read; the rule is restated from memory. A published sample calculation by Pressure "
    "Vessel Engineering (external pressure calculations, 2011) uses A = 0.125/(R_o/t) and P_a = B/(R_o/t) for "
    "heads and is reproduced in the verification cases. The material chart is not included here: B is an "
    "input, and without it the elastic formula is used and a note says so.",
)

CLASSICAL = Source(
    title="Classical buckling pressure of a complete sphere (Zoelly 1915; Timoshenko and Gere, Theory of "
    "Elastic Stability)",
    license_status="public_domain_theory",
    note="p_cr = 2·E·(t/R)²/√(3·(1 − ν²)), about 1.21·E·(t/R)² for steel. Real shells buckle far below it; the "
    "code's elastic rule is about 1/19 of it. Given for comparison only; formula from memory.",
)


def evaluate(radius: float, t: float, e_mod: float, factor_b: float | None, ctx, what: str) -> dict:
    """Shared with the head calculation (V-3101): radius and t in mm, E and B in MPa."""
    if t >= radius:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than the outside radius ({radius:g} mm): no such {what} "
            "exists. No result is returned.",
            hint="Check the units, and whether a diameter was given as the radius.",
        )
    ratio = radius / t
    factor_a = 0.125 / ratio
    elastic = 0.0625 * e_mod / ratio**2
    out = {"factor_a": factor_a, "radius_thickness_ratio": ratio, "elastic_pressure": elastic}
    if factor_b is None:
        out["allowable_external_pressure"] = elastic
        ctx.warn(
            "elastic_range_assumed",
            f"No factor B was given, so the elastic formula is used. It is valid only where A = {factor_a:.3g} "
            f"lies on the straight (elastic) part of the material chart; otherwise read B for the {what} and "
            "give it as an input.",
        )
    else:
        out["allowable_external_pressure"] = factor_b / ratio
        if factor_b > factor_a * e_mod / 2.0 * (1.0 + 1.0e-6):
            ctx.warn(
                "factor_b_above_elastic_line",
                f"B = {factor_b:.1f} MPa is above A·E/2 = {factor_a * e_mod / 2.0:.1f} MPa, the elastic line "
                "that bounds every material chart: check the chart reading or the modulus.",
            )
    return out


def _formula(v, ctx):
    radius, t = v["outside_radius"], v["thickness"]
    out = evaluate(radius, t, v["elastic_modulus"], v["factor_b"], ctx, "sphere")
    classical = (
        2.0 * v["elastic_modulus"] * (t / (radius - t / 2.0)) ** 2 / math.sqrt(3.0 * (1.0 - v["poisson_ratio"] ** 2))
    )
    out["classical_buckling_pressure"] = classical
    out["margin_on_classical"] = classical / out["allowable_external_pressure"]
    return out


E_MOD = Param(
    "elastic_modulus",
    "Modulus of elasticity at the design temperature.",
    unit="MPa",
    symbol="E",
    hard_min=1000.0,
    hard_max=500000.0,
)
FACTOR_B = Param(
    "factor_b",
    "Factor B read from the external pressure chart of the material at A and the design temperature "
    "(optional; without it the elastic formula is used).",
    unit="MPa",
    symbol="B",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
THICKNESS = Param(
    "thickness",
    "Minimum thickness, less corrosion allowance.",
    unit="mm",
    symbol="t",
    hard_min=0.0,
    hard_min_exclusive=True,
)

register(
    Calculation(
        id=CALC_ID,
        name="Spherical shell under external pressure (ASME VIII-1 UG-28(d))",
        version="1.1.0",
        summary=(
            "Factor A and the allowable external pressure of a spherical shell or hemispherical head by the "
            "ASME VIII-1 rule, from the chart factor B or, in the elastic range, from 0.0625·E/(R_o/t)², with "
            "the classical buckling pressure for comparison."
        ),
        keywords=(
            "external pressure",
            "spherical shell",
            "UG-28",
            "factor A",
            "factor B",
            "vacuum",
            "外压球壳",
            "许用外压",
            "系数A",
            "系数B",
            "真空",
        ),
        inputs=(
            Param(
                "outside_radius",
                "Outside radius of the sphere in the corroded condition.",
                unit="mm",
                symbol="R_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            THICKNESS,
            E_MOD,
            FACTOR_B,
            Param(
                "poisson_ratio",
                "Poisson's ratio, for the classical pressure only.",
                unit="1",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
        ),
        outputs=(
            Output("allowable_external_pressure", "Maximum allowable external pressure.", "MPa", "P_a"),
            Output("factor_a", "Factor A for the material chart.", "1", "A"),
            Output(
                "elastic_pressure", "0.0625·E/(R_o/t)², the elastic-range value.", "MPa", "P_a,e", intermediate=True
            ),
            Output("classical_buckling_pressure", "Theoretical buckling pressure of a perfect sphere.", "MPa", "p_cr"),
            Output("margin_on_classical", "Classical pressure over the allowable.", "1", "p_cr/P_a", intermediate=True),
            Output("radius_thickness_ratio", "R_o/t.", "1", "R_o/t", intermediate=True),
        ),
        formulas=(
            "A = 0.125/(R_o/t)",
            "P_a = B/(R_o/t), B from the material chart at A",
            "P_a = 0.0625·E/(R_o/t)² in the elastic range",
            "p_cr = 2·E·(t/R)²/√(3·(1 − ν²)), R the mean radius",
        ),
        assumptions=("Complete sphere or hemispherical head within the code's out-of-roundness tolerance.",),
        limitations=(
            "The material charts of Section II, Part D are not included; B is an input.",
            "Local loads, supports and openings are separate checks.",
        ),
        sources=(UG28D, CLASSICAL),
        related=("mechanical/V-3101", "mechanical/V-3013", "mechanical/V-3014", "mechanical/V-2003"),
        formula=_formula,
    )
)
