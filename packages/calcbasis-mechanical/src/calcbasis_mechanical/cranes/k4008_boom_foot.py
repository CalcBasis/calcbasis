"""mechanical/K-4008 — tapered foot section of a lattice boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4008"


def _formula(v, ctx):
    wide, foot = v["section_width"], v["foot_width"]
    high, low = v["section_height"], v["foot_height"]
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the foot is higher than the section it belongs to.",
            hint="The foot height must be between 0 and the height of the full section.",
        )
    push, side, shear = v["compression"], v["foot_moment"], v["side_shear"]
    length = v["taper_length"]
    across, upward = (wide - foot) / (2.0 * length), (high - low) / (2.0 * length)
    stretch = math.sqrt(1.0 + across**2 + upward**2)
    start = abs(side - shear * length)
    axial = push / 4.0 + max(start / (2.0 * wide), side / (2.0 * foot))
    knuckle = push / 4.0 + start / (2.0 * wide)
    chord = axial * stretch
    result = {
        "largest_pin": push / 2.0 + side / foot,
        "least_pin": push / 2.0 - side / foot,
        "chord_force": chord,
        "chord_angle": math.degrees(math.atan(math.hypot(across, upward))),
        "knuckle_across": knuckle * abs(across),
        "knuckle_upward": knuckle * upward,
        "batten_moment": shear * v["batten_distance"] / 4.0,
        "batten_shear": shear * v["batten_distance"] / (2.0 * min(wide, foot)),
    }
    if result["least_pin"] < 0.0:
        ctx.warn("pin_pulls", "One foot pin gets a pull. The pin and its lugs must hold in both directions.")
    if v["chord_area"] is not None:
        result["chord_stress"] = chord * 10.0 / v["chord_area"]
    if v["batten_modulus"] is not None:
        result["batten_stress"] = result["batten_moment"] * 1000.0 / v["batten_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lattice boom foot section",
        version="1.0.0",
        summary="Forces in the two foot pins and the four chords of the tapered foot section of a lattice boom, the sideways forces where the chords bend, and the moment in its batten plates.",
        keywords=(
            "lattice boom foot section chord force",
            "boom butt taper pin load",
            "batten plate boom foot moment",
            "桁架臂 臂根节 弦杆内力",
            "臂架根部铰点 受力 缀板",
            "变截面 臂头节 弦杆折点",
        ),
        inputs=(
            positive("compression", "Compression along the boom.", "kN", "N"),
            optional_zero("foot_moment", "Sideways moment at the foot pins.", "kN*m", "M", "no side load"),
            optional_zero("side_shear", "Sideways shear force in this section.", "kN", "Q", "no side load"),
            positive("section_width", "Distance between the chords across, in the full section.", "m", "B"),
            positive("foot_width", "Distance between the two foot pins.", "m", "B_f"),
            positive("section_height", "Distance between the chords in height, in the full section.", "m", "H"),
            optional_zero(
                "foot_height",
                "Distance between the chords in height at the foot.",
                "m",
                "H_f",
                "chords meet at the pin",
            ),
            positive("taper_length", "Length of the tapered part along the boom.", "m", "l"),
            optional_zero(
                "batten_distance",
                "Distance between batten plates along the boom.",
                "m",
                "a",
                "lacing instead of battens",
            ),
            positive("chord_area", "Area of one chord.", "cm**2", "A", required=False),
            positive("batten_modulus", "Section modulus of one batten plate.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("largest_pin", "Largest force along the boom on a foot pin.", "kN", "P_1"),
            Output("least_pin", "Force on the other pin.", "kN", "P_2"),
            Output("chord_force", "Largest force in a chord of the tapered part.", "kN", "S"),
            Output("chord_angle", "Angle between chord and boom axis.", "deg", "α"),
            Output("knuckle_across", "Force across the boom where a chord bends.", "kN", "K_1"),
            Output("knuckle_upward", "Force in height where a chord bends.", "kN", "K_2"),
            Output("batten_moment", "Moment at the end of a batten plate.", "kN*m", "M_b"),
            Output("batten_shear", "Shear force in a batten plate.", "kN", "V_b"),
            Output("chord_stress", "Stress in the chord with the largest force.", "MPa", "σ_1"),
            Output("batten_stress", "Bending stress at the end of a batten plate.", "MPa", "σ_2"),
        ),
        formulas=(
            "P_1 = N/2 + M/B_f, P_2 = N/2 − M/B_f, M_0 = |M − Q·l|",
            "u = (B − B_f)/(2·l), w = (H − H_f)/(2·l), tan α = √(u² + w²)",
            "S = [N/4 + max(M_0/(2·B), M/(2·B_f))]·√(1 + u² + w²)",
            "K_1 = [N/4 + M_0/(2·B)]·|u|, K_2 = [N/4 + M_0/(2·B)]·w",
            "M_b = Q·a/4, V_b = Q·a/[2·min(B, B_f)]",
            "σ_1 = S/A, σ_2 = M_b/W",
        ),
        assumptions=(
            "Four equal chords share the compression evenly, and the side moment loads them as a pair on each side.",
            "The upper and the lower face each take half of the sideways shear force.",
            "Battened chords have no moment halfway between two battens.",
        ),
        limitations=(
            "The slanted chords take part of the shear force. Leaving this out gives too much in the battens.",
            "Check the chords between battens for buckling together with their own bending.",
            "The place where the chords bend needs a frame or cross members for the forces across the boom.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-4002", "mechanical/K-4004", "mechanical/K-2406"),
        formula=_formula,
    )
)
