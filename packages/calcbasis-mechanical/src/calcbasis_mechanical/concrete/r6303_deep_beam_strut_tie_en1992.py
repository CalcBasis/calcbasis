"""mechanical/R-6303 — Deep beam by strut and tie (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-6303"


def _formula(v, ctx):
    f, fy, b, h, d, span = (
        v["concrete_strength"],
        v["yield_strength"],
        v["width"],
        v["height"],
        v["effective_depth"],
        v["span"] * 1e3,
    )
    check_range("en1992", f, fy, CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It goes from the top to the centre of the tie bars.",
        )
    if span >= 3.0 * h * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the span is 3 times the height or more, so this is not a deep beam.",
            hint="Use mechanical/R-2502 and mechanical/C-1405.",
        )
    kind, load, reach = v["load_case"], v["load"], v["load_distance"]
    even = kind == "even_load"
    if even != (load is None) or even != (v["line_load"] is not None):
        raise CalcError(
            "missing_input" if (v["line_load"] if even else load) is None else "invalid_value",
            f"{CALC_ID}: even_load needs line_load only, the other cases need load only.",
            hint="Give the load that belongs to load_case.",
        )
    if (kind == "two_loads") != (reach is not None):
        raise CalcError(
            "missing_input" if kind == "two_loads" else "invalid_value",
            f"{CALC_ID}: load_distance belongs to two_loads.",
            hint="It goes from the support to the nearer load.",
        )
    if even:
        reaction, reach = v["line_load"] * span / 2.0, span / 4.0
    elif kind == "one_load":
        reaction, reach = load * 1e3 / 2.0, span / 2.0
    else:
        reaction = load * 1e3
        if reach > span / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: load_distance is above half of the span.",
                hint="The two loads stand at the same distance from both supports.",
            )
    design = v["long_term_factor"] * f / v["concrete_factor"]
    node = (1.0 - f / 250.0) * design
    use = 2.0 * reaction * reach / (b * d**2 * node)
    if use >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressed zone at the top is too weak for this load.",
            hint="Use a deeper or wider beam, or stronger concrete.",
        )
    x = d * (1.0 - math.sqrt(1.0 - use))
    arm = d - x / 2.0
    tie = reaction * reach / arm
    angle = math.atan(arm / reach)
    strut = reaction / math.sin(angle)
    bearing = v["bearing_length"]
    breadth = bearing * math.sin(angle) + 2.0 * (h - d) * math.cos(angle)
    result = {
        "reaction": reaction / 1e3,
        "arm": arm,
        "pressed_depth": x,
        "strut_angle": math.degrees(angle),
        "tie_force": tie / 1e3,
        "tie_steel": tie / (fy / 1.15),
        "strut_force": strut / 1e3,
        "strut_breadth": breadth,
        "bearing_stress": reaction / (b * bearing),
        "node_stress": strut / (b * breadth),
        "node_limit": 0.85 * node,
        "strut_limit": 0.6 * node,
        "mesh": max(0.001 * b * 1e3, 150.0),
        "mesh_spacing": min(2.0 * b, 300.0),
    }
    uses = [result["bearing_stress"] / (0.85 * node), result["node_stress"] / (0.6 * node)]
    result["bearing_use"], result["strut_use"] = 100.0 * uses[0], 100.0 * uses[1]
    if v["plate_length"] is not None:
        if even:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: an even load has no load plate.", hint="Leave plate_length out."
            )
        result["plate_stress"] = load * 1e3 / (b * v["plate_length"])
        uses.append(result["plate_stress"] / node)
        result["plate_use"] = 100.0 * uses[-1]
    result["utilization"] = 100.0 * max(uses)
    if max(uses) > 1.0 + 1e-9:
        ctx.warn(
            "concrete_too_weak",
            "A strut or node is above its limit. Use longer bearings, a wider beam or stronger concrete.",
        )
    if math.degrees(angle) < 30.0:
        ctx.warn(
            "flat_strut",
            "The strut is flatter than 30°. This simple model then needs a very wide redistribution of forces. Add upright ties, or design the beam as usual.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deep beam by strut and tie (EN 1992-1-1)",
        version="1.0.0",
        summary="Tie, struts and nodes of a simply supported deep beam with one load, two loads or an even load on top, to EN 1992-1-1, 6.5 and 9.7.",
        keywords=(
            "deep beam",
            "strut and tie",
            "transfer beam",
            "node pressure",
            "strut",
            "tie",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "深梁",
            "拉压杆模型",
            "节点压力",
        ),
        inputs=(
            Param(
                "load_case",
                "one_load: one load at midspan. two_loads: two equal loads at the same distance from the supports. even_load: an even load on top.",
                kind="choice",
                choices=("one_load", "two_loads", "even_load"),
            ),
            positive("load", "Design load at midspan, or each of the two equal loads.", "kN", "F_Ed", False),
            positive("line_load", "Design load per metre, for even_load.", "kN/m", "q", False),
            positive("span", "Span from centre to centre of the supports.", "m", "l"),
            positive(
                "load_distance", "For two loads: distance from the support to the nearer load.", "mm", "a_F", False
            ),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Distance from the top to the centre of the tie bars.", "mm", "d"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("bearing_length", "Length of the support along the beam.", "mm", "l_b"),
            positive("plate_length", "Length of the plate below a load, along the beam.", "mm", "l_p", False),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("tie_steel", "Bars of the tie at the bottom.", "mm**2", "A_s"),
            Output("tie_force", "Force of the tie.", "kN", "T"),
            Output("utilization", "Largest use of the concrete.", "percent", "η"),
            Output("reaction", "Support force.", "kN", "R"),
            Output("arm", "Lever arm.", "mm", "z"),
            Output("pressed_depth", "Depth of the pressed zone at the top.", "mm", "x"),
            Output("strut_angle", "Slope of the strut.", "deg", "θ"),
            Output("strut_force", "Force of the strut.", "kN", "C"),
            Output("strut_breadth", "Breadth of the strut at the support.", "mm", "w"),
            Output("bearing_stress", "Pressure on the support.", "MPa", "σ_b"),
            Output("node_limit", "Limit of this pressure.", "MPa", "σ_n"),
            Output("bearing_use", "Pressure over limit at the support.", "percent", "η_b"),
            Output("node_stress", "Stress of the strut at the support.", "MPa", "σ_c"),
            Output("strut_limit", "Limit of a strut with tension across it.", "MPa", "σ_s"),
            Output("strut_use", "Stress over limit of the strut.", "percent", "η_s"),
            Output("plate_stress", "Pressure below a load.", "MPa", "σ_p"),
            Output("plate_use", "Use below a load.", "percent", "η_p"),
            Output("mesh", "Least mesh in each face and each direction.", "mm**2/m", "a_m"),
            Output("mesh_spacing", "Largest spacing of the mesh.", "mm", "s_m"),
        ),
        formulas=(
            "One load: R = F_Ed/2, a = l/2; two loads: R = F_Ed, a = a_F; even load: R = q·l/2, a = l/4",
            "R·a = b·x·ν'·f_cd·z, z = d − x/2, ν' = 1 − f_ck/250, f_cd = α_cc·f_ck/γ_c",
            "T = R·a/z, A_s = T/f_yd, f_yd = f_yk/1.15",
            "tan θ = z/a, C = R/sin θ, w = l_b·sin θ + 2·(h − d)·cos θ",
            "σ_b = R/(b·l_b) ≤ σ_n = 0.85·ν'·f_cd, σ_c = C/(b·w) ≤ σ_s = 0.6·ν'·f_cd",
            "σ_p = F_Ed/(b·l_p) ≤ ν'·f_cd",
            "a_m = max(0.001·b, 150 mm²/m), s_m = min(2·b, 300 mm)",
        ),
        assumptions=(
            "The load stands on top and goes straight down two struts to the supports.",
            "The own weight is part of the loads.",
        ),
        limitations=(
            SCOPE_EN,
            "The whole tie must run from support to support and be anchored behind the node.",
            "A load that hangs at the bottom needs hanger bars up to the top.",
            "For beams over more than one span the forces depend on the stiffness and on settlement.",
        ),
        sources=(
            en1992("6.5.2 to 6.5.4", "Struts, ties and nodes."),
            en1992("5.3.1 (3) and 9.7", "Deep beams and their mesh."),
            statics,
        ),
        related=(
            "mechanical/R-6301",
            "mechanical/R-2301",
            "mechanical/R-2706",
            "mechanical/R-6302",
        ),
        formula=_formula,
    )
)
