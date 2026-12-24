"""mechanical/R-9402 — Moments of a box culvert as a closed frame."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-9402"


def _formula(v, ctx):
    span, height = v["span"], v["height"]
    t1, t2, t3 = v["top_thickness"] / 1e3, v["wall_thickness"] / 1e3, v["bottom_thickness"] / 1e3
    if t2 >= span / 2.0 or max(t1, t3) >= height / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a slab or wall is thicker than half of the box.",
            hint="Thicknesses are in mm, span and height in m.",
        )
    weight = v["unit_weight"] * v["dead_factor"]
    top = v["top_load"] + weight * t1
    wall = weight * t2 * (height - (t1 + t3) / 2.0)
    bottom = top + 2.0 * wall / span
    upper, lower = v["side_top"], v["side_bottom"]
    if top <= 0.0 and upper <= 0.0 and lower <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the box has no load.", hint="Enter top_load or the pressure on the walls."
        )
    k1, k2, k3 = t1**3 / span, t2**3 / height, t3**3 / span
    fix_top, fix_bottom = top * span**2 / 12.0, bottom * span**2 / 12.0
    fix_upper = height**2 * (upper / 20.0 + lower / 30.0)
    fix_lower = height**2 * (upper / 30.0 + lower / 20.0)
    # turns of the corners: slabs bend with 2k, a wall with 4k at its own end and 2k from the other end
    a11, a22, a12 = 2.0 * k1 + 4.0 * k2, 2.0 * k3 + 4.0 * k2, -2.0 * k2
    r1, r2 = fix_top - fix_upper, fix_bottom - fix_lower
    det = a11 * a22 - a12**2
    turn1, turn2 = (r1 * a22 - a12 * r2) / det, (a11 * r2 - a12 * r1) / det
    corner1 = fix_top - 2.0 * k1 * turn1
    corner2 = fix_bottom - 2.0 * k3 * turn2
    push1 = height * (2.0 * upper + lower) / 6.0 + (corner1 - corner2) / height
    push2 = height * (upper + lower) / 2.0 - push1

    def wall_moment(y):  # y down from the top corner, pull on the inside above zero
        return push1 * y - upper * y**2 / 2.0 - (lower - upper) * y**3 / (6.0 * height) - corner1

    places = [height * i / 400.0 for i in range(401)]
    inside = max(places, key=wall_moment)
    step = height / 400.0
    while step > 1e-7 * height:
        inside = max((max(inside - step, 0.0), inside, min(inside + step, height)), key=wall_moment)
        step /= 2.0
    face1 = corner1 - top * span / 2.0 * t2 / 2.0 + top * (t2 / 2.0) ** 2 / 2.0
    face2 = corner2 - bottom * span / 2.0 * t2 / 2.0 + bottom * (t2 / 2.0) ** 2 / 2.0
    middle1, middle2 = top * span**2 / 8.0 - corner1, bottom * span**2 / 8.0 - corner2
    if min(corner1, corner2) < 0.0:
        ctx.warn(
            "corner_turns", "At a corner the inside is pulled. Bars at the inside of the corner must be anchored well."
        )
    if min(middle1, middle2) < 0.0:
        ctx.warn(
            "slab_bends_up",
            "A slab is pulled on the outside at midspan. Check the case with the least side pressure as well.",
        )
    return {
        "top_corner": corner1,
        "bottom_corner": corner2,
        "top_middle": middle1,
        "bottom_middle": middle2,
        "wall_moment": wall_moment(inside),
        "wall_place": inside,
        "top_face": face1,
        "bottom_face": face2,
        "top_shear": top * (span - t2) / 2.0,
        "bottom_shear": bottom * (span - t2) / 2.0,
        "top_axial": push1,
        "bottom_axial": push2,
        "wall_axial": bottom * span / 2.0,
        "top_total": top,
        "bottom_pressure": bottom,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a box culvert as a closed frame",
        version="1.0.0",
        summary="Moments, shear forces and axial forces of a box culvert with one cell under earth, traffic and water, as a closed frame on even ground pressure, from statics and beam theory.",
        keywords=(
            "box culvert",
            "closed frame",
            "earth pressure",
            "culvert",
            "utility tunnel",
            "underpass",
            "箱涵",
            "闭合框架",
            "管廊",
            "地下通道",
            "土压力",
            "内力计算",
        ),
        inputs=(
            positive("span", "Width of the box between the centre lines of the walls.", "m", "L"),
            positive("height", "Height between the centre lines of the slabs.", "m", "H"),
            positive("top_thickness", "Thickness of the top slab.", "mm", "t_1"),
            positive("wall_thickness", "Thickness of the walls.", "mm", "t_2"),
            positive("bottom_thickness", "Thickness of the bottom slab.", "mm", "t_3"),
            not_negative(
                "top_load", "Design load on the top slab from earth and traffic, without the slab itself.", "kPa", "q_t"
            ),
            not_negative(
                "side_top",
                "Design pressure on the walls at the centre line of the top slab, from earth, water and traffic.",
                "kPa",
                "p_1",
            ),
            not_negative(
                "side_bottom",
                "The same at the centre line of the bottom slab. Take off water inside the box.",
                "kPa",
                "p_2",
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_factor",
                "Partial factor of the weight of the box.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=0.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("top_corner", "Moment at the top corners. Above zero the outside is pulled.", "kN*m/m", "M_1"),
            Output("bottom_corner", "Moment at the bottom corners. Above zero the outside is pulled.", "kN*m/m", "M_2"),
            Output(
                "top_middle", "Moment in the middle of the top slab. Above zero the inside is pulled.", "kN*m/m", "M_3"
            ),
            Output(
                "bottom_middle",
                "Moment in the middle of the bottom slab. Above zero the inside is pulled.",
                "kN*m/m",
                "M_4",
            ),
            Output("wall_moment", "Largest moment in the walls. Above zero the inside is pulled.", "kN*m/m", "M_5"),
            Output("wall_place", "Its place below the centre line of the top slab.", "m", "y_5"),
            Output("top_face", "Moment of the top slab at the face of the wall.", "kN*m/m", "M_1f"),
            Output("bottom_face", "Moment of the bottom slab at the face of the wall.", "kN*m/m", "M_2f"),
            Output("top_shear", "Shear force of the top slab at the face of the wall.", "kN/m", "V_1"),
            Output("bottom_shear", "Shear force of the bottom slab at the face of the wall.", "kN/m", "V_2"),
            Output("top_axial", "Push in the top slab.", "kN/m", "N_1"),
            Output("bottom_axial", "Push in the bottom slab.", "kN/m", "N_2"),
            Output("wall_axial", "Push at the foot of the walls.", "kN/m", "N_3"),
            Output("top_total", "Load on the top slab with its weight.", "kPa", "q_1"),
            Output("bottom_pressure", "Ground pressure that bends the bottom slab.", "kPa", "q_3"),
        ),
        formulas=(
            "q_1 = q_t + γ_G·γ·t_1, q_3 = q_1 + 2·G_w/L, G_w = γ_G·γ·t_2·[H − (t_1 + t_3)/2]",
            "k_1 = t_1³/L, k_2 = t_2³/H, k_3 = t_3³/L",
            "M_1 = q_1·L²/12 − 2·k_1·φ_1 = H²·(p_1/20 + p_2/30) + k_2·(4·φ_1 − 2·φ_2)",
            "M_2 = q_3·L²/12 − 2·k_3·φ_2 = H²·(p_1/30 + p_2/20) + k_2·(4·φ_2 − 2·φ_1)",
            "M_3 = q_1·L²/8 − M_1, M_4 = q_3·L²/8 − M_2",
            "N_1 = H·(2·p_1 + p_2)/6 + (M_1 − M_2)/H, N_2 = H·(p_1 + p_2)/2 − N_1, N_3 = q_3·L/2",
            "M(y) = N_1·y − p_1·y²/2 − (p_2 − p_1)·y³/(6·H) − M_1, M_5 = max M(y)",
            "M_1f = M_1 − q_1·L·t_2/4 + q_1·t_2²/8, M_2f in the same way with q_3",
            "V_1 = q_1·(L − t_2)/2, V_2 = q_3·(L − t_2)/2",
        ),
        assumptions=(
            "A strip of 1 m along the culvert, the same load on both sides, sections without cracks and one kind of concrete.",
            "The ground under the box pushes up evenly. The weight of the bottom slab goes straight into the ground.",
            "Thickenings at the corners are left out.",
        ),
        limitations=(
            "Not a code calculation. The loads, their factors and the way traffic spreads through the soil come from your code.",
            "Run the case with the least side pressure too: it gives the largest moments in the middle of the slabs.",
            "On hard ground the pressure gathers under the walls. The bottom slab then gets smaller moments in the middle, and the even pressure is on the safe side.",
            "Water inside pushes the walls out. Take its pressure off the side pressure; the result must stay above zero.",
            "Round pipes are not covered.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-9101",
            "mechanical/R-1407",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
