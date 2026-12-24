"""mechanical/K-5107 — luffing jib of a tower crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5107"


def _formula(v, ctx):
    length, hold = v["jib_length"], v["rope_point"]
    if hold > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the luffing rope is fixed beyond the end of the jib.",
            hint="Measure the fixing point of the rope from the jib foot.",
        )
    angle = math.radians(v["jib_angle"])
    cos, sin = math.cos(angle), math.sin(angle)
    dx, dy = -v["head_back"] - hold * cos, v["head_height"] - hold * sin
    reach = math.hypot(dx, dy)
    # Pull across the jib (upward) and along it (toward the foot) for one unit of rope pull.
    across = (-dx * sin + dy * cos) / reach
    along = -(dx * cos + dy * sin) / reach
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    own = v["jib_mass"] * GRAVITY
    line = own * cos / length
    pull = (load * length + own * length / 2.0) * cos / (hold * across)
    foot = (load + own) * cos - pull * across
    field = foot**2 / (2.0 * line) if foot > 0.0 else 0.0
    past = length - hold
    over = load * cos * past + line * past**2 / 2.0
    axial = (load + own) * sin + v["hoist_pull"] + pull * along
    offset = v["foot_offset"]
    arm = length * cos + offset
    back = v["ballast_mass"] * GRAVITY * v["ballast_radius"]
    jib = own * (length * cos / 2.0 + offset)
    result = {
        "radius": arm,
        "rope_angle": math.degrees(math.atan2(across, along)),
        "rope_pull": pull,
        "foot_axial": axial,
        "foot_across": foot,
        "field_moment": field,
        "hold_moment": over,
        "loaded_moment": load * arm + jib - back,
        "empty_moment": jib - back,
        "vertical_force": load + own + v["ballast_mass"] * GRAVITY,
    }
    if v["section_modulus"] is not None and v["section_area"] is not None:
        result["largest_stress"] = max(field, over) * 1000.0 / v["section_modulus"] + axial * 10.0 / v["section_area"]
    if foot < 0.0:
        ctx.warn("foot_lifts", "The jib foot is pressed down by the part beyond the rope. Check the pin for this.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Luffing jib of a tower crane",
        version="1.0.0",
        summary="Pull of the luffing ropes, compression and bending in the jib of a luffing tower crane, and the moment on the slewing ring with and without load.",
        keywords=(
            "luffing jib tower crane forces",
            "luffing rope pull tower crane",
            "luffer jib compression bending",
            "动臂塔机 臂架 受力",
            "动臂式塔吊 变幅绳 拉力",
            "动臂塔机 回转支承 力矩",
        ),
        inputs=(
            positive("jib_length", "Length of the jib from its foot to its head.", "m", "L"),
            Param("jib_angle", "Jib angle above the ground.", unit="deg", symbol="θ", hard_min=0.0, hard_max=88.0),
            positive("rope_point", "Fixing point of the luffing ropes from the jib foot.", "m", "a"),
            positive("head_height", "Head of the A-frame above the jib foot.", "m", "h"),
            optional_zero("head_back", "This head behind the jib foot.", "m", "x_h", "above the foot"),
            positive("jib_mass", "Mass of the jib, spread evenly.", "t", "m_b"),
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            optional_zero("hoist_pull", "Pull of the hoist rope along the jib.", "kN", "S_h", "left out"),
            Param(
                "foot_offset",
                "Jib foot ahead of the slewing axis.",
                unit="m",
                symbol="e",
                default=0.0,
                default_reason="on the axis",
            ),
            optional_zero(
                "ballast_mass", "Mass of counterweight and machines behind the axis.", "t", "m_c", "left out"
            ),
            optional_zero("ballast_radius", "Its radius behind the axis.", "m", "x_c", "on the axis"),
            positive(
                "section_modulus", "Section modulus of the jib for bending up and down.", "cm**3", "W", required=False
            ),
            positive("section_area", "Area of the chords.", "cm**2", "A", required=False),
        ),
        outputs=(
            Output("radius", "Radius of the hook from the slewing axis.", "m", "R"),
            Output("rope_angle", "Angle between ropes and jib.", "deg", "β"),
            Output("rope_pull", "Pull of all luffing ropes.", "kN", "S"),
            Output("foot_axial", "Compression at the jib foot.", "kN", "N"),
            Output("foot_across", "Force at the jib foot across the jib, upward.", "kN", "Q"),
            Output("field_moment", "Largest moment between foot and ropes.", "kN*m", "M_1"),
            Output("hold_moment", "Moment at the ropes, tension at the top.", "kN*m", "M_2"),
            Output("largest_stress", "Largest stress from moment and compression.", "MPa", "σ"),
            Output("loaded_moment", "Moment on the slewing ring with load. Positive: forward.", "kN*m", "M_L"),
            Output("empty_moment", "Moment without load.", "kN*m", "M_0"),
            Output("vertical_force", "Weight of these parts and the load.", "kN", "V"),
        ),
        formulas=(
            "F = φ·m_Q·g, G = m_b·g, β: angle between the jib and the line from the rope point to the A-frame head",
            "S = (F·L + G·L/2)·cos θ/(a·sin β), Q = (F + G)·cos θ − S·sin β",
            "N = (F + G)·sin θ + S_h + S·cos β",
            "M_1 = Q²·L/(2·G·cos θ) for Q > 0, M_2 = [F·c + G·c²/(2·L)]·cos θ, c = L − a",
            "R = L·cos θ + e, M_0 = G·(L·cos θ/2 + e) − m_c·g·x_c, M_L = F·R + M_0",
            "σ = max(M_1, M_2)/W + N/A",
        ),
        assumptions=(
            "The hoist rope runs along the axis of the jib, so it adds compression but no bending.",
            "The weight of the jib is spread evenly over its length.",
        ),
        limitations=(
            "Compression makes the bending moment larger. Check buckling in both planes as well.",
            "Wind from the front can throw a steep jib backward. The ropes cannot hold it, so check the back stop.",
            "Side forces from wind and slewing are left out.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-4003", "mechanical/K-4202", "mechanical/K-5108"),
        formula=_formula,
    )
)
