"""mechanical/R-9301 — Concrete dome: shell forces and edge moment (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    statics,
)
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9301"


def _formula(v, ctx):
    base, rise, thick = v["base_radius"], v["rise"], v["thickness"] / 1000.0
    if rise > base * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the dome is higher than half a ball.",
            hint="rise goes from the edge to the top.",
        )
    if v["thickness"] < 50.0:
        ctx.warn("thin_shell", "A concrete shell must be 50 mm thick at least (3.3.2).")
    radius = (base**2 + rise**2) / (2.0 * rise)
    angle = math.atan2(base, radius - rise)
    sin, cos = math.sin(angle), math.cos(angle)
    length = 0.76 * math.sqrt(thick * radius)
    if length >= radius * angle / 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the dome is too flat or too thick. The bending of the edge reaches to the top.",
            hint="The rule needs C_a below a third of the arc from the top to the edge (5.1.1). Shallow shells have other formulas (5.1.4).",
        )
    dead, live = v["shell_load"], v["plan_load"]
    if dead + live <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the dome has no load.", hint="Enter shell_load or plan_load.")
    meridian = -radius * (dead / (1.0 + cos) + live / 2.0)
    normal = dead * cos + live * cos**2
    hoop = -radius * (normal + meridian / radius)
    thrust = -meridian * cos
    # displacement and turn of the edge, times E_c; the equations of appendix A.1.1
    move = hoop * radius * sin / thick
    a11 = -12.0 * length / thick**3
    a12 = 6.0 * length**2 * sin / thick**3
    a22 = -6.0 * length**3 * sin**2 / thick**3
    result = {}
    if v["edge"] == "hinged":
        moment, push = 0.0, -move / a22
    else:
        b11, b22, given = a11, a22, -move
        if v["edge"] == "ring":
            if v["ring_width"] is None or v["ring_height"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a ring beam needs ring_width and ring_height.",
                    hint="Enter both in mm.",
                )
            section = v["ring_width"] * v["ring_height"] / 1e6
            inertia = section * (v["ring_height"] / 1000.0) ** 2 / 12.0
            b11 -= base**2 / inertia
            b22 -= base**2 / section
            given += base**2 / section * (thrust - v["ring_prestress"] / base)
        push = given / (b22 - a12**2 / b11)
        moment = -a12 * push / b11
    largest, place = abs(moment), 0.0
    steps = 400
    for i in range(1, steps + 1):
        x = 3.0 * i / steps
        value = math.exp(-x) * (moment * (math.cos(x) + math.sin(x)) - length * push * sin * math.sin(x))
        if abs(value) > largest * (1.0 + 1e-12):
            largest, place = abs(value), x * length
    edge_hoop = hoop - 2.0 * radius / length * (-moment / length + push * sin)
    result.update(
        {
            "meridian_force": meridian,
            "hoop_force": hoop,
            "top_force": -radius * (dead + live) / 2.0,
            "edge_moment": moment,
            "largest_moment": largest,
            "moment_place": place,
            "edge_hoop_force": edge_hoop,
            "thrust": thrust + push,
            "shell_radius": radius,
            "edge_angle": math.degrees(angle),
            "edge_length": length,
            "meridian_stress": meridian / thick / 1000.0,
        }
    )
    if v["edge"] == "ring":
        result["ring_force"] = (thrust + push) * base
        result["ring_moment"] = -moment * base
    if hoop > 0.0:
        ctx.warn("hoop_tension", "The lower part of the dome is under hoop tension. It needs hoop bars there.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete dome: shell forces and edge moment (JGJ 22)",
        version="1.0.0",
        summary="Membrane forces of a closed spherical concrete dome under its own weight and an even load, the bending near its edge, and the force in its ring beam, for a hinged edge, a fixed edge or a ring beam, to JGJ 22.",
        keywords=(
            "dome",
            "spherical shell",
            "membrane theory",
            "edge moment",
            "ring beam",
            "thin shell",
            "球壳",
            "旋转壳",
            "薄膜内力",
            "边缘弯矩",
            "外环梁",
            "薄壳",
            "JGJ 22",
        ),
        inputs=(
            positive("base_radius", "Radius of the edge circle.", "m", "r_a"),
            positive("rise", "Height of the dome from its edge to its top.", "m", "f"),
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            not_negative("shell_load", "Load per area of the shell, such as its own weight.", "kPa", "g"),
            zero(
                "plan_load", "Even load per area of the ground plan, such as snow.", "kPa", "p", "no snow or live load"
            ),
            Param(
                "edge",
                "hinged: held in place but free to turn. fixed: cannot move or turn. ring: rests on a ring beam that can slide.",
                kind="choice",
                choices=("hinged", "fixed", "ring"),
            ),
            positive("ring_width", "Width of the ring beam.", "mm", "b_a", False),
            positive("ring_height", "Height of the ring beam.", "mm", "h_a", False),
            zero(
                "ring_prestress",
                "Effective prestressing force in the ring beam.",
                "kN",
                "P_a",
                "no tendons in the ring",
            ),
        ),
        outputs=(
            Output("meridian_force", "Membrane force along the meridian at the edge.", "kN/m", "n_φ"),
            Output("hoop_force", "Membrane hoop force at the edge.", "kN/m", "n_θ"),
            Output("top_force", "Membrane force at the top, the same in all directions.", "kN/m", "n_0"),
            Output("edge_moment", "Moment of the shell at its edge.", "kN*m/m", "m_a"),
            Output("largest_moment", "Largest moment near the edge, without its sign.", "kN*m/m", "m_max"),
            Output("moment_place", "Distance of this moment from the edge.", "m", "s_m"),
            Output("edge_hoop_force", "Hoop force at the edge with the bending of the edge.", "kN/m", "n_θa"),
            Output("thrust", "Horizontal push of the shell on its support.", "kN/m", "n_h"),
            Output("ring_force", "Tension in the ring beam, before the prestress.", "kN", "N_ba"),
            Output("ring_moment", "Moment in the ring beam, positive with tension at the bottom.", "kN*m", "M_ba"),
            Output("shell_radius", "Radius of the ball.", "m", "r_s"),
            Output("edge_angle", "Angle of the shell at the edge.", "deg", "φ_a"),
            Output("edge_length", "Characteristic length of the edge bending.", "m", "C_a"),
            Output("meridian_stress", "Compressive stress along the meridian at the edge.", "MPa", "σ_φ"),
        ),
        formulas=(
            "r_s = (r_a² + f²)/(2·f), C_a = 0.76·√(t·r_s) < r_s·φ_a/3",
            "n_φ = −r_s·(g/(1 + cos(φ_a)) + p/2), n_θ = −r_s·(g·cos(φ_a) + p·cos²(φ_a) + n_φ/r_s)",
            "m(s) = m_a·η_3 − C_a·n·sin(φ_a)·η_2, η_2 = e^(−s/C_a)·sin(s/C_a), η_3 = η_2 + e^(−s/C_a)·cos(s/C_a)",
            "−12·C_a·m_a + 6·C_a²·sin(φ_a)·n = turn of the support, times E_c·t³",
            "6·C_a²·sin(φ_a)·m_a − 6·C_a³·sin²(φ_a)·n + n_θ·r_s·t²·sin(φ_a) = shift of the support, times E_c·t³",
            "Ring beam: shift r_a²/(E_c·A_a)·(n_h − P_a/r_a), turn r_a²/(E_c·I_a)·m_a; N_ba = n_h·r_a",
            "n_h = −n_φ·cos(φ_a) + n",
        ),
        assumptions=(
            "Thin shell without cracks and without ribs, with the same thickness everywhere. The turn of the edge from the membrane forces is left out, as 5.1.3 allows.",
            "The middle of the shell meets the middle of the ring beam. Shell and ring have the same concrete.",
            "Tension is positive. A positive edge moment has tension at the inner face of the shell.",
        ),
        limitations=(
            SCOPE_SHELL,
            "In the copy that was read, equation A.1.1-5 shows a_22 without a minus sign. The forces of 5.1.1 give a minus sign, and that is used here.",
            "No opening at the top, no wind and no uneven snow.",
            "The ring beam on columns also bends between them (R-9304). Buckling is checked in R-9303.",
            "The ring can slide on its support. If the wall below holds it, take part of the push there.",
        ),
        sources=(
            jgj22("5.1.1 to 5.1.3, 5.5.1 and appendix A.1", "Forces of shells of revolution and their edge."),
            statics,
        ),
        related=(
            "mechanical/R-9303",
            "mechanical/R-9304",
            "mechanical/R-9101",
        ),
        formula=_formula,
    )
)
