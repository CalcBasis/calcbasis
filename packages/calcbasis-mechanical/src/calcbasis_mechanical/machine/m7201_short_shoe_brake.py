"""mechanical/M-7201 — block brake with a short shoe on a lever."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, pressure_check
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7201"

LEVER = Source(
    title="Moments on the lever of a block brake",
    license_status="own_derivation",
    note="Force on the lever, force of the drum on the block and friction are in balance about the pivot. The block is taken "
    "as short, so both forces of the drum act in its middle.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "lever_force", "required_torque")
    friction, radius = v["friction_coefficient"], v["drum_diameter"] / 2.0
    length, arm, offset = v["lever_length"], v["block_distance"], v["friction_offset"]
    helps = 1.0 if v["friction_effect"] == "helps" else -1.0
    net, back = arm - helps * friction * offset, arm + helps * friction * offset
    if net <= 1e-12 * arm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brake grabs. The friction alone presses the block on (μ·c = {friction * offset:.4g} mm, "
            f"b = {arm:g} mm).",
            hint="Make friction_offset smaller or block_distance larger, so that μ·c stays well below b.",
        )
    if given == "lever_force":
        force = v["lever_force"]
        normal = force * length / net
        torque = friction * normal * radius
    else:
        torque = v["required_torque"] * 1000.0
        normal = torque / (friction * radius)
        force = normal * net / length
    result = {
        "brake_torque": torque / 1000.0,
        "force_on_lever": force,
        "normal_force": normal,
        "friction_force": friction * normal,
        "self_help": arm / net,
    }
    if back > 1e-12 * arm:
        result["reverse_torque"] = friction * radius * force * length / back / 1000.0
    else:
        ctx.warn("grabs_in_reverse", "In the other direction of rotation this brake grabs.")
    if offset > 0.0:
        result["grabbing_friction"] = arm / offset
        if helps > 0.0 and net < 0.3 * arm:
            ctx.warn(
                "near_grabbing",
                f"The brake is close to grabbing. It does so at a friction coefficient of {arm / offset:.3g}.",
            )
    if v["block_length"] is not None:
        chord = v["block_length"]
        if chord >= 2.0 * radius:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the block is longer than the drum diameter.",
                hint="block_length is the straight length of the block along the drum.",
            )
        angle = 2.0 * math.degrees(math.asin(chord / 2.0 / radius))
        result["contact_angle"] = angle
        if angle > 45.0:
            ctx.warn(
                "long_shoe",
                f"The block covers {angle:.3g}° of the drum. Above about 45° the pressure is far from even; use "
                "mechanical/M-7202.",
            )
        if v["block_width"] is not None:
            result["pressure"] = normal / (chord * v["block_width"])
            pressure_check(ctx, result["pressure"], v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Block brake with short shoe",
        version="1.0.0",
        summary=(
            "Brake torque, lever force and pressure of a drum brake with one short block on a lever, for both directions of "
            "rotation, with a check against grabbing."
        ),
        keywords=(
            "block brake",
            "short shoe brake",
            "drum brake lever",
            "self-energizing brake",
            "块式制动器",
            "闸瓦制动器",
            "短蹄制动器",
            "自锁",
        ),
        inputs=(
            positive("drum_diameter", "Diameter of the drum.", "mm", "D"),
            FRICTION,
            positive("lever_length", "Distance from the pivot to the line of the lever force.", "mm", "a"),
            positive(
                "block_distance", "Distance from the pivot to the line of the normal force of the block.", "mm", "b"
            ),
            Param(
                "friction_offset",
                "Distance from the pivot to the line of the friction force. Zero if the pivot lies on that line.",
                unit="mm",
                symbol="c",
                default=0.0,
                default_reason="pivot on the line of friction",
                hard_min=0.0,
            ),
            Param(
                "friction_effect",
                "helps: the friction pulls the block against the drum. hinders: it lifts it off. It changes with the direction "
                "of rotation.",
                kind="choice",
                choices=("hinders", "helps"),
                default="hinders",
                default_reason="on the safe side",
            ),
            positive("lever_force", "Force on the lever. Give this or required_torque.", "N", "F", required=False),
            positive("required_torque", "Brake torque that is needed.", "N*m", "T", required=False),
            positive("block_length", "Straight length of the block along the drum.", "mm", "l", required=False),
            positive("block_width", "Width of the block.", "mm", "w", required=False),
            ALLOWABLE,
        ),
        outputs=(
            Output("brake_torque", "Brake torque.", "N*m", "T"),
            Output("force_on_lever", "Force on the lever.", "N", "F"),
            Output("reverse_torque", "Brake torque with the same force in the other direction.", "N*m", "T_r"),
            Output("normal_force", "Force of the block on the drum. The shaft has to carry it.", "N", "N"),
            Output("friction_force", "Friction force on the drum.", "N", "F_f"),
            Output("pressure", "Mean pressure of the block.", "MPa", "p"),
            Output("pressure_utilization", "Pressure over the allowable one.", "percent", "U"),
            Output("contact_angle", "Part of the drum that the block covers.", "deg", "θ"),
            Output("self_help", "Normal force compared with that without friction.", "1", "k_s"),
            Output("grabbing_friction", "Friction coefficient at which the brake grabs in one direction.", "1", "μ_g"),
        ),
        formulas=(
            "N = F·a/(b − μ·c) if friction helps, N = F·a/(b + μ·c) if it hinders",
            "F_f = μ·N, T = F_f·D/2",
            "k_s = N·b/(F·a), μ_g = b/c",
            "p = N/(l·w), sin(θ/2) = l/D",
        ),
        assumptions=("Short block with even pressure; both forces act in the middle of the block.",),
        limitations=(
            "The weight of the lever and friction in the pivot are left out.",
            "A single block bends the shaft; two blocks on opposite sides cancel most of the force.",
        ),
        sources=(LEVER,),
        related=("mechanical/M-7202", "mechanical/M-7203", "mechanical/M-7206"),
        formula=_formula,
    )
)
