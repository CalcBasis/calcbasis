"""mechanical/K-3110 — torsion of a crane girder from a walkway, pipes and a cabinet at its side."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3110"


def _formula(v, ctx):
    span, place, area, wall = v["span"], v["cabinet_place"], v["enclosed_area"], v["wall"]
    if v["cabinet_mass"] > 0.0 and place is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the place of the cabinet is missing.", hint="Enter cabinet_place."
        )
    place = 0.5 * span if place is None else place
    if place > span:
        raise CalcError("invalid_value", f"{CALC_ID}: the cabinet lies outside the span.", hint="Lower cabinet_place.")
    walkway = v["walkway_mass"] / 1000.0 * GRAVITY + v["people_load"]
    pipes = v["pipe_mass"] / 1000.0 * GRAVITY
    cabinet = v["cabinet_mass"] * GRAVITY
    line = walkway * v["walkway_lever"] + pipes * v["pipe_lever"]  # kN·m/m
    point = cabinet * v["cabinet_lever"]
    first = line * span / 2.0 + point * (span - place) / span
    before = first - line * place
    second = before - point - line * (span - place)
    most = max(abs(x) for x in (first, before, before - point, second))
    near = min(place, span - place)
    out = {
        "line_torque": line,
        "first_torque": first,
        "second_torque": -second,
        "largest_torque": most,
        "shear_flow": most / (2.0 * area),
        "shear_stress": most / (2.0 * area) / wall,
        "extra_moment": (walkway + pipes) * span**2 / 8.0 + cabinet * near / 2.0,
    }
    if v["torsion_constant"] is not None:
        stiff = v["shear_modulus"] * v["torsion_constant"] * 0.01  # kN·m²
        twist = (line * span**2 / 8.0 + point * near / 2.0) / stiff
        out["twist"] = twist * 1000.0
        if v["rail_height"] is not None:
            out["rail_shift"] = twist * v["rail_height"] * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Side loads on a crane girder: torsion",
        version="1.0.0",
        summary="Torsion of a box girder from a walkway, people, pipes and a cabinet at its side, with the shear stress, the twist at midspan, the sideways shift of the rail and the extra bending moment.",
        keywords=(
            "walkway on one side of crane girder torsion",
            "side loads twist box girder",
            "electrical cabinet on crane girder torque",
            "rail shift from girder twist",
            "主梁 走台 偏心 扭矩",
            "主梁 一侧 电气柜 附加 扭转",
            "走台 栏杆 管线 支架 主梁 受扭",
        ),
        inputs=(
            positive("span", "Span of the girder.", "m", "l"),
            optional_zero(
                "walkway_mass",
                "Mass of walkway, hand rail and brackets for each metre.",
                "kg/m",
                "m_w",
                "no walkway given",
            ),
            optional_zero(
                "people_load", "Load of people and tools on the walkway for each metre.", "kN/m", "p", "empty walkway"
            ),
            Param(
                "walkway_lever",
                "Distance of the middle of the walkway from the vertical axis of the box.",
                unit="m",
                symbol="e_w",
                default=0.0,
                default_reason="no walkway given",
            ),
            optional_zero(
                "pipe_mass", "Mass of pipes, cables and their brackets for each metre.", "kg/m", "m_p", "no pipes given"
            ),
            Param(
                "pipe_lever",
                "Distance of the pipes from the axis. Negative on the other side.",
                unit="m",
                symbol="e_p",
                default=0.0,
                default_reason="no pipes given",
            ),
            optional_zero(
                "cabinet_mass", "Mass of one heavy part, such as a cabinet or a drive.", "t", "m_k", "no cabinet given"
            ),
            Param(
                "cabinet_lever",
                "Distance of this part from the axis. Negative on the other side.",
                unit="m",
                symbol="e_k",
                default=0.0,
                default_reason="no cabinet given",
            ),
            Param(
                "cabinet_place",
                "Distance of this part from the first support.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            positive("enclosed_area", "Area inside the middle lines of the four plates.", "m**2", "A_m"),
            positive("wall", "Thickness of the thinnest plate of the box.", "mm", "t"),
            positive("torsion_constant", "Torsion constant of the box.", "cm**4", "J", required=False),
            positive(
                "rail_height", "Height of the top of the rail above the axis of twist.", "m", "h_r", required=False
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="GPa",
                symbol="G",
                default=81.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=160.0,
            ),
        ),
        outputs=(
            Output("line_torque", "Torque for each metre.", "kN*m/m", "t_q"),
            Output("first_torque", "Torque at the first support.", "kN*m", "T_1"),
            Output("second_torque", "Torque at the second support.", "kN*m", "T_2"),
            Output("largest_torque", "Largest torque in the girder.", "kN*m", "T"),
            Output("shear_flow", "Shear flow around the box.", "kN/m", "q_s"),
            Output("shear_stress", "Shear stress in the thinnest plate.", "MPa", "τ"),
            Output("twist", "Twist at midspan.", "mrad", "φ"),
            Output("rail_shift", "Sideways shift of the rail at midspan.", "mm", "u"),
            Output("extra_moment", "Extra bending moment at midspan from the side loads.", "kN*m", "M"),
        ),
        formulas=(
            "t_q = (m_w·g + p)·e_w + m_p·g·e_p, T_k = m_k·g·e_k",
            "T_1 = t_q·l/2 + T_k·(l − a)/l, T_2 = t_q·l/2 + T_k·a/l",
            "T = max |T_1 − t_q·x − T_k(x > a)|",
            "q_s = T/(2·A_m), τ = q_s/t",
            "φ = [t_q·l²/8 + T_k·min(a, l − a)/2]/(G·J), u = φ·h_r",
            "M = [(m_w + m_p)·g + p]·l²/8 + m_k·g·min(a, l − a)/2",
        ),
        assumptions=(
            "The end carriages hold both ends of the girder against twist.",
            "Diaphragms keep the shape of the box, so the torque runs around it as shear flow.",
            "The box is the same over the whole span.",
        ),
        limitations=(
            "Only the side loads are included. Add the torque of the wheel loads on an offset rail and of the side forces.",
            "Local bending of the web at the brackets is left out. Put the brackets at the diaphragms.",
            "Not for open sections such as an I-beam. They twist far more.",
            "The load on walkways comes from the code of your country.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3011",
            "mechanical/K-3007",
            "mechanical/K-8101",
            "mechanical/K-3412",
        ),
        formula=_formula,
    )
)
