"""mechanical/M-5204 — fatigue of an extension spring in its body and its hooks."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._spring import CURVED_BEAM, GOODMAN, IS_7907_1, bending_factor, coil, goodman, index, shear, test_mean, wahl, wire

CALC_ID = "mechanical/M-5204"


def _formula(v, ctx):
    d, big_d = v["wire_diameter"], v["coil_diameter"]
    low, high = v["lowest_force"], v["highest_force"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest force of {high:g} N is not above the lowest force of {low:g} N.",
            hint="A spring that does not move does not tire; use mechanical/M-5201 and mechanical/M-5202.",
        )
    w = index(CALC_ID, ctx, d, big_d)
    loop = big_d / 2.0 if v["hook_radius"] is None else v["hook_radius"]
    bend = v["transition_radius"]
    for name, radius in (("hook_radius", loop), ("transition_radius", bend)):
        if radius <= d / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} is {radius:g} mm, not more than half the wire diameter of {d:g} mm.",
                hint="Give the radius of the wire centre line, not the inner radius.",
            )
    per_force = {
        "body": wahl(w) * shear(1.0, d, big_d),
        "transition": wahl(2.0 * bend / d) * shear(1.0, d, big_d),
        "hook": bending_factor(loop, d) * 32.0 * loop / (math.pi * d**3) + 4.0 / (math.pi * d**2),
    }
    twist = (v["shear_strength"], v["shear_endurance_mean"], v["shear_endurance"])
    flex = (v["tensile_strength"], v["bending_endurance_mean"], v["bending_endurance"])
    out = {}
    least = math.inf
    for part, stress in per_force.items():
        line = goodman(CALC_ID, stress * low, stress * high, *(flex if part == "hook" else twist))
        out[f"{part}_safety"] = line.stroke_safety
        out[f"{part}_amplitude"] = line.swing
        out[f"{part}_mean_stress"] = line.mean
        if line.stroke_safety < least:
            least, weakest = line.stroke_safety, part
    out["stroke_safety"] = least
    out["allowable_highest_force"] = low + least / v["safety_factor"] * (high - low)
    if least < v["safety_factor"] * (1.0 - 1e-9):
        where = {"body": "coils", "transition": "bend between coil and hook", "hook": "back of the hook"}[weakest]
        ctx.warn("fatigue", f"The safety against fatigue is below the wanted one, first at the {where}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extension spring fatigue",
        version="1.0.0",
        summary="Fatigue safety of an extension spring that moves between two forces, in the coils, at the back of the hook and in the bend where "
        "the hook starts, and the highest force it can take.",
        keywords=(
            "extension spring fatigue",
            "tension spring fatigue",
            "spring hook fatigue",
            "hook fatigue failure",
            "拉伸弹簧疲劳",
            "拉簧疲劳",
            "钩环疲劳",
            "拉簧钩断裂",
            "拉簧寿命",
        ),
        inputs=(
            wire(),
            coil(),
            Param("lowest_force", "Lowest force in service.", unit="N", symbol="F_1", hard_min=0.0),
            positive("highest_force", "Highest force in service.", "N", "F_2"),
            positive(
                "hook_radius",
                "Radius of the hook, to the centre of the wire. Left out, half the coil diameter.",
                "mm",
                "r_h",
                required=False,
            ),
            positive(
                "transition_radius", "Radius of the bend from coil to hook, to the centre of the wire.", "mm", "r_t"
            ),
            positive("shear_strength", "Ultimate strength of the wire in shear.", "MPa", "τ_B"),
            positive("shear_endurance", "Shear stress amplitude that the wire endures in tests.", "MPa", "τ_Da"),
            test_mean("shear_endurance_mean", "Mean shear stress of these tests.", "τ_Dm"),
            positive("tensile_strength", "Ultimate tensile strength of the wire.", "MPa", "R_m"),
            positive("bending_endurance", "Bending stress amplitude that the wire endures in tests.", "MPa", "σ_Da"),
            test_mean("bending_endurance_mean", "Mean bending stress of these tests.", "σ_Dm"),
            Param(
                "safety_factor",
                "Wanted safety of the stroke.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output(
                "stroke_safety",
                "Smallest factor by which the stroke could grow with the same lowest force.",
                "1",
                "S_h",
            ),
            Output("body_safety", "Safety of the coils.", "1", "S_K"),
            Output("hook_safety", "Safety at the back of the hook.", "1", "S_A"),
            Output("transition_safety", "Safety in the bend between coil and hook.", "1", "S_B"),
            Output("allowable_highest_force", "Highest force for the wanted safety.", "N", "F_zul"),
            Output("body_amplitude", "Shear stress amplitude in the coils.", "MPa", "τ_a"),
            Output("body_mean_stress", "Mean shear stress in the coils.", "MPa", "τ_m"),
            Output("hook_amplitude", "Stress amplitude at the back of the hook.", "MPa", "σ_a"),
            Output("hook_mean_stress", "Mean stress at the back of the hook.", "MPa", "σ_m"),
            Output("transition_amplitude", "Shear stress amplitude in the bend.", "MPa", "τ_Ba"),
            Output("transition_mean_stress", "Mean shear stress in the bend.", "MPa", "τ_Bm"),
        ),
        formulas=(
            "coils: τ = k(D/d)·8·D·F/(π·d³); bend: τ_t = k(2·r_t/d)·8·D·F/(π·d³)",
            "k(w) = (4·w − 1)/(4·w − 4) + 0.615/w",
            "hook: σ = q·32·F·r_h/(π·d³) + 4·F/(π·d²)",
            "q = (r_n − r_i)·d/(8·(r_h − r_n)·r_i), r_i = r_h − d/2, r_n = (r_h + √(r_h² − d²/4))/2",
            "τ_W = τ_Da/(1 − τ_Dm/τ_B), S_K = (1 − τ_1/τ_B)/(τ_a·(1/τ_W + 1/τ_B)), S_B alike with τ_t",
            "σ_W = σ_Da/(1 − σ_Dm/R_m), S_A = (1 − σ_1/R_m)/(σ_a·(1/σ_W + 1/R_m))",
            "S_h = min(S_K, S_A, S_B), F_zul = F_1 + (F_2 − F_1)·S_h/S",
        ),
        assumptions=(
            "The stress correction counts for the amplitude and the mean stress alike, on the safe side.",
            "The forces include the initial tension that is wound into the spring.",
            "The endurance values belong to the same wire diameter and surface as the spring.",
        ),
        limitations=(
            "Tool marks at the hook and rust lower the endurance a lot. Extension springs can hardly be shot peened between the coils.",
            "For many load cycles a compression spring in a pull frame is safer: it does not come apart when it breaks.",
            "The endurance data have to be given; none are stored here. EN 13906-2 was not read.",
        ),
        sources=(CURVED_BEAM, IS_7907_1, GOODMAN),
        related=("mechanical/M-5201", "mechanical/M-5202", "mechanical/M-5105"),
        formula=_formula,
    )
)
