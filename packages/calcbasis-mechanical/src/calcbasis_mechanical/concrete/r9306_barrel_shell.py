"""mechanical/R-9306 — Long barrel shell roof as a beam (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    STEEL,
    modulus_of_concrete,
    statics,
)
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9306"


def _formula(v, ctx):
    wide, rise, t, span = v["width"], v["rise"], v["thickness"] / 1000.0, v["span"]
    if wide > span:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shell is wider than its span, so it is a short shell.",
            hint="Beam theory fits long shells only (7.1.2). Use a finite element model.",
        )
    if rise > wide / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rise is more than half of the width.",
            hint="The cross-section is at most half a circle.",
        )
    r = (wide**2 / 4.0 + rise**2) / (2.0 * rise)
    if r / span > 0.2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: r_s/l = {r / span:.3g} is above 0.2.",
            hint="7.1.4 allows beam theory up to 0.2. Use a longer span, a smaller radius or a finite element model.",
        )
    half = math.asin(min(wide / (2.0 * r), 1.0))
    deep, beam = v["edge_beam_depth"], v["edge_beam_width"] / 1000.0
    if deep > 0.0 and beam <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an edge beam needs edge_beam_width.",
            hint="Give both sizes of the edge beam, or none.",
        )
    # heights above the springing line; arc with its centre r·cos(half) below that line
    base = r * math.cos(half)
    arc = 2.0 * r * t * half
    arc_first = 2.0 * r**2 * t * math.sin(half) - arc * base
    arc_second = r**3 * t * (half + math.sin(2.0 * half) / 2.0) - 4.0 * base * r**2 * t * math.sin(half) + arc * base**2
    rib = 2.0 * beam * deep
    area = arc + rib
    centre = (arc_first - rib * deep / 2.0) / area
    inertia = arc_second + rib * deep**2 / 3.0 - area * centre**2
    top, bottom = r - base - centre, centre + deep
    load = v["load"]
    moment, shear = load * span**2 / 8.0, load * span / 2.0
    push = moment * top / inertia / 1000.0
    pull = moment * bottom / inertia / 1000.0
    # part of the section above the centre line
    if centre >= 0.0:
        cut = math.acos(min((centre + base) / r, 1.0))
        first = 2.0 * r * t * (r * math.sin(cut) - (centre + base) * cut)
    else:
        # the centre line lies in the edge beams: the whole arc and the top of both beams are above it
        first = arc_first - arc * centre + beam * centre**2
    tension = moment * first / inertia
    flow = shear * first / (2.0 * inertia)
    fy = STEEL[v["steel"]][1]
    e = modulus_of_concrete(v["concrete"])
    limit = 0.075 * e * t / r
    ribs = e / 1000.0
    sag = 5.0 * v["service_share"] * load * span**4 / (384.0 * ribs * 1e6 * inertia) * 1000.0
    if rise < wide / 8.0:
        ctx.warn("flat_shell", "7.1.3 asks for a rise of the shell of at least 1/8 of its width.")
    if rise + deep < span / 15.0:
        ctx.warn("low_section", "7.1.3 advises a total height of at least 1/15 of the span.")
    if 0.0 < deep < span / 30.0:
        ctx.warn("low_beam", "7.3.2 advises an edge beam at least 1/30 of the span deep.")
    if push > limit:
        ctx.warn("buckling", "The compressive stress is above the limit against buckling. Use a thicker shell or ribs.")
    return {
        "utilization": 100.0 * push / limit,
        "top_stress": push,
        "stress_limit": limit,
        "bottom_stress": pull,
        "tension": tension,
        "bars": 1000.0 * tension / fy,
        "shear_flow": flow,
        "shear_stress": flow / (1000.0 * t),
        "moment": moment,
        "shear": shear,
        "sag": sag,
        "radius": r,
        "half_angle": math.degrees(half),
        "area": area,
        "inertia": inertia,
        "centre_height": centre,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Long barrel shell roof as a beam (JGJ 22)",
        version="1.0.1",
        summary="Stresses along a long concrete barrel shell with or without edge beams, the bars at its lower edges, the shear flow and the check against buckling, to JGJ 22.",
        keywords=(
            "barrel shell",
            "cylindrical shell",
            "shell roof",
            "edge beam",
            "long shell",
            "圆柱面壳",
            "长壳",
            "筒壳屋面",
            "边梁",
            "壳体稳定",
            "JGJ 22",
        ),
        inputs=(
            positive("width", "Width between the two lower edges of the shell.", "m", "B"),
            positive("rise", "Rise of the shell above its lower edges.", "m", "f"),
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            positive("span", "Span between the end frames.", "m", "l"),
            positive(
                "load", "Design load on one metre of the span for the whole width, own weight included.", "kN/m", "q"
            ),
            CONCRETE_GRADE,
            BARS,
            zero("edge_beam_depth", "Depth of the edge beams below the lower edges.", "m", "h_e", "no edge beams"),
            zero("edge_beam_width", "Width of each edge beam.", "mm", "b_e", "no edge beams"),
            Param(
                "service_share",
                "Lasting load over the design load, for the sag.",
                unit="1",
                symbol="k_q",
                default=0.7,
                default_reason="about 1/1.4",
                hard_min=0.1,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Compressive stress at the top over the limit against buckling.", "percent", "η"),
            Output("top_stress", "Compressive stress at the top.", "MPa", "σ"),
            Output("stress_limit", "Largest stress against buckling.", "MPa", "σ_lim"),
            Output("bottom_stress", "Tension at the lowest edge of the uncracked section.", "MPa", "σ_t"),
            Output("tension", "Whole tension below the centre line of the section.", "kN", "T"),
            Output("bars", "Bars for it, in both lower edges together.", "mm**2", "A_s"),
            Output(
                "shear_flow",
                "Shear force along one side of the shell at the supports, at the level of the centre line.",
                "kN/m",
                "v",
            ),
            Output(
                "shear_stress",
                "Shear stress from it. Near the supports the main tension at 45° has the same size.",
                "MPa",
                "τ",
            ),
            Output("moment", "Moment in the middle of the span.", "kN*m", "M"),
            Output("shear", "Shear force at the supports.", "kN", "V"),
            Output("sag", "Sag of the uncracked shell.", "mm", "w"),
            Output("radius", "Radius of the shell.", "m", "r_s"),
            Output("half_angle", "Half of the angle of the arc.", "deg", "φ_c"),
            Output("area", "Area of the cross-section.", "m**2", "A"),
            Output("inertia", "Second moment of area of the cross-section.", "m**4", "I"),
            Output("centre_height", "Height of the centre line above the lower edges of the shell.", "m", "z_0"),
        ),
        formulas=(
            "r_s = (B²/4 + f²)/(2·f), sin(φ_c) = B/(2·r_s), c = r_s·cos(φ_c)",
            "A = 2·r_s·t·φ_c + 2·b_e·h_e",
            "A·z_0 = 2·r_s²·t·sin(φ_c) − 2·r_s·t·φ_c·c − b_e·h_e²",
            "I = r_s³·t·(φ_c + sin(2·φ_c)/2) − 4·c·r_s²·t·sin(φ_c) + 2·r_s·t·φ_c·c² + 2·b_e·h_e³/3 − A·z_0²",
            "M = q·l²/8, V = q·l/2",
            "σ = M·(f − z_0)/I ≤ 0.075·E_c·t/r_s, σ_t = M·(z_0 + h_e)/I",
            "T = M·S/I, S = 2·r_s·t·(r_s·sin(φ_0) − (z_0 + c)·φ_0), cos(φ_0) = (z_0 + c)/r_s",
            "A_s = T/f_y, v = V·S/(2·I), τ = v/t",
            "w = 5·k_q·q·l⁴/(384·E_c·I)",
        ),
        assumptions=(
            "The cross-section keeps its shape, and the load is even and symmetric.",
            "Simply supported on end frames that are stiff in their plane.",
            "Edge beams stand below the lower edges of the shell, form I of figure 7.3.1.",
        ),
        limitations=(
            SCOPE_SHELL,
            "Only for B ≤ l and r_s ≤ 0.2·l (7.1.4). The moments across the shell do not come out of beam theory. Take them from a strip of the arch or a shell model.",
            "The tension uses the uncracked section. Put the bars close to the lower edges.",
            "The creep of the concrete can make the sag two or three times as large. Several shells side by side support each other and need another model.",
        ),
        sources=(
            jgj22("7.1.2 to 7.1.8 and 7.3", "Limits, beam theory and buckling of long barrel shells."),
            statics,
        ),
        related=(
            "mechanical/R-9303",
            "mechanical/R-9307",
            "mechanical/R-9301",
        ),
        formula=_formula,
    )
)
