"""mechanical/J-1307 — moment of a wall at its joint with a floor (Eurocode 6, Annex C)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, missing

CALC_ID = "mechanical/J-1307"


def _stiffness(end: str, modulus: float, thickness: float, length: float) -> float:
    """n·E·I/L for a strip one metre wide, in kN·m."""
    return (4.0 if end == "fixed" else 3.0) * modulus * thickness**3 / 12.0 / length / 1e6


def _end_moment(end: str, load: float, span: float) -> float:
    return load * span**2 / (12.0 if end == "fixed" else 8.0)


def _both(v, first: str, second: str, text: str) -> bool:
    if (v[first] is None) != (v[second] is None):
        raise missing(CALC_ID, f"{text} needs its thickness and its length.", f"Give {first} and {second}, or neither.")
    return v[first] is not None


def _formula(v, ctx):
    thickness, force = v["wall_thickness"], v["vertical_force"]
    wall = _stiffness(v["wall_end"], v["wall_modulus"], thickness, v["wall_height"])
    walls = wall
    if _both(v, "other_wall_thickness", "other_wall_height", "the other wall"):
        modulus = v["other_wall_modulus"] or v["wall_modulus"]
        walls += _stiffness(v["other_wall_end"], modulus, v["other_wall_thickness"], v["other_wall_height"])
    floors = _stiffness(v["floor_end"], v["floor_modulus"], v["floor_thickness"], v["floor_span"])
    turning = _end_moment(v["floor_end"], v["floor_load"], v["floor_span"])
    if _both(v, "opposite_floor_thickness", "opposite_floor_span", "the opposite floor"):
        span, end = v["opposite_floor_span"], v["opposite_floor_end"]
        floors += _stiffness(end, v["floor_modulus"], v["opposite_floor_thickness"], span)
        turning -= _end_moment(end, v["opposite_floor_load"], span)
    ratio = min(floors / walls, 2.0)
    full, reduction = wall / (walls + floors) * abs(turning), 1.0 - ratio / 4.0
    offset = 1000.0 * reduction * full / force
    if offset > 0.45 * thickness:
        bearing = force / v["strength"]
        if bearing <= 0.1 * thickness:
            offset = min(offset, (thickness - bearing) / 2.0)
            ctx.warn("edge_bearing", "The joint opens: the eccentricity is that of a strip at the face of the wall.")
        else:
            ctx.warn("large_eccentricity", "The eccentricity is above 0.45 of the thickness: the joint does not work.")
    return {
        "moment": force * offset / 1000.0,
        "eccentricity": offset,
        "relative_eccentricity": offset / thickness,
        "full_moment": full,
        "reduction": reduction,
        "stiffness_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moment of a wall at its joint with a floor (Eurocode 6, Annex C)",
        version="1.0.0",
        summary="Moment and eccentricity that concrete floors bring into a masonry wall at their joint, by sharing the end moments of the floors by stiffness.",
        keywords=(
            "wall floor joint",
            "joint moment",
            "eccentricity from floor",
            "Annex C",
            "frame analysis",
            "墙与楼板节点",
            "节点弯矩",
            "楼板偏心",
            "偏心距",
            "附录C",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "wall_thickness",
                "Thickness of the wall that is checked. For a cavity wall the leaf that carries load.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Clear height of that wall.",
                unit="m",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_modulus",
                "Elastic modulus of the wall, for example 1000·f_k (mechanical/J-1106).",
                unit="MPa",
                symbol="E_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_end",
                "Far end of that wall: fixed, or hinged if it takes no moment.",
                kind="choice",
                choices=("fixed", "hinged"),
                required=False,
                default="fixed",
                default_reason="what the code assumes unless the end is known to turn",
            ),
            Param(
                "other_wall_thickness",
                "Thickness of the wall on the other side of the floor. Leave out at a roof.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_wall_height",
                "Clear height of the other wall.",
                unit="m",
                symbol="h_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_wall_modulus",
                "Elastic modulus of the other wall. Without it the same as the first.",
                unit="MPa",
                symbol="E_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_wall_end",
                "Far end of the other wall: fixed, or hinged if it takes no moment.",
                kind="choice",
                choices=("fixed", "hinged"),
                required=False,
                default="fixed",
                default_reason="what the code assumes unless the end is known to turn",
            ),
            Param(
                "floor_thickness",
                "Thickness of the concrete floor.",
                unit="mm",
                symbol="t_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_span", "Clear span of the floor.", unit="m", symbol="l_3", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "floor_modulus",
                "Elastic modulus of the floors.",
                unit="MPa",
                symbol="E_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("floor_load", "Design load of the floor.", unit="kPa", symbol="w_3", hard_min=0.0),
            Param(
                "floor_end",
                "Far end of the floor: fixed, or hinged if it takes no moment.",
                kind="choice",
                choices=("fixed", "hinged"),
                required=False,
                default="fixed",
                default_reason="what the code assumes unless the end is known to turn",
            ),
            Param(
                "opposite_floor_thickness",
                "Thickness of a floor on the opposite side of the wall.",
                unit="mm",
                symbol="t_4",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opposite_floor_span",
                "Clear span of that floor.",
                unit="m",
                symbol="l_4",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opposite_floor_load",
                "Design load of that floor.",
                unit="kPa",
                symbol="w_4",
                required=False,
                default=0.0,
                default_reason="no load",
                hard_min=0.0,
            ),
            Param(
                "opposite_floor_end",
                "Far end of that floor: fixed, or hinged if it takes no moment.",
                kind="choice",
                choices=("fixed", "hinged"),
                required=False,
                default="fixed",
                default_reason="what the code assumes unless the end is known to turn",
            ),
            Param(
                "vertical_force",
                "Design load per metre of the wall at the joint.",
                unit="kN/m",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
        ),
        outputs=(
            Output("moment", "Moment per metre in the wall for the design.", "kN", "M_d"),
            Output("eccentricity", "Eccentricity for the design.", "mm", "e"),
            Output("relative_eccentricity", "Eccentricity over the thickness.", "1", "e/t"),
            Output("full_moment", "Moment for a rigid joint.", "kN", "M_1"),
            Output("reduction", "Factor for the joint that gives way.", "1", "η"),
            Output("stiffness_ratio", "Stiffness of the floors over that of the walls, at most 2.", "1", "k_m"),
        ),
        formulas=(
            "K_i = n_i·E_i·I_i/L_i, I_i = t_i³/12, n = 4, or 3 with a hinged far end",
            "m_i = w_i·l_i²/(4·(n_i − 1))",
            "M_1 = K_1/(K_1 + K_2 + K_3 + K_4)·|m_3 − m_4|",
            "k_m = (K_3 + K_4)/(K_1 + K_2) ≤ 2, η = 1 − k_m/4",
            "e = η·M_1/N_Ed, M_d = N_Ed·e",
            "e > 0.45·t: e = (t − N_Ed/f_d)/2 for N_Ed/f_d ≤ 0.1·t",
        ),
        assumptions=(
            "Sections are not cracked and the materials are elastic.",
            "The floors rest on the full thickness of the wall.",
        ),
        limitations=(
            EC_SCOPE,
            "Not for timber floors on joists.",
            "A floor on part of the thickness has its own equations in Annex C, (6); they are not used here.",
            "Annex C is informative; your National Annex may replace it.",
            "Wind and the initial eccentricity come on top (mechanical/J-2401).",
        ),
        sources=(
            en1996("Annex C", "Equations C.1 and C.2, figure C.1, and the strip at the face of the wall in (5)."),
        ),
        related=(
            "mechanical/J-1106",
            "mechanical/J-1308",
            "mechanical/J-2401",
            "mechanical/J-1304",
        ),
        formula=_formula,
    )
)
