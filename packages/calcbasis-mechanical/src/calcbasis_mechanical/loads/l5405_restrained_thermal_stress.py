"""mechanical/L-5405 — thermal stress and movement of a restrained straight member (statics)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-5405"


def _formula(v, ctx):
    length_mm = v["length"] * 1000.0
    modulus, area = v["elastic_modulus"], v["area"]
    free = v["expansion_coefficient"] * v["temperature_change"] * length_mm
    blocked = math.copysign(max(abs(free) - v["free_movement"], 0.0), free)
    flexibility = length_mm / (modulus * area)
    if v["restraint_stiffness"] is None:
        degree = 1.0
    else:
        degree = flexibility / (flexibility + 1.0 / (1000.0 * v["restraint_stiffness"]))
    force = -degree * blocked / flexibility
    out = {
        "stress": force / area,
        "restraint_force": force / 1000.0,
        "free_movement_demand": free,
        "actual_movement": free - degree * blocked,
        "degree_of_restraint": degree,
    }
    limit = v["yield_strength"]
    if limit is not None and abs(out["stress"]) > limit:
        ctx.warn("above_yield", "The elastic stress is above the yield strength: the member yields or buckles first.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal movement and restraint stress of a straight member",
        version="1.0.0",
        summary=(
            "Free thermal movement αΔT L of a beam, bar or frame length, and the axial stress and restraint force when "
            "the ends are held rigidly, held by a spring, or can move a given distance first."
        ),
        keywords=(
            "thermal stress",
            "thermal expansion",
            "restrained member",
            "restraint force",
            "temperature stress",
            "构件温度应力",
            "约束温度应力",
            "自由伸缩量",
            "温度变形",
        ),  # fmt: skip
        inputs=(
            Param(
                "length",
                "Length of the member between restraints.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_change",
                "Temperature change, positive for heating (mechanical/L-5402).",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=-300.0,
                hard_max=1000.0,
                soft_min=-100.0,
                soft_max=150.0,
            ),
            Param(
                "expansion_coefficient",
                "Coefficient of linear thermal expansion, for example 12e-6 per kelvin for steel.",
                unit="1/K",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e-3,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Cross-section area.",
                unit="mm^2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "restraint_stiffness",
                "Axial stiffness of the end restraints together (springs in series). Leave out for rigid ends.",
                unit="kN/mm",
                symbol="k_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "free_movement",
                "Movement that joints, slots or gaps allow before the restraint acts, in either direction.",
                unit="mm",
                symbol="g",
                hard_min=0.0,
                default=0.0,
                default_reason="No clearance.",
            ),
            Param(
                "yield_strength",
                "Yield strength, only to warn when the elastic result is not possible.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("stress", "Axial stress, tension positive.", "MPa", "σ"),
            Output("restraint_force", "Axial force in the member, tension positive.", "kN", "N"),
            Output("free_movement_demand", "Free thermal movement.", "mm", "δ_0"),
            Output("actual_movement", "Movement that takes place.", "mm", "δ"),
            Output("degree_of_restraint", "Share of the blocked movement turned into strain.", "1", "κ"),
        ),
        formulas=(
            "δ_0 = α ΔT L",
            "κ = 1/(1 + E A/(k_r L)), κ = 1 for rigid ends",
            "σ = −κ E (|δ_0| − g)/L · sign(δ_0), σ = 0 for |δ_0| ≤ g",
            "N = σ A",
            "δ = δ_0 + σ L/E",
        ),
        assumptions=(
            "Straight prismatic member, uniform temperature change, linear elastic material with constant properties.",
        ),
        limitations=(
            "No buckling, yielding, creep or bending from a temperature gradient.",
            "Properties do not change with temperature.",
        ),
        sources=(
            Source(
                title="Compatibility of a restrained elastic bar",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Statics",
                note="Own derivation: free movement αΔT L less the clearance equals the shortening of the bar N L/(E A) "
                "plus that of the restraint N/k_r.",
            ),
        ),
        related=("mechanical/L-5402",),
        formula=_formula,
    )
)
