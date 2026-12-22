"""mechanical/M-5203 — coils, initial tension and lengths of an extension spring with hooks."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._drive import exactly_one, positive
from ._spring import IS_7907_1, SHEAR_MODULUS, coil, index, rate, shear, wire

CALC_ID = "mechanical/M-5203"


def _formula(v, ctx):
    d, big_d, free = v["wire_diameter"], v["coil_diameter"], v["free_length"]
    given = exactly_one(CALC_ID, v, "hook_length", "active_coils")
    index(CALC_ID, ctx, d, big_d)
    if given == "active_coils":
        n = v["active_coils"]
        body = (n + 1.0) * d
        hook = (free - body) / 2.0
    else:
        hook = v["hook_length"]
        body = free - 2.0 * hook
        n = body / d - 1.0
    if hook <= 0.0 or n <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: coils and hooks do not fit into the free length of {free:g} mm.",
            hint="Use a longer spring, fewer coils or shorter hooks.",
        )
    if n < 3.0 * (1.0 - 1e-9):
        ctx.warn("few_coils", f"Only {n:.3g} active coils; the standard asks for at least 3.")
    stiff = rate(v["shear_modulus"], d, big_d, n)
    force, travel = v["force"], v["deflection"]
    start = force - stiff * travel
    if start < -1e-9 * force:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a spring with these coils already needs {stiff * travel:.4g} N for {travel:g} mm, more than "
            f"{force:g} N.",
            hint="Use more coils (a longer spring), a larger coil or a thinner wire.",
        )
    start = max(start, 0.0)
    result = {
        "coils": n,
        "spring_rate": stiff,
        "initial_tension": start,
        "initial_stress": shear(start, d, big_d),
        "body_length": body,
        "length_of_hook": hook,
        "loaded_length": free + travel,
        "shear_stress": shear(force, d, big_d),
    }
    most = v["largest_force"]
    if most is not None:
        if most < force:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the largest force of {most:g} N is below the working force of {force:g} N.",
                hint="largest_force is the force at the end of the stroke.",
            )
        result["largest_deflection"] = (most - start) / stiff
        result["largest_length"] = free + (most - start) / stiff
        result["largest_stress"] = shear(most, d, big_d)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extension spring layout and length",
        version="1.0.0",
        summary=(
            "Number of coils that fit between the hooks of an extension spring, the initial tension it needs for a given force "
            "and stretch, and its lengths."
        ),
        keywords=(
            "extension spring design",
            "extension spring length",
            "number of coils extension spring",
            "hook length",
            "拉簧设计",
            "拉簧长度",
            "拉簧圈数",
        ),
        inputs=(
            wire(),
            coil(),
            positive("free_length", "Length without load between the inner edges of the hooks.", "mm", "L_0"),
            positive(
                "hook_length",
                "Distance from the coils to the inner edge of one hook, for example 0.8 times the inner coil diameter for a "
                "German loop. Give this or active_coils.",
                "mm",
                "L_H",
                required=False,
            ),
            positive(
                "active_coils", "Number of coils; the hooks fill the rest of the length.", None, "n", required=False
            ),
            positive("force", "Force that the spring has to give at the deflection below.", "N", "F_1"),
            positive("deflection", "Stretch beyond the free length at that force.", "mm", "s_1"),
            positive("largest_force", "Force at the end of the stroke.", "N", "F_2", required=False),
            SHEAR_MODULUS,
        ),
        outputs=(
            Output("coils", "Number of coils.", "1", "n"),
            Output("spring_rate", "Force per deflection.", "N/mm", "R"),
            Output("initial_tension", "Initial tension that the coils need.", "N", "F_0"),
            Output("initial_stress", "Shear stress from the initial tension.", "MPa", "τ_0"),
            Output("body_length", "Length of the coils.", "mm", "L_K"),
            Output("length_of_hook", "Distance from the coils to the inner edge of one hook.", "mm", "L_H"),
            Output("loaded_length", "Length under the force F_1.", "mm", "L_1"),
            Output("shear_stress", "Shear stress under F_1, without correction.", "MPa", "τ_1"),
            Output("largest_deflection", "Stretch under F_2.", "mm", "s_2"),
            Output("largest_length", "Length under F_2.", "mm", "L_2"),
            Output("largest_stress", "Shear stress under F_2, without correction.", "MPa", "τ_2"),
        ),
        formulas=(
            "L_K = L_0 − 2·L_H = (n + 1)·d",
            "R = G·d⁴/(8·D³·n)",
            "F_0 = F_1 − R·s_1, s_2 = (F_2 − F_0)/R",
            "τ_0 = 8·D·F_0/(π·d³), τ_1 = 8·D·F_1/(π·d³), τ_2 = 8·D·F_2/(π·d³)",
            "L_1 = L_0 + s_1, L_2 = L_0 + s_2",
        ),
        assumptions=("Coils that touch without load, hooks bent from the wire so that every coil works.",),
        limitations=(
            "Whether τ_0 can be wound in depends on the wire and on D/d; compare it with the spring maker's values.",
            "The hooks also give way a little, which makes the real spring slightly softer.",
            "Annex A of IS 7907 (Part 1) prints F_0 = 128.8 N in its example; its own formula and numbers give 123.4 N.",
        ),
        sources=(IS_7907_1,),
        related=("mechanical/M-5201", "mechanical/M-5202", "mechanical/M-5116"),
        formula=_formula,
    )
)
