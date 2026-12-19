"""mechanical/G-5301 — full-depth bearing stiffener pair, AISC 360 sections J10.8, J4.4 and J7."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import critical_stress
from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, available

CALC_ID = "mechanical/G-5301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_8 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, sections J10.8, J4.4 and J7",
    publisher="AISC",
    license_status="method_cited",
    section="J10.8; J4.4, equation J4-6; J7, equation J7-1",
    note="Full-depth bearing stiffeners are designed as columns with an effective length of 0.75h and a cross "
    "section of the two stiffeners and a web strip 25·t_w wide at interior stiffeners or 12·t_w at member "
    "ends. J4.4: for L_c/r ≤ 25, P_n = F_y·A_g with φ = 0.90, Ω = 1.67; above 25 chapter E applies (here "
    "section E3 flexural buckling, as in G-2101). (b) the stiffener thickness is not less than the width "
    "divided by 16. J7: fitted ends bear with R_n = 1.8·F_y·A_pb, φ = 0.75, Ω = 2.00. "
    "Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)
SECTION = Source(
    title="Area and moment of inertia of the cruciform stiffener section",
    publisher="CalcBasis",
    license_status="public_domain",
    note="A = 2·b_s·t_s + L_w·t_w and I = t_s·(2b_s + t_w)³/12 + (L_w − t_s)·t_w³/12 about the web plane, "
    "with L_w the web strip length: elementary section properties, derived here.",
)


def cruciform(bs, ts, tw, strip):
    """(area, moment of inertia about the web plane, radius of gyration)."""
    area = 2.0 * bs * ts + strip * tw
    inertia = ts * (2.0 * bs + tw) ** 3 / 12.0 + (strip - ts) * tw**3 / 12.0
    return area, inertia, math.sqrt(inertia / area)


def _formula(v, ctx):
    bs, ts, tw, h = v["stiffener_width"], v["stiffener_thickness"], v["web_thickness"], v["web_depth"]
    fy = v["yield_strength"]
    strip = (25.0 if v["location"] == "interior" else 12.0) * tw
    if strip < ts:
        strip = ts
    area, inertia, r = cruciform(bs, ts, tw, strip)
    slender = 0.75 * h / r
    if slender <= 25.0:
        fcr = fy
    else:
        fcr = critical_stress(fy, v["elastic_modulus"], slender)[1]
        ctx.warn("chapter_e", f"L_c/r = {slender:.1f} > 25: chapter E buckling governs, not F_y·A_g.")
    column_n = fcr * area / 1000.0
    contact = 2.0 * max(bs - v["corner_clip"], 0.0) * ts
    bearing_n = 1.8 * fy * contact / 1000.0
    basis = v["design_basis"]
    column_c = available(column_n, basis, 0.90, 1.67)
    bearing_c = available(bearing_n, basis, 0.75, 2.00)
    out = {
        "available_strength": min(column_c, bearing_c),
        "column_strength": column_c,
        "bearing_strength": bearing_c,
        "effective_area": area,
        "moment_of_inertia": inertia,
        "radius_of_gyration": r,
        "slenderness": slender,
        "bearing_area": contact,
        "thickness_ratio": bs / ts,
    }
    if contact <= 0:
        ctx.warn("no_bearing_area", "The corner clip removes the whole stiffener width: nothing bears.")
    if bs / ts > 16.0 + 1e-12:
        ctx.warn("stiffener_too_thin", "The stiffener thickness is less than its width divided by 16 (J10.8(b)).")
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn("strength_exceeded", f"The required force is {out['utilization']:.2f} times the strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing stiffener pair at a support or concentrated load (AISC 360 J10.8, J7)",
        version="1.0.0",
        summary=(
            "Strength of a pair of full-depth bearing stiffeners by AISC 360: as a column of the two "
            "stiffeners plus a web strip (25·t_w interior, 12·t_w at the member end) with effective length "
            "0.75h (J10.8, J4.4), and in bearing of the fitted ends after the corner clips, "
            "R_n = 1.8·F_y·A_pb (J7). The smaller governs."
        ),
        keywords=(
            "AISC 360 J10.8",
            "bearing stiffener",
            "end bearing stiffener plate girder",
            "stiffener as column 0.75h 25tw 12tw",
            "fitted bearing stiffener 1.8 Fy Apb",
            "LRFD",
            "ASD",
            "美标",
            "支承加劲肋",
            "端部加劲肋",
            "十字形截面压杆",
            "端面承压",
        ),
        inputs=(
            Param("stiffener_width", "Width of each stiffener, from the web face.", unit="mm", symbol="b_s", **_POS),
            Param("stiffener_thickness", "Thickness of the stiffeners.", unit="mm", symbol="t_s", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("web_depth", "Clear web depth h.", unit="mm", symbol="h", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress of stiffeners and web (the lower if they differ). No default.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "location",
                "interior: web strip 25·t_w. end: at the member end, web strip 12·t_w.",
                kind="choice",
                choices=("interior", "end"),
            ),
            Param(
                "corner_clip",
                "Size of the clip at the inner corner of each stiffener that clears the web-to-flange weld or "
                "fillet; it does not bear.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
            ),
            BASIS,
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "Smaller of the column and bearing strengths.", "kN", "R_c"),
            Output("column_strength", "Available strength as a column.", "kN", "P_c"),
            Output("bearing_strength", "Available bearing strength of the fitted ends.", "kN", "R_b"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("effective_area", "Area of stiffeners plus web strip.", "mm**2", "A", intermediate=True),
            Output("moment_of_inertia", "About the web plane.", "mm**4", "I", intermediate=True),
            Output("radius_of_gyration", "r = √(I/A).", "mm", "r", intermediate=True),
            Output("slenderness", "0.75h/r.", "1", "L_c/r", intermediate=True),
            Output("bearing_area", "2·(b_s − c)·t_s.", "mm**2", "A_pb", intermediate=True),
            Output("thickness_ratio", "b_s/t_s (limit 16).", "1", "b_s/t_s", intermediate=True),
        ),
        formulas=(
            "A = 2·b_s·t_s + L_w·t_w, L_w = 25·t_w (interior) or 12·t_w (end)",
            "I = t_s·(2b_s + t_w)³/12 + (L_w − t_s)·t_w³/12, r = √(I/A)",
            "L_c/r = 0.75h/r ≤ 25: P_n = F_y·A; otherwise chapter E (E3)",
            "P_c = 0.90·P_n (LRFD) or P_n/1.67 (ASD)",
            "R_n = 1.8·F_y·A_pb, A_pb = 2·(b_s − c)·t_s",
            "R_b = 0.75·R_n (LRFD) or R_n/2.00 (ASD)",
        ),
        assumptions=(
            "A symmetric pair of full-depth stiffeners on both sides of the web, with ends fitted to bear on "
            "the loaded flange.",
        ),
        limitations=(
            "The stiffener-to-web welds and the J10.8(a) width rule relative to a delivering plate are not checked.",
            "Local buckling of the stiffener outstand is not checked; see G-1401.",
        ),
        sources=(AISC_J10_8, SECTION),
        related=("mechanical/G-5202", "mechanical/G-5203", "mechanical/G-5304", "mechanical/G-6314"),
        formula=_formula,
    )
)
