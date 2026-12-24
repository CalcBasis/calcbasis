"""mechanical/R-8002 — Shear along the joint between a precast beam or slab and its topping (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    SCOPE,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)

CALC_ID = "mechanical/R-8002"


def _formula(v, ctx):
    b, h0 = v["width"], v["effective_depth"]
    shear = v["shear"] * 1e3
    stress = shear / (b * h0)
    if v["member"] == "slab_without_stirrups":
        if v["bars"] is not None or v["spacing"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a slab without stirrups takes no bars and no spacing.",
                hint="Choose beam if stirrups cross the joint.",
            )
        strength = 0.4 * b * h0
        if shear > strength * (1.0 + 1e-9):
            ctx.warn(
                "joint_too_weak",
                "The joint is too weak without stirrups. Add stirrups or lattice girders, or make the slab deeper.",
            )
        return {
            "utilization": 100.0 * shear / strength,
            "strength": strength / 1e3,
            "joint_stress": stress,
            "strength_stress": 0.4,
        }
    if v["concrete"] is None or v["topping"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a beam also needs concrete and topping.",
            hint="The weaker one of the two counts.",
        )
    ft = min(CONCRETE[v["concrete"]][1], CONCRETE[v["topping"]][1])
    fyv = stirrup_strength(v["stirrup_steel"])
    plain = 1.2 * ft * b * h0
    needed = max((shear - plain) / (0.85 * fyv * h0), 0.0)
    least = 0.24 * ft / fyv * b
    result = {
        "joint_stress": stress,
        "concrete_strength": plain / 1e3,
        "needed_stirrups": max(needed, least) * 1e3,
        "stirrups_by_shear": needed * 1e3,
        "least_stirrups": least * 1e3,
    }
    if (v["bars"] is None) != (v["spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give bars and spacing together.",
            hint="Or leave both out to get the stirrups that are needed.",
        )
    if v["bars"] is not None:
        given = v["bars"] / v["spacing"]
        strength = plain + 0.85 * fyv * given * h0
        result.update(
            {
                "strength": strength / 1e3,
                "strength_stress": strength / (b * h0),
                "utilization": 100.0 * shear / strength,
            }
        )
        if shear > strength * (1.0 + 1e-9):
            ctx.warn("joint_too_weak", "The joint is too weak. Add stirrups that cross it.")
        if given < least * (1.0 - 1e-9):
            ctx.warn(
                "too_few_stirrups", "The beam has fewer stirrups than the least amount. The formula then does not hold."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear along the joint between a precast beam or slab and its topping (GB/T 50010)",
        version="1.0.0",
        summary="Strength of the joint between precast concrete and topping with stirrups through it, or without stirrups in a slab, and the stirrups that are needed, to GB/T 50010, H.0.4.",
        keywords=(
            "interface shear",
            "horizontal shear",
            "composite beam",
            "topped slab",
            "stirrups",
            "GB/T 50010",
            "叠合面受剪",
            "叠合梁",
            "叠合板",
            "结合面",
            "粗糙面",
        ),
        inputs=(
            Param(
                "member",
                "beam with stirrups through the joint, or slab_without_stirrups.",
                kind="choice",
                choices=("beam", "slab_without_stirrups"),
            ),
            positive("shear", "Design shear force of the whole section, from the loads of both stages.", "kN", "V"),
            positive("width", "Width of the joint. For a slab use a strip of 1 m.", "mm", "b"),
            positive("effective_depth", "Effective depth of the whole section.", "mm", "h_0"),
            Param(
                "concrete",
                "Strength grade of the precast concrete, for beams.",
                kind="choice",
                choices=tuple(CONCRETE),
                required=False,
            ),
            Param(
                "topping",
                "Strength grade of the topping, for beams.",
                kind="choice",
                choices=tuple(CONCRETE),
                required=False,
            ),
            STIRRUP_STEEL,
            positive("bars", "Area of all legs of one stirrup that cross the joint.", "mm**2", "A_sv", False),
            positive("spacing", "Spacing of the stirrups.", "mm", "s", False),
        ),
        outputs=(
            Output("utilization", "Shear force against the strength of the joint.", "percent", "η"),
            Output("strength", "Strength of the joint.", "kN", "V_u"),
            Output("joint_stress", "Shear force over the area.", "MPa", "τ"),
            Output("strength_stress", "Strength over the area.", "MPa", "τ_u"),
            Output("concrete_strength", "Part of the concrete.", "kN", "V_c"),
            Output("needed_stirrups", "Stirrups that are needed per metre.", "mm**2/m", "a_n"),
            Output("stirrups_by_shear", "Stirrups for the joint alone.", "mm**2/m", "a_v"),
            Output("least_stirrups", "Least stirrups of a beam.", "mm**2/m", "a_min"),
        ),
        formulas=(
            "Beam: V ≤ V_u = 1.2·f_t·b·h_0 + 0.85·f_yv·A_sv/s·h_0, V_c = 1.2·f_t·b·h_0",
            "Slab without stirrups: V/(b·h_0) ≤ 0.4 N/mm²",
            "a_v = (V − V_c)/(0.85·f_yv·h_0), a_min = 0.24·f_t/f_yv·b",
            "a_n = max(a_v, a_min), τ = V/(b·h_0)",
        ),
        assumptions=(
            "f_t is the tensile strength of the weaker concrete.",
            "The stirrups are anchored in the precast part and in the topping.",
        ),
        limitations=(
            SCOPE,
            "The top of the precast part must be rough: at least 6 mm deep for a beam and 4 mm for a slab (9.5.2).",
            "The stirrups must also carry the shear force of the beam (mechanical/R-2101).",
            "Earthquake design adds rules for joints at beam ends.",
        ),
        sources=(gb50010("H.0.4, 9.5.2, 9.2.9", "Strength of the joint, roughness and least stirrups."),),
        related=(
            "mechanical/R-8001",
            "mechanical/R-2101",
            "mechanical/R-6601",
        ),
        formula=_formula,
    )
)
