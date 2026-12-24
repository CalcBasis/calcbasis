"""mechanical/K-8204 — stress from strain gauges on a crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-8204"

PLANE = Source(
    title="Hooke's law for plane stress and the strain circle",
    license_status="own_derivation",
    note="Strains in three directions turned into principal strains and stresses, derived for this page.",
)


def _formula(v, ctx):
    modulus, cross = v["elastic_modulus"] * 0.001, v["poisson"]  # MPa for a strain of 1e-6
    first, second, third = v["first_strain"], v["second_strain"], v["third_strain"]
    result = {}
    if v["gauge"] == "single":
        one, two = modulus * first, 0.0
    else:
        if second is None or third is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rosette needs three strains.",
                hint="Give second_strain and third_strain, or choose a single gauge.",
            )
        if v["gauge"] == "rosette_45":
            mean, along, shear = (first + third) / 2.0, (first - third) / 2.0, second - (first + third) / 2.0
        else:
            mean = (first + second + third) / 3.0
            along, shear = first - mean, (second - third) / math.sqrt(3.0)
        radius = math.hypot(along, shear)
        high, low = mean + radius, mean - radius
        plane = modulus / (1.0 - cross**2)
        one, two = plane * (high + cross * low), plane * (low + cross * high)
        result = {
            "largest_strain": high,
            "least_strain": low,
            "direction": math.degrees(0.5 * math.atan2(shear, along)) if radius > 0.0 else 0.0,
            "shear_stress": (one - two) / 2.0,
        }
    result["first_stress"] = one
    result["second_stress"] = two
    result["equivalent_stress"] = math.sqrt(one**2 - one * two + two**2)
    whole = abs(one + v["dead_stress"]) if v["gauge"] == "single" else result["equivalent_stress"]
    if v["gauge"] == "single":
        result["total_stress"] = whole
    elif v["dead_stress"] != 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a stress that was there before can only be added for a single gauge.",
            hint="Add the strains from the dead load to the three measured strains.",
        )
    if v["yield_strength"] is not None and whole > 0.0:
        result["strength_margin"] = v["yield_strength"] / whole
        if v["safety"] is not None and result["strength_margin"] < v["safety"]:
            ctx.warn("too_little_safety", "The margin against yielding is below the asked value.")
    if v["yield_strength"] is not None and whole > v["yield_strength"]:
        ctx.warn("above_yield", "The steel yields here, so Hooke's law no longer gives the true stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stress from strain gauges in a crane load test",
        version="1.0.0",
        summary="Principal strains, their direction, principal stresses, equivalent stress and margin against yielding from a single strain gauge or a rosette of three gauges.",
        keywords=(
            "strain gauge rosette principal stress",
            "crane load test strain measurement",
            "rosette 0 45 90 von Mises",
            "应变片 应变花 主应力",
            "起重机 应力测试 应变",
            "三向应变花 45度 60度",
        ),
        inputs=(
            Param(
                "gauge",
                "One gauge along the stress (single), gauges at 0°, 45° and 90° (rosette_45), or at 0°, 60° and 120° (rosette_60).",
                kind="choice",
                choices=("single", "rosette_45", "rosette_60"),
            ),
            Param("first_strain", "Strain of the gauge at 0°.", unit="um/m", symbol="ε_a"),
            Param("second_strain", "Strain of the gauge at 45° or 60°.", unit="um/m", symbol="ε_b", required=False),
            Param("third_strain", "Strain of the gauge at 90° or 120°.", unit="um/m", symbol="ε_c", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            Param(
                "poisson",
                "Poisson ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "dead_stress",
                "Stress at this place before the gauges were set to zero, for a single gauge.",
                unit="MPa",
                symbol="σ_0",
                default=0.0,
                default_reason="gauges set to zero without load",
            ),
            positive("yield_strength", "Yield strength.", "MPa", "R_e", required=False),
            positive("safety", "Margin that you ask for.", None, "n", required=False),
        ),
        outputs=(
            Output("largest_strain", "Largest strain.", "um/m", "ε_1"),
            Output("least_strain", "Least strain.", "um/m", "ε_2"),
            Output(
                "direction",
                "Direction of the largest strain, from the gauge at 0° toward the second gauge.",
                "deg",
                "θ",
            ),
            Output("first_stress", "Stress in this direction, or along a single gauge.", "MPa", "σ_1"),
            Output("second_stress", "Stress across it.", "MPa", "σ_2"),
            Output("shear_stress", "Largest shear stress in the plane.", "MPa", "τ"),
            Output("equivalent_stress", "Equivalent stress by von Mises.", "MPa", "σ_v"),
            Output("total_stress", "Stress of a single gauge with the stress before, without sign.", "MPa", "σ_t"),
            Output("strength_margin", "Yield strength over the stress.", "1", "n_1"),
        ),
        formulas=(
            "Single gauge: σ_1 = E·ε_a, σ_t = |σ_1 + σ_0|",
            "0°, 45°, 90°: m = (ε_a + ε_c)/2, p = (ε_a − ε_c)/2, q = ε_b − m",
            "0°, 60°, 120°: m = (ε_a + ε_b + ε_c)/3, p = ε_a − m, q = (ε_b − ε_c)/√3",
            "ε_1 = m + √(p² + q²), ε_2 = m − √(p² + q²), tan 2θ = q/p",
            "σ_1 = E·(ε_1 + ν·ε_2)/(1 − ν²), σ_2 = E·(ε_2 + ν·ε_1)/(1 − ν²), τ = (σ_1 − σ_2)/2",
            "σ_v = √(σ_1² − σ_1·σ_2 + σ_2²), n_1 = R_e/σ_v or R_e/σ_t",
        ),
        assumptions=(
            "The surface is free, so there is no stress straight out of it, and the steel stays elastic.",
            "The three gauges measure at the same point.",
        ),
        limitations=(
            "The strains must be free of temperature drift and corrected for the cross sensitivity of the gauges.",
            "A gauge near a weld or a hole gives the local stress, which needs other limits than the mean stress.",
            "Test codes sort the measured places into classes with their own margins. Take the margin from there.",
        ),
        sources=(PLANE,),
        related=("mechanical/V-7103", "mechanical/K-2010", "mechanical/K-2101", "mechanical/K-2208"),
        formula=_formula,
    )
)
