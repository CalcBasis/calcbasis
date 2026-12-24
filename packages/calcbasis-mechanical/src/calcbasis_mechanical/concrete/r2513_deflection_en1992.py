"""mechanical/R-2513 — Deflection of a cracked beam with creep and shrinkage (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CYLINDER,
    ES,
    SCOPE_EN,
    TEE_WIDTHS,
    beam_section,
    check_range,
    cracked_section,
    en1992,
    en_mean_tension,
    en_modulus,
    uncracked_section,
)

CALC_ID = "mechanical/R-2513"
# sag over span²·curvature at the section with the largest moment: for the load, and for shrinkage along the whole beam
SHAPE = {
    "simple_even": (5.0 / 48.0, 0.125),
    "simple_point": (1.0 / 12.0, 0.125),
    "cantilever_even": (0.25, 0.5),
    "cantilever_point": (1.0 / 3.0, 0.5),
}


def _formula(v, ctx):
    f, moment, span = v["concrete_strength"], v["moment"] * 1e6, v["span"]
    check_range("en1992", f, None, CALC_ID)
    s = beam_section(v, CALC_ID)
    modulus = en_modulus(f) / (1.0 + v["creep_coefficient"])
    ratio = ES / modulus
    centre, whole = uncracked_section(s, ratio)
    x, cracked = cracked_section(s, ratio)
    tension = v["tension_strength"] if v["tension_strength"] is not None else en_mean_tension(f)
    first = tension * whole / (s.height - centre)
    beta = 0.5 if v["duration"] == "long" else 1.0
    part = max(1.0 - beta * (first / moment) ** 2, 0.0) if moment > first else 0.0
    if part == 0.0:
        ctx.warn(
            "not_cracked",
            "The moment does not crack the section, so the uncracked stiffness counts. Check that no other load cracked it before.",
        )
    bend = part * moment / (modulus * cracked) + (1.0 - part) * moment / (modulus * whole)
    shrink = v["shrinkage"] / 1000.0 * ratio

    def grip(level):
        """First moment of area of the bars about the centroid of the section."""
        return s.steel * (s.depth - level) - s.top * (level - s.top_cover)

    curl = shrink * (part * grip(x) / cracked + (1.0 - part) * grip(centre) / whole)
    by_load, by_shrinkage = SHAPE[v["beam"]]
    sag, more = by_load * span**2 * bend, by_shrinkage * span**2 * curl
    limit = span / v["span_over_limit"]
    if sag + more > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_much_sag",
            "The deflection is above the limit. Make the beam deeper, add steel, or cast it with a camber.",
        )
    return {
        "deflection": sag + more,
        "load_deflection": sag,
        "shrinkage_deflection": more,
        "limit": limit,
        "utilization": 100.0 * (sag + more) / limit,
        "cracking_moment": first / 1e6,
        "cracked_share": part,
        "curvature": 1e6 * (bend + curl),
        "uncracked_inertia": whole,
        "cracked_inertia": cracked,
        "neutral_axis": x,
        "effective_modulus": modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a cracked beam with creep and shrinkage (EN 1992-1-1)",
        version="1.0.0",
        summary="Deflection of a rectangular or T-shaped beam from the curvatures of the uncracked and the cracked section, with creep and shrinkage, to EN 1992-1-1, 7.4.3.",
        keywords=(
            "deflection",
            "curvature",
            "tension stiffening",
            "creep",
            "shrinkage curvature",
            "serviceability",
            "EN 1992",
            "Eurocode 2",
            "欧标挠度",
            "曲率插值",
            "收缩徐变挠度",
        ),
        inputs=(
            Param(
                "beam",
                "simple_even: simple span, load spread evenly. simple_point: simple span, point load at midspan. cantilever_even: cantilever, load spread evenly. cantilever_point: cantilever, point load at the end.",
                kind="choice",
                choices=("simple_even", "simple_point", "cantilever_even", "cantilever_point"),
            ),
            positive("span", "Effective span or length of the cantilever.", "mm", "l"),
            positive("moment", "Largest moment under the quasi-permanent load.", "kN*m", "M"),
            positive("width", "Width of the web, or of a rectangular section.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Depth from the compressed edge to the centre of the tension bars.", "mm", "d"),
            positive("steel_area", "Area of the tension steel.", "mm**2", "A_s"),
            *TEE_WIDTHS,
            zero(
                "compression_steel", "Area of steel near the compressed edge.", "mm**2", "A_s2", "no compression steel"
            ),
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of this steel.",
                "mm",
                "d_2",
                False,
            ),
            CYLINDER,
            positive(
                "tension_strength",
                "Mean tensile strength of the concrete. Without it, f_ctm at 28 days.",
                "MPa",
                "f_ct",
                False,
            ),
            zero(
                "creep_coefficient",
                "Creep coefficient of the concrete for this load, about 2 in dry rooms.",
                "1",
                "φ_c",
                "a short load",
            ),
            zero(
                "shrinkage",
                "Shrinkage strain of the concrete in 1/1000, about 0.3 to 0.5.",
                "1",
                "ε_cs",
                "no shrinkage",
            ),
            Param(
                "duration",
                "long: a lasting load or many cycles of load. short: a single short load.",
                kind="choice",
                choices=("long", "short"),
                default="long",
                default_reason="lasting load of a building",
            ),
            Param(
                "span_over_limit",
                "Span over the allowed deflection: 250 for the look, 500 for damage to partitions.",
                unit="1",
                symbol="n",
                default=250.0,
                default_reason="look and use of the building (7.4.1 (4))",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection with creep and shrinkage.", "mm", "δ"),
            Output("load_deflection", "Part of the load.", "mm", "δ_M"),
            Output("shrinkage_deflection", "Part of the shrinkage.", "mm", "δ_cs"),
            Output("limit", "Allowed deflection.", "mm", "δ_lim"),
            Output("utilization", "Deflection over its limit.", "percent", "η"),
            Output("cracking_moment", "Moment that cracks the section.", "kN*m", "M_cr"),
            Output("cracked_share", "Weight of the cracked section, from 0 to 1.", "1", "ζ"),
            Output("curvature", "Largest curvature, in 1/km.", "1", "κ"),
            Output("uncracked_inertia", "Second moment of area before cracks.", "mm**4", "I_1"),
            Output("cracked_inertia", "Second moment of area of the cracked section.", "mm**4", "I_2"),
            Output("neutral_axis", "Neutral axis of the cracked section.", "mm", "x"),
            Output("effective_modulus", "Modulus of the concrete with creep.", "MPa", "E_ef"),
        ),
        formulas=(
            "δ = δ_M + δ_cs, δ_M = k·l²·κ_M, δ_cs = k_0·l²·κ_cs, κ = κ_M + κ_cs",
            "κ_M = ζ·M/(E_ef·I_2) + (1 − ζ)·M/(E_ef·I_1)",
            "κ_cs = ε_cs·α_e·[ζ·S_2/I_2 + (1 − ζ)·S_1/I_1], S = A_s·(d − x) − A_s2·(x − d_2)",
            "ζ = 1 − β·(M_cr/M)² for M > M_cr, else 0; β = 0.5 (long) or 1.0 (short)",
            "M_cr = f_ct·I_1/(h − x_1)",
            "E_ef = E_cm/(1 + φ_c), E_cm = 22000·[(f_ck + 8)/10]^0.3, α_e = E_s/E_ef, E_s = 200000 MPa",
            "simple span: k = 5/48 (even load) or 1/12 (point load), k_0 = 1/8",
            "cantilever: k = 1/4 (even load) or 1/3 (point load), k_0 = 1/2",
            "δ_lim = l/n, η = δ/δ_lim",
        ),
        assumptions=(
            "The section is the same along the beam, and the share of the cracked section at the largest moment counts for the whole beam. This is on the safe side.",
            "I and x of both sections contain the bars, with the ratio α_e.",
        ),
        limitations=(
            SCOPE_EN,
            "For a continuous beam, use the curvature at midspan and at the supports, and sum them up along the beam.",
            "A cantilever also turns with its support. This is not part of the result.",
            "Real deflections can differ by a third or more, because the tensile strength of the concrete varies.",
        ),
        sources=(
            en1992("7.4.3", "Deflections by calculation, Expressions (7.18) to (7.21)."),
            en1992("7.4.1", "Limits of the deflection."),
        ),
        related=(
            "mechanical/R-2512",
            "mechanical/R-2511",
            "mechanical/R-2403",
        ),
        formula=_formula,
    )
)
