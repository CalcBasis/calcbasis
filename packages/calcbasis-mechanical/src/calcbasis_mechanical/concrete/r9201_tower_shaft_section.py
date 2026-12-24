"""mechanical/R-9201 — Section of a concrete tower shaft with openings (GB 50342)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-9201"
gb50342 = _read(
    "GB 50342-2003, Code for design of concrete television tower",
    _MOHURD,
    2003,
    _LIBRARY + "a28dab8851.html",
)
CRUSH, YIELD, TEAR = 0.0035, 0.002, 0.005  # strains of the concrete and the largest strain of the bars
STEPS = 240
GAUSS = 1.0 / math.sqrt(3.0)


def shaft_strength(outer, inner, bar_radius, bars, edge_bars, fc, fy, modulus, holes, force):
    """Bending strength in N·mm for a force in N, with pressed depth, strain of the concrete and of the lowest bar.

    holes: centre and half angle of each opening in radians, measured from the pressed edge.
    """
    arcs = [(0.0, math.pi)]
    for centre, half in holes:
        arcs = [(half, arcs[0][1])] if centre == 0.0 else [(arcs[0][0], math.pi - half)]
    start, end = arcs[0]
    step = (end - start) / STEPS
    middle, wall = (outer + inner) / 2.0, outer - inner
    fibres = []
    rods = []
    for i in range(STEPS):
        cosine = math.cos(start + (i + 0.5) * step)
        for sign in (-GAUSS, GAUSS):
            radius = middle + sign * wall / 2.0
            fibres.append((radius * cosine, 2.0 * step * radius * wall / 2.0))
        rods.append((bar_radius * cosine, bars * step / math.pi))
    for centre, half in holes:
        rods.append((bar_radius * math.cos(half if centre == 0.0 else math.pi - half), 2.0 * edge_bars))
    top = outer * math.cos(start)
    low = bar_radius * math.cos(end)

    def balance(depth):
        """Force and moment of the section for a pressed depth."""
        bend = min(CRUSH / depth, TEAR / (top - low - depth) if depth < top - low else math.inf)
        push = turn = 0.0
        for y, area in fibres:
            strain = bend * (depth - top + y)
            if strain > 0.0:
                part = min(strain / YIELD, 1.0)
                stress = fc * area * part * (2.0 - part)
                push += stress
                turn += stress * y
        for y, area in rods:
            stress = area * min(max(modulus * bend * (depth - top + y), -fy), fy)
            push += stress
            turn += stress * y
        return push, turn, bend

    small, large = 1e-4 * outer, 1e3 * outer
    if balance(large)[0] < force:
        return None
    for _ in range(60):
        depth = math.sqrt(small * large)
        if balance(depth)[0] < force:
            small = depth
        else:
            large = depth
    _, turn, bend = balance(depth)
    return turn, depth, bend * depth, bend * (top - low - depth)


def _formula(v, ctx):
    outer, wall = v["outer_radius"], v["thickness"]
    inner = outer - wall
    if inner <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius.",
            hint="Check the units: radius and thickness are both in mm.",
        )
    if inner < 0.5 * outer:
        ctx.warn("thick_wall", "The wall is thick for a shaft. The bars are taken in one ring.")
    ring = v["bar_radius"] if v["bar_radius"] is not None else outer - wall / 2.0
    if not inner < ring < outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars must lie inside the wall.",
            hint="Leave bar_radius out for bars in the middle of the wall.",
        )
    count = v["openings"]
    if (count == "none") != (v["opening_angle"] is None):
        raise CalcError(
            "missing_input" if count != "none" else "invalid_value",
            f"{CALC_ID}: openings and opening_angle do not fit together.",
            hint="Give opening_angle for one or two openings only.",
        )
    half = math.radians(v["opening_angle"]) / 2.0 if count != "none" else 0.0
    fc = CONCRETE[v["concrete"]][0]
    _, fy, modulus = STEEL[v["steel"]]
    force = v["force"] * 1000.0
    cases = {"none": [()], "one": [((0.0, half),), ((math.pi, half),)], "two": [((0.0, half), (math.pi, half))]}[count]
    found = [
        shaft_strength(outer, inner, ring, v["bar_area"], v["edge_bars"], fc, fy, modulus, holes, force)
        for holes in cases
    ]
    if any(one is None for one in found):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force alone is above the strength.",
            hint="Use a thicker wall or stronger concrete.",
        )
    moment, depth, crushed, pulled = min(found)
    if moment <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force leaves no bending strength.",
            hint="Use a thicker wall or stronger concrete.",
        )
    share = 1.0 - len(cases[0]) * half / math.pi
    result = {
        "moment_strength": moment / 1e6,
        "pressed_depth": depth,
        "concrete_strain": crushed,
        "net_area": share * math.pi * (outer**2 - inner**2),
        "steel_ratio": 100.0 * v["bar_area"] / (math.pi * (outer**2 - inner**2)),
    }
    if pulled > 0.0:
        result["bar_strain"] = pulled
    if count == "one":
        result.update({"strength_hole_pressed": found[0][0] / 1e6, "strength_hole_pulled": found[1][0] / 1e6})
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] * 1e6 / moment
        if v["moment"] * 1e6 > moment * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Section of a concrete tower shaft with openings (GB 50342)",
        version="1.0.0",
        summary="Bending strength of a ring-shaped concrete section with no, one or two openings under an axial force, with the strain limits of GB 50342, 7.3.1 and 7.3.2.",
        keywords=(
            "tower",
            "TV tower",
            "tower shaft",
            "ring section",
            "annular section",
            "opening",
            "door opening",
            "chimney",
            "塔筒",
            "电视塔",
            "环形截面",
            "洞口",
            "正截面承载力",
            "平截面假定",
            "GB 50342",
        ),
        inputs=(
            positive(
                "force", "Design axial compression. Its line of action is the centre of the full ring.", "kN", "N"
            ),
            positive("moment", "Design moment with the second-order part.", "kN*m", "M", False),
            positive("outer_radius", "Outer radius of the shaft.", "mm", "r_2"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            CONCRETE_GRADE,
            BARS,
            positive(
                "bar_area",
                "Area of the upright bars of the full ring. Bars inside the openings are taken out.",
                "mm**2",
                "A_s",
            ),
            positive("bar_radius", "Radius of the ring of bars. Left out: the middle of the wall.", "mm", "r_s", False),
            Param(
                "openings",
                "none, one, or two opposite each other. The bending is along the axis of the openings, the worst direction.",
                kind="choice",
                choices=("none", "one", "two"),
                default="none",
                default_reason="closed ring",
            ),
            Param(
                "opening_angle",
                "Angle of one opening seen from the centre.",
                unit="deg",
                symbol="θ_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=140.0,
            ),
            zero("edge_bars", "Extra bars at each side of each opening.", "mm**2", "A_e", "none"),
        ),
        outputs=(
            Output("moment_strength", "Bending strength with this force.", "kN*m", "M_R"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output(
                "strength_hole_pressed", "One opening: strength with the opening on the pressed side.", "kN*m", "M_1"
            ),
            Output("strength_hole_pulled", "One opening: strength with the opening on the pulled side.", "kN*m", "M_2"),
            Output("pressed_depth", "Depth of the pressed zone from the edge of the section.", "mm", "x"),
            Output("concrete_strain", "Strain of the pressed edge. At most 0.0035.", "1", "ε_c"),
            Output("bar_strain", "Strain of the bars farthest from it, if they are pulled. At most 0.005.", "1", "ε_s"),
            Output("net_area", "Area of the wall without the openings.", "mm**2", "A_n"),
            Output("steel_ratio", "Bars over the area of the full ring.", "percent", "ρ"),
        ),
        formulas=(
            "ε(y) = φ·(x − y_t + y), y_t = r_2·cos(θ_h/2) with an opening on the pressed side, else r_2",
            "φ = min[0.0035/x, 0.005/(y_t − y_b − x)], y_b: lowest bar",
            "σ_c = f_c·[2·ε/0.002 − (ε/0.002)²] up to 0.002, then f_c; no tension",
            "−f_y ≤ σ_s = E_s·ε ≤ f_y",
            "N = ∫σ_c dA + Σσ_s·A_si gives x",
            "M_R = ∫σ_c·y dA + Σσ_s·A_si·y about the centre of the full ring",
            "One opening: M_R = min(M_1, M_2)",
            "η = M/M_R",
        ),
        assumptions=(
            "Plane sections stay plane.",
            "The bars are spread evenly in one ring.",
            "The integrals are sums over 480 fibres and 240 bars around half of the ring.",
        ),
        limitations=(
            "Follows GB 50342-2003 for television towers. No newer edition was found in December 2026; check before use.",
            "Reinforced concrete only. Prestressed bars are not covered.",
            "Chimneys have rules of their own, with the effect of heat, in GB/T 50051.",
            "With one opening the force stays at the centre of the full ring. Add the moment from any other place to M.",
            "The moment must contain the second-order effect of sway, sun and tilt.",
        ),
        sources=(
            gb50342("7.3.1", "Plane sections and stress curves."),
            gb50342("7.3.2 and 7.3.3", "Strain limits and check."),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-2005",
            "mechanical/R-4108",
        ),
        formula=_formula,
    )
)
