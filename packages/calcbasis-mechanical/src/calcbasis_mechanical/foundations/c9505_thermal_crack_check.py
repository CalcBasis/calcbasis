"""mechanical/C-9505 — Crack check of mass concrete (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, not_negative, positive
from ._mass import AGE, GRADES, SCOPE

CALC_ID = "mechanical/C-9505"


def _formula(v, ctx):
    if (v["grade"] is None) == (v["tensile_strength"] is None):
        raise CalcError(
            "missing_input" if v["grade"] is None else "invalid_value",
            f"{CALC_ID}: give grade or tensile_strength.",
            hint="One of them sets the strength after 28 days.",
        )
    if v["self_stress"] is None and v["external_stress"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: give self_stress or external_stress.", hint="Both come from C-9504."
        )
    full = v["tensile_strength"] if v["grade"] is None else GRADES[v["grade"]][1]
    strength = full * (1.0 - math.exp(-v["growth_factor"] * v["age"]))
    result = {"strength": strength, "allowed_stress": strength / v["safety_factor"]}
    uses = []
    for name, out in (("self_stress", "self_utilization"), ("external_stress", "external_utilization")):
        if v[name] is not None:
            result[out] = 100.0 * v[name] / result["allowed_stress"]
            uses.append(result[out])
    use = result["utilization"] = max(uses)
    if use > 0.0:
        result["safety"] = v["safety_factor"] * 100.0 / use
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "cracks_likely",
            f"The stress is {use:.4g} % of the allowed value, so cracks are likely. Lower the temperature of the core, insulate the surface or pour in parts.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack check of mass concrete (GB 50496)",
        version="1.0.0",
        summary="Tensile strength of young concrete at an age against the thermal stresses from the core and from the ground, with the safety factor 1.15 of GB 50496-2018, Appendix B.7.",
        keywords=(
            "concrete slab crack while it cools",
            "大体积混凝土开裂",
            "mass concrete",
            "thermal cracking",
            "tensile strength of young concrete",
            "crack safety factor",
            "大体积混凝土",
            "防裂安全系数",
            "抗裂验算",
            "混凝土抗拉强度",
            "龄期",
            "温度裂缝",
            "GB 50496",
        ),
        inputs=(
            AGE,
            Param(
                "grade",
                "Strength grade of the concrete.",
                kind="choice",
                choices=("C25", "C30", "C35", "C40", "C50"),
                required=False,
            ),
            positive(
                "tensile_strength",
                "Characteristic tensile strength after 28 days, instead of grade.",
                "MPa",
                "f_tk",
                False,
            ),
            not_negative("self_stress", "Tensile stress from the hot core (C-9504).", "MPa", "σ_z", False),
            not_negative(
                "external_stress", "Tensile stress from the hold of the ground (C-9504).", "MPa", "σ_x", False
            ),
            Param(
                "growth_factor",
                "Factor in the exponent for the growth of the strength.",
                unit="1/day",
                symbol="γ",
                default=0.3,
                default_reason="the value of the standard without tests",
                hard_min=0.01,
                hard_max=3.0,
            ),
            Param(
                "safety_factor",
                "Safety factor against cracks.",
                unit="1",
                symbol="K",
                default=1.15,
                default_reason="the value of the standard",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("utilization", "Larger stress over the allowed one.", "percent", "η"),
            Output("strength", "Tensile strength at this age.", "MPa", "f_t"),
            Output("allowed_stress", "Strength over the safety factor.", "MPa", "σ_a"),
            Output("self_utilization", "Stress from the core over the allowed one.", "percent", "η_z"),
            Output("external_utilization", "Stress from the ground over the allowed one.", "percent", "η_x"),
            Output("safety", "Strength over the larger stress.", "1", "K_r"),
        ),
        formulas=(
            "f_t = f_tk·(1 − e^(−γ·t)), t in days",
            "σ_a = f_t/K",
            "η_z = σ_z/σ_a, η_x = σ_x/σ_a",
            "η = max(η_z, η_x), K_r = K/(η/100 %)",
        ),
        assumptions=(
            "The strength by grade comes from Table B.7.1.",
            "The two stresses are checked one by one, as in the standard. They reach their peaks at different ages.",
        ),
        limitations=(
            SCOPE,
            "The standard has no value for C45 or above C50. Give the tensile strength there.",
            "Check several ages. The stress may pass the strength in the first days, or late, when the block has cooled.",
        ),
        sources=(gb50496("B.7", "Tensile strength of young concrete and the check against cracks."),),
        related=(
            "mechanical/C-9504",
            "mechanical/C-9502",
            "mechanical/C-1401",
        ),
        formula=_formula,
    )
)
