"""mechanical/K-4011 — boom lifted off the ground by its luffing ropes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4011"


def _formula(v, ctx):
    length, hold = v["boom_length"], v["rope_point"]
    if hold > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ropes are fixed beyond the end of the boom.",
            hint="Measure the fixing point of the ropes from the boom foot.",
        )
    line = v["boom_mass"] * GRAVITY / length  # kN/m
    head = v["head_mass"] * GRAVITY
    slope = math.atan2(v["mast_height"], hold + v["mast_back"])
    moment = line * length**2 / 2.0 + head * length
    pull = moment / (hold * math.sin(slope))
    foot = line * length + head - pull * math.sin(slope)
    past = length - hold
    over = line * past**2 / 2.0 + head * past
    sag = foot**2 / (2.0 * line) if foot > 0.0 else 0.0
    axial = pull * math.cos(slope)
    result = {
        "rope_angle": math.degrees(slope),
        "rope_pull": pull,
        "axial_force": axial,
        "foot_force": foot,
        "field_moment": sag,
        "hold_moment": over,
        "largest_moment": max(sag, over),
    }
    if foot < 0.0:
        ctx.warn("foot_lifts", "The foot of the boom pulls up on its pin, because the part beyond the ropes is heavy.")
    if v["section_modulus"] is not None and v["section_area"] is not None:
        result["largest_stress"] = max(sag, over) * 1000.0 / v["section_modulus"] + axial * 10.0 / v["section_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Raising a crane boom off the ground",
        version="1.0.0",
        summary="Pull of the luffing ropes, axial force and bending moments in a boom that lies level and is just lifted off its supports.",
        keywords=(
            "crane boom raising from ground",
            "boom erection bending moment level",
            "lattice boom self erection rope force",
            "起臂 工况 弯矩",
            "臂架 水平搁置 起吊 拉索",
            "履带吊 扳起 臂架 受力",
        ),
        inputs=(
            positive("boom_length", "Length of the boom.", "m", "L"),
            positive("boom_mass", "Mass of the boom, spread evenly.", "t", "m_b"),
            optional_zero("head_mass", "Mass at the head: sheaves, hook block, jib.", "t", "m_h", "left out"),
            positive("rope_point", "Fixing point of the ropes from the boom foot.", "m", "a"),
            positive("mast_height", "Head of mast or A-frame above the level of the boom.", "m", "y_A"),
            optional_zero("mast_back", "This head behind the boom foot.", "m", "x_A", "above the foot"),
            positive("section_modulus", "Section modulus of the boom.", "cm**3", "W", required=False),
            positive("section_area", "Area of the chords.", "cm**2", "A", required=False),
        ),
        outputs=(
            Output("rope_angle", "Angle between ropes and boom.", "deg", "β"),
            Output("rope_pull", "Pull of all luffing ropes.", "kN", "S"),
            Output("axial_force", "Compression in the boom from the foot to the ropes.", "kN", "N"),
            Output("foot_force", "Upward force at the boom foot.", "kN", "V"),
            Output("field_moment", "Largest moment between foot and ropes, tension at the bottom.", "kN*m", "M_1"),
            Output("hold_moment", "Moment at the ropes, tension at the top.", "kN*m", "M_2"),
            Output("largest_moment", "Larger of both moments.", "kN*m", "M_max"),
            Output("largest_stress", "Largest stress from this moment and the axial force.", "MPa", "σ"),
        ),
        formulas=(
            "q = m_b·g/L, G = m_h·g, tan β = y_A/(a + x_A)",
            "S = (q·L²/2 + G·L)/(a·sin β), N = S·cos β",
            "V = q·L + G − S·sin β",
            "M_1 = V²/(2·q) for V > 0, M_2 = q·(L − a)²/2 + G·(L − a)",
            "M_max = max(M_1, M_2), σ = M_max/W + N/A",
        ),
        assumptions=(
            "The boom lies level with its foot, and the ropes run in one straight line to the head of the mast.",
            "The motion is slow, so there are no forces from starting.",
        ),
        limitations=(
            "The axial force makes the moment between foot and ropes larger. Check a long boom in the luffing plane too.",
            "Check tipping of the crane over its front edge, since the boom is at its largest radius.",
            "Some booms need a second crane or a folded jib for the first part of the way.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-4003", "mechanical/K-4202", "mechanical/K-7002"),
        formula=_formula,
    )
)
