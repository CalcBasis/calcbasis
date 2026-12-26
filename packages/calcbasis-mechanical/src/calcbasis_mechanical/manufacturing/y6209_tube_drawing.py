"""mechanical/Y-6209 — tube drawing: stress and force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SLAB, bisect, scope_error, taper_pull

CALC_ID = "mechanical/Y-6209"


def _formula(v, ctx):
    outer, wall, end, gauge = (v[k] for k in ("start_diameter", "start_thickness", "end_diameter", "end_thickness"))
    if 2.0 * wall >= outer or 2.0 * gauge >= end:
        raise scope_error(CALC_ID, "the wall is thicker than the radius.", "Check diameters and thicknesses.")
    before, after = math.pi * (outer - wall) * wall, math.pi * (end - gauge) * gauge
    if after >= before or end > outer:
        raise scope_error(CALC_ID, "the tube does not get smaller.", "Check the sizes after the pass.")
    die, plug = math.tan(math.radians(v["die_angle"])), math.tan(math.radians(v["plug_angle"]))
    if v["process"] == "sinking":
        if v["plug_friction"] > 0.0 or plug > 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: there is no plug in sinking.",
                hint="Leave out plug_angle and plug_friction.",
            )
        friction, yielding = v["die_friction"] / die, v["flow_stress"]
    else:
        if gauge >= wall:
            raise scope_error(CALC_ID, "a plug only works when the wall gets thinner.", "Use sinking for this pass.")
        if plug >= die:
            raise scope_error(CALC_ID, "the plug is as steep as the die.", "Give a smaller plug angle.")
        sign = -1.0 if v["process"] == "moving_mandrel" else 1.0
        friction = (v["die_friction"] + sign * v["plug_friction"]) / (die - plug)
        yielding = 2.0 / math.sqrt(3.0) * v["flow_stress"]
    if friction <= -1.0:
        raise scope_error(CALC_ID, "the mandrel would carry the whole tube through.", "Lower the friction on it.")
    if v["process"] == "floating_plug" and v["plug_friction"] >= plug:
        ctx.warn(
            "plug_not_held", "The friction pulls the plug through unless tan β is above the friction: change the angle."
        )
    stress = yielding * taper_pull(after / before, friction)
    limit = v["end_strength"] / yielding
    best = bisect(lambda x: taper_pull(math.exp(-x), friction) - limit, 0.0, 20.0)
    if stress > v["end_strength"]:
        ctx.warn("tube_breaks", "The stress passes the strength of the drawn tube: take a smaller reduction.")
    out = {
        "reduction": 100.0 * (1.0 - after / before),
        "drawing_stress": stress,
        "drawing_force": stress * after / 1000.0,
        "tube_use": 100.0 * stress / v["end_strength"],
        "elongation": before / after,
        "largest_reduction": -100.0 * math.expm1(-best),
    }
    if v["speed"] is not None:
        out["power"] = stress * after * v["speed"] / 60000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube drawing: stress and force",
        version="1.0.0",
        summary="Drawing stress and force of a tube without a plug, over a fixed or floating plug or on a moving mandrel, the reduction, the load on the drawn tube and the largest reduction in one pass.",
        keywords=(
            "tube drawing",
            "plug drawing",
            "mandrel drawing",
            "floating plug",
            "tube sinking",
            "管材拉拔",
            "空拉",
            "固定芯头",
            "游动芯头",
            "长芯棒",
        ),
        inputs=(
            Param(
                "process",
                "Way of drawing: sinking (no plug), fixed_plug, floating_plug or moving_mandrel.",
                kind="choice",
                choices=("sinking", "fixed_plug", "floating_plug", "moving_mandrel"),
            ),
            Param(
                "start_diameter",
                "Outside diameter before.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_thickness",
                "Wall thickness before.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_diameter",
                "Outside diameter after.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_thickness", "Wall thickness after.", unit="mm", symbol="t_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "die_angle",
                "Half angle of the die.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "plug_angle",
                "Half angle of the plug; 0 for a cylindrical plug or mandrel.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="cylindrical plug",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param("die_friction", "Friction coefficient at the die.", symbol="μ_d", hard_min=0.0, hard_max=1.0),
            Param(
                "plug_friction",
                "Friction coefficient at plug or mandrel.",
                symbol="μ_p",
                required=False,
                default=0.0,
                default_reason="no plug",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flow_stress",
                "Mean flow stress in the pass.",
                unit="MPa",
                symbol="σ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_strength",
                "Strength of the drawn tube.",
                unit="MPa",
                symbol="σ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Drawing speed, for the power.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reduction", "Reduction of the cross-section.", "percent", "r"),
            Output("drawing_stress", "Stress in the drawn tube.", "MPa", "σ_d"),
            Output("drawing_force", "Force on the drawn tube.", "kN", "F"),
            Output("tube_use", "Drawing stress over strength of the tube.", "percent", "u_t"),
            Output("elongation", "Length after over length before.", "1", "λ"),
            Output("largest_reduction", "Reduction at which the tube breaks.", "percent", "r_x"),
            Output("power", "Drawing power.", "kW", "P"),
        ),
        formulas=(
            "σ_d = σ'·((1 + B)/B)·(1 − (A_1/A_0)^B)",
            "B = μ_d/tan α, σ' = σ_m without a plug",
            "B = (μ_d + μ_p)/(tan α − tan β), σ' = 2·σ_m/√3 with a plug that stands still",
            "B = (μ_d − μ_p)/(tan α − tan β) with a moving mandrel",
        ),
        assumptions=(
            "Slab method with constant flow stress and friction; no pull at the entry.",
            "With a plug the small change of the diameter counts like a change of the wall and the wall flows in plane strain; without a plug the tube flows as in simple compression.",
        ),
        limitations=(
            "The bending of the wall at entry and exit of the die adds to the stress, most of all in sinking of thick tubes.",
            "The first part of a plug pass is sinking down to the plug and is taken with the friction of the plug as well.",
        ),
        sources=(SLAB,),
        related=(
            "mechanical/Y-6206",
            "mechanical/Y-6207",
            "mechanical/Y-5208",
        ),
        formula=_formula,
    )
)
