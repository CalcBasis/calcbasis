"""mechanical/R-3109 — Two-way slab in use: deflection and crack width (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    modulus_of_concrete,
    strain_factor,
)
from ._plate import Plate
from .r3101_two_way_elastic_slab import plate_theory

CALC_ID = "mechanical/R-3109"
SIDES = ("edge_left", "edge_right", "edge_bottom", "edge_top")


def _formula(v, ctx):
    a, b, h, grade = v["span_a"], v["span_b"], v["thickness"], v["concrete"]
    ratio = max(a, b) / min(a, b)
    if ratio >= 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the long side is {ratio:.3g} times the short side.",
            hint="From 3 on, check a one-way strip with R-2401 to R-2403.",
        )
    fixed = tuple(v[side] == "fixed" for side in SIDES)
    plate = Plate(a, b, fixed, v["load"], 0.2)
    points = [plate.at(a * i / 32.0, b * j / 32.0) for i in range(1, 32) for j in range(1, 32)]
    lift, ma, mb = (max(p[n] for p in points) for n in range(3))
    modulus, ec = STEEL[v["steel"]][2], modulus_of_concrete(grade)
    cover = v["cover"]
    outer, inner = ("a", "b") if a <= b else ("b", "a")
    depth = {outer: h - cover - v[f"diameter_{outer}"] / 2.0}
    depth[inner] = h - cover - v[f"diameter_{outer}"] - v[f"diameter_{inner}"] / 2.0
    if depth[inner] <= 0.3 * h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: cover and bars leave too little depth.", hint="All sizes are in mm."
        )

    def strip(moment, diameter, spacing, h0, face):
        area = 1000.0 * math.pi * diameter**2 / 4.0 / spacing
        share = max(area / (500.0 * h), 0.01)
        stress = moment * 1e6 / (0.87 * h0 * area)
        uneven = strain_factor(grade, share, stress)
        rough = diameter / (0.7 if v["steel"] == "HPB300" else 1.0)
        crack = 1.9 * uneven * stress / modulus * (1.9 * min(max(face, 20.0), 65.0) + 0.08 * rough / share)
        bend = modulus * area * h0**2 / (1.15 * uneven + 0.2 + 6.0 * modulus / ec * area / (1000.0 * h0))
        return stress, crack, min(bend, ec * 1000.0 * h**3 / 12.0) / 1e9

    parts = {
        "a": strip(ma, v["diameter_a"], v["spacing_a"], depth["a"], cover if outer == "a" else cover + v["diameter_b"]),
        "b": strip(mb, v["diameter_b"], v["spacing_b"], depth["b"], cover if outer == "b" else cover + v["diameter_a"]),
    }
    short_term = min(parts["a"][2], parts["b"][2])
    stiffness = short_term / 2.0
    deflection = 1000.0 * lift / stiffness
    span = min(a, b)
    strict = v["strict_limit"] == "yes"
    part = (
        (250.0 if strict else 200.0)
        if span < 7.0
        else (300.0 if strict else 250.0)
        if span <= 9.0
        else 400.0
        if strict
        else 300.0
    )
    limit = 1000.0 * span / part
    result = {
        "deflection": deflection,
        "deflection_limit": limit,
        "crack_a": parts["a"][1],
        "crack_b": parts["b"][1],
        "moment_a": ma,
        "moment_b": mb,
        "stress_a": parts["a"][0],
        "stress_b": parts["b"][0],
        "short_term_stiffness": short_term,
        "long_term_stiffness": stiffness,
    }
    cracks = [parts["a"][1], parts["b"][1]]
    if any(fixed):
        edge = -min(plate.edge_moment(n, i / 40.0) for n in range(4) if fixed[n] for i in range(1, 40))
        result["edge_moment"] = edge
        if v["top_diameter"] is not None or v["top_spacing"] is not None:
            if v["top_diameter"] is None or v["top_spacing"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the top bars need top_diameter and top_spacing.",
                    hint="Give both, or leave both out.",
                )
            top = strip(edge, v["top_diameter"], v["top_spacing"], h - cover - v["top_diameter"] / 2.0, cover)
            result["crack_edge"], result["stress_edge"] = top[1], top[0]
            cracks.append(top[1])
    elif v["top_diameter"] is not None or v["top_spacing"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a slab with four simple edges has no top moment.",
            hint="Leave the top bars out.",
        )
    if max(cracks) > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide", "A crack is wider than allowed. Use thinner bars at a smaller spacing, or more steel."
        )
    if deflection > limit * (1.0 + 1e-9):
        ctx.warn("deflection_too_large", "The deflection is above its limit. Make the slab thicker or add steel.")
    if max(result["stress_a"], result["stress_b"], result.get("stress_edge", 0.0)) > 400.0:
        ctx.warn(
            "steel_stress_high", "The steel stress is above 400 MPa under a service load. Check the strength first."
        )
    result["crack_utilization"] = 100.0 * max(cracks) / v["allowed_width"]
    result["deflection_utilization"] = 100.0 * deflection / limit
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two-way slab in use: deflection and crack width (GB/T 50010)",
        version="1.0.0",
        summary="Service moments of a rectangular two-way slab by plate theory, the crack width across the bars of both directions and at the fixed edges, and the long-term deflection with its limit, to GB/T 50010.",
        keywords=(
            "two-way slab",
            "crack width",
            "deflection",
            "long-term stiffness",
            "serviceability",
            "双向板",
            "板挠度",
            "板裂缝宽度",
            "长期刚度",
            "正常使用",
            "GB 50010",
        ),
        inputs=(
            positive("span_a", "Side of the slab from the left to the right edge.", "m", "a"),
            positive("span_b", "Side from the bottom to the top edge.", "m", "b"),
            Param(
                "edge_left",
                "Left edge, of length b. fixed: a next panel or a stiff wall holds it.",
                kind="choice",
                choices=("simple", "fixed"),
            ),
            Param("edge_right", "Right edge, of length b.", kind="choice", choices=("simple", "fixed")),
            Param("edge_bottom", "Bottom edge, of length a.", kind="choice", choices=("simple", "fixed")),
            Param("edge_top", "Top edge, of length a.", kind="choice", choices=("simple", "fixed")),
            positive("load", "Quasi-permanent load: dead load and the lasting part of the live load.", "kPa", "q"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            positive("diameter_a", "Diameter of the bottom bars along a.", "mm", "d_a"),
            positive("spacing_a", "Spacing of these bars.", "mm", "s_a"),
            positive("diameter_b", "Diameter of the bottom bars along b.", "mm", "d_b"),
            positive("spacing_b", "Spacing of these bars.", "mm", "s_b"),
            positive("top_diameter", "Diameter of the top bars at the fixed edges.", "mm", "d_t", False),
            positive("top_spacing", "Spacing of the top bars.", "mm", "s_t", False),
            Param(
                "cover",
                "Cover of the outer bars. The bottom bars of the short span are the outer ones.",
                unit="mm",
                symbol="c",
                default=20.0,
                default_reason="slab indoors",
                hard_min=10.0,
            ),
            Param(
                "allowed_width",
                "Largest crack width allowed.",
                unit="mm",
                symbol="w_lim",
                default=0.3,
                default_reason="dry rooms, crack control level 3 (Table 3.4.5)",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strict_limit",
                "Use the stricter deflection limits, for floors that must stay flat.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="usual floor",
            ),
        ),
        outputs=(
            Output("deflection", "Largest long-term deflection.", "mm", "f"),
            Output("deflection_limit", "Its limit.", "mm", "f_lim"),
            Output("deflection_utilization", "Deflection against its limit.", "percent", "η_f"),
            Output("crack_a", "Crack width across the bars along a.", "mm", "w_a"),
            Output("crack_b", "Crack width across the bars along b.", "mm", "w_b"),
            Output("crack_edge", "Crack width at the fixed edge with the largest moment.", "mm", "w_e"),
            Output("crack_utilization", "Widest crack against the width allowed.", "percent", "η_w"),
            Output("moment_a", "Largest span moment for the bars along a, per metre.", "kN*m/m", "m_a"),
            Output("moment_b", "The same for the bars along b.", "kN*m/m", "m_b"),
            Output("edge_moment", "Largest top moment at a fixed edge.", "kN*m/m", "m_e"),
            Output("stress_a", "Stress in the bars along a.", "MPa", "σ_a"),
            Output("stress_b", "Stress in the bars along b.", "MPa", "σ_b"),
            Output("stress_edge", "Stress in the top bars.", "MPa", "σ_e"),
            Output(
                "short_term_stiffness", "Smaller short-term stiffness of the two directions, per metre.", "kN*m", "B_s"
            ),
            Output("long_term_stiffness", "Long-term stiffness.", "kN*m", "B"),
        ),
        formulas=(
            "Plate theory with ν = 0.2 gives m_a, m_b, m_e and the deflection w_0·q/D",
            "σ = m/(0.87·h_0·A_s)",
            "w = 1.9·ψ·σ/E_s·(1.9·c + 0.08·d_eq/ρ_te), ρ_te = A_s/(0.5·b·h) ≥ 0.01",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ), 0.2 ≤ ψ ≤ 1",
            "B_s = E_s·A_s·h_0²/(1.15·ψ + 0.2 + 6·α_E·ρ) ≤ E_c·h³/12",
            "B = B_s/2, D = B",
            "f ≤ f_lim = l_0/200, l_0/250 or l_0/300 of the short span, strict: l_0/250, l_0/300 or l_0/400",
        ),
        assumptions=(
            "The whole slab has the smaller stiffness of the two directions, at the place of its largest moment. This is on the safe side.",
            "No bars in the compressed face are counted, so creep doubles the deflection (7.2.5).",
            "The load stands on all panels, as the quasi-permanent load does.",
            "The moments are those of an uncracked plate. The supports do not sink.",
        ),
        limitations=(
            SCOPE,
            "The code gives its formulas for beams. Their use for a strip of a two-way slab is common practice, not a clause.",
            "Free edges and openings are not covered.",
            "Bars at right angles to a fixed edge only. Shrinkage cracks are not covered.",
            "If the slab was shored up early or carries later floors, check it with those loads too.",
        ),
        sources=(
            gb50010("7.1.2, 7.1.4, 7.2.1 to 7.2.5, 3.4.3, 3.4.5", "Crack width, stiffness, creep and limits."),
            plate_theory,
        ),
        related=(
            "mechanical/R-3101",
            "mechanical/R-2401",
            "mechanical/R-2403",
            "mechanical/R-3002",
        ),
        formula=_formula,
    )
)
