"""mechanical/K-4206 — balance of a luffing boom by a counterweight."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4206"


def _formula(v, ctx):
    low, high = math.radians(v["low_angle"]), math.radians(v["high_angle"])
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest boom angle is not above the lowest one.",
            hint="Give the lowest angle first and a larger highest angle.",
        )
    tail = math.radians(v["tail_angle"])
    boom = (v["boom_mass"] * v["boom_center"] + v["head_mass"] * v["boom_length"]) * GRAVITY
    weight = v["counter_mass"] * v["counter_arm"] * GRAVITY
    across, along = boom - weight * math.cos(tail), weight * math.sin(tail)

    def moment(angle):
        return across * math.cos(angle) + along * math.sin(angle)

    angles = [low, high]
    peak = math.atan2(along, across)
    angles += [x for x in (peak, peak - math.pi) if low < x < high]
    worst = max(angles, key=lambda x: abs(moment(x)))
    result = {
        "low_moment": moment(low),
        "high_moment": moment(high),
        "largest_moment": abs(moment(worst)),
        "worst_angle": math.degrees(worst),
        "unbalanced_share": 100.0 * abs(moment(worst)) / (boom * math.cos(low)),
    }
    lever = math.cos(low + tail) + math.cos(high + tail)
    if lever > 1e-9:
        result["even_mass"] = boom * (math.cos(low) + math.cos(high)) / (v["counter_arm"] * GRAVITY * lever)
    if v["drive_arm"] is not None:
        result["drive_force"] = result["largest_moment"] / v["drive_arm"]
    if min(moment(x) for x in angles) < 0.0:
        ctx.warn(
            "boom_rises", "The counterweight is heavier than the boom at some angles, so the empty boom wants to rise."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Luffing boom with counterweight: moment balance",
        version="1.0.0",
        summary="Moment about the boom hinge that a counterweight on the tail leaves over at the lowest and highest boom angle and between them, and the mass that evens out both ends.",
        keywords=(
            "luffing boom counterweight balance moment",
            "boom hinge moment movable counterweight",
            "portal crane boom balancing unbalanced moment",
            "臂架 平衡重 铰点 力矩平衡",
            "门座起重机 活动对重 臂架自重平衡",
            "变幅 不平衡力矩",
        ),
        inputs=(
            positive("boom_mass", "Mass of the boom.", "t", "m_b"),
            positive("boom_center", "Distance of its center of mass from the hinge.", "m", "r_b"),
            optional_zero("head_mass", "Mass that hangs at the boom head at all times.", "t", "m_h", "none"),
            positive("boom_length", "Distance from the hinge to the boom head.", "m", "L"),
            positive("counter_mass", "Mass of the counterweight.", "t", "m_c"),
            positive("counter_arm", "Distance of the counterweight from the hinge.", "m", "r_c"),
            Param(
                "tail_angle",
                "Angle of the counterweight arm above the line that extends the boom to the rear. Positive means below that line.",
                unit="deg",
                symbol="δ",
                default=0.0,
                default_reason="counterweight in line with the boom",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "low_angle", "Lowest boom angle above the level.", unit="deg", symbol="φ_1", hard_min=0.0, hard_max=89.0
            ),
            Param("high_angle", "Highest boom angle.", unit="deg", symbol="φ_2", hard_min=0.0, hard_max=89.0),
            positive("drive_arm", "Smallest lever arm of the luffing drive about the hinge.", "m", "a", required=False),
        ),
        outputs=(
            Output(
                "low_moment", "Moment left over at the lowest angle, positive if the boom wants to sink.", "kN*m", "M_1"
            ),
            Output("high_moment", "The same at the highest angle.", "kN*m", "M_2"),
            Output("largest_moment", "Largest moment left over between both angles, without sign.", "kN*m", "M_m"),
            Output("worst_angle", "Boom angle at this moment.", "deg", "φ_m"),
            Output(
                "unbalanced_share", "This moment over the moment of the boom alone at the lowest angle.", "percent", "η"
            ),
            Output("even_mass", "Counterweight that leaves equal and opposite moments at both angles.", "t", "m_e"),
            Output("drive_force", "Force of the luffing drive for this moment.", "kN", "F"),
        ),
        formulas=(
            "B = (m_b·r_b + m_h·L)·g, C = m_c·r_c·g",
            "M(φ) = B·cos φ − C·cos(φ + δ)",
            "M_1 = M(φ_1), M_2 = M(φ_2), M_m = max |M(φ)| from φ_1 to φ_2",
            "m_e = B·(cos φ_1 + cos φ_2)/{r_c·g·[cos(φ_1 + δ) + cos(φ_2 + δ)]}",
            "η = M_m/(B·cos φ_1), F = M_m/a",
        ),
        assumptions=(
            "The counterweight is fixed to the boom and turns with it about the same hinge.",
            "Ropes and drive have no mass, and friction is left out.",
        ),
        limitations=(
            "A counterweight on its own rocker, joined to the boom by a rod, moves at another angle. This page does not cover it.",
            "Wind, a swinging load and acceleration add to the drive force and often decide it.",
            "The pull of hoist ropes on the boom is not included.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4207", "mechanical/K-4208", "mechanical/K-5108", "mechanical/K-4011"),
        formula=_formula,
    )
)
