"""mechanical/M-5202 — stresses in the hook of an extension spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._spring import CURVED_BEAM, IS_7907_1, bending_factor, coil, index, shear, wahl, wire

CALC_ID = "mechanical/M-5202"

HOOK = Source(
    title="Statics of a loop at the end of an extension spring",
    license_status="own_derivation",
    note="The force acts on the spring axis. At the back of the loop the wire takes the force and the moment F·r_h; where the "
    "loop leaves the coil the wire is twisted by F·D/2, and the small bend there acts like a coil with the diameter 2·r_t.",
)


def _formula(v, ctx):
    d, big_d, force = v["wire_diameter"], v["coil_diameter"], v["force"]
    index(CALC_ID, ctx, d, big_d)
    loop = big_d / 2.0 if v["hook_radius"] is None else v["hook_radius"]
    bend = v["transition_radius"]
    for name, radius in (("hook_radius", loop), ("transition_radius", bend)):
        if radius <= d / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} is {radius:g} mm, not more than half the wire diameter of {d:g} mm.",
                hint="Give the radius of the wire centre line, not the inner radius.",
            )
    if bend < 1.5 * d * (1.0 - 1e-9):
        ctx.warn(
            "sharp_transition",
            f"The bend between coil and loop has a radius of {bend:.4g} mm. IS 7907 (Part 1) asks for at least 1.5 times the "
            f"wire diameter, {1.5 * d:.4g} mm.",
        )
    q = bending_factor(loop, d)
    bending = q * 32.0 * force * loop / (math.pi * d**3)
    pull = 4.0 * force / (math.pi * d**2)
    k = wahl(2.0 * bend / d)
    twist = shear(force, d, big_d)
    result = {
        "hook_stress": bending + pull,
        "hook_bending_factor": q,
        "bending_part": bending,
        "tension_part": pull,
        "transition_stress": k * twist,
        "transition_factor": k,
        "body_stress": twist,
    }
    limit, limit_shear = v["allowable_bending_stress"], v["allowable_shear_stress"]
    if limit is not None:
        result["hook_utilization"] = 100.0 * (bending + pull) / limit
    if limit_shear is not None:
        result["transition_utilization"] = 100.0 * k * twist / limit_shear
    if max(result.get("hook_utilization", 0.0), result.get("transition_utilization", 0.0)) > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "hook_overloaded",
            "A stress in the hook is above the allowable one. Use a smaller loop, a larger bend or a screwed-in end piece.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extension spring hook stress",
        version="1.0.0",
        summary=(
            "Bending stress at the back of the end loop of an extension spring and shear stress in the bend where the loop "
            "leaves the coils."
        ),
        keywords=(
            "extension spring hook",
            "spring loop stress",
            "hook bending",
            "spring end loop",
            "拉簧钩环",
            "钩环应力",
            "弹簧挂钩",
        ),
        inputs=(
            wire(),
            coil(),
            positive("force", "Largest force on the spring.", "N", "F"),
            positive(
                "hook_radius",
                "Radius of the loop, to the wire centre. Leave out for a full loop with the diameter of the coil.",
                "mm",
                "r_h",
                required=False,
            ),
            positive("transition_radius", "Radius of the bend between coil and loop, to the wire centre.", "mm", "r_t"),
            positive(
                "allowable_bending_stress", "Allowable bending stress of the wire.", "MPa", "σ_zul", required=False
            ),
            positive("allowable_shear_stress", "Allowable shear stress of the wire.", "MPa", "τ_zul", required=False),
        ),
        outputs=(
            Output("hook_stress", "Largest tensile stress at the back of the loop, on its inner side.", "MPa", "σ_A"),
            Output("transition_stress", "Largest shear stress in the bend between coil and loop.", "MPa", "τ_B"),
            Output("hook_utilization", "Stress of the loop over the allowable one.", "percent", "U_A"),
            Output("transition_utilization", "Stress in the bend over the allowable one.", "percent", "U_B"),
            Output("body_stress", "Shear stress in the coils without correction, to compare.", "MPa", "τ"),
            Output("bending_part", "Part of σ_A from bending.", "MPa", "σ_b"),
            Output("tension_part", "Part of σ_A from the direct pull.", "MPa", "σ_t"),
            Output("hook_bending_factor", "Factor for the curvature of the loop.", "1", "q"),
            Output("transition_factor", "Factor for the curvature of the bend.", "1", "k_B"),
        ),
        formulas=(
            "σ_A = σ_b + σ_t, σ_b = q·32·F·r_h/(π·d³), σ_t = 4·F/(π·d²)",
            "q = (r_n − r_i)·d/(8·(r_h − r_n)·r_i), r_i = r_h − d/2, r_n = (r_h + √(r_h² − d²/4))/2",
            "τ_B = k_B·8·D·F/(π·d³)",
            "w_B = 2·r_t/d, k_B = (4·w_B − 1)/(4·w_B − 4) + 0.615/w_B",
        ),
        assumptions=(
            "Round wire, a loop bent from the last coil, force through the spring axis.",
            "Elastic stress; residual stresses from bending the loop are not included.",
        ),
        limitations=(
            "A loop that is pulled off the axis, a side loop for example, has a longer lever; use its real distance as r_h.",
            "IS 7907 (Part 1) gives no stress formula for loops; it only limits the bend to 1.5 times the wire diameter.",
        ),
        sources=(IS_7907_1, HOOK, CURVED_BEAM),
        related=("mechanical/M-5201", "mechanical/M-5203"),
        formula=_formula,
    )
)
