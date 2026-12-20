"""mechanical/G-5303 — GB 50017 6.3.7: bearing stiffeners of beams (out-of-plane stability and end bearing)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import GB_50017 as GB_D
from .g2302_gb_axial_stability import stability_factor

CALC_ID = "mechanical/G-5303"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_6_3_7 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准), 6.3.7",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.3.7 items 1 to 3",
    note="A bearing stiffener is checked as an axially compressed member, out of the plane of the web, under "
    "the support reaction or fixed concentrated load; its section is the stiffener plus the web within 15·ε_k "
    "times the web thickness on each side, and its effective length is h_0. When the stiffener end is planed to "
    "bear, the end bearing stress under the reaction is checked; the outstand of a projecting end stiffener "
    "shall not exceed twice its thickness; welds are designed for the force they carry. The public copy prints "
    "the web strip as 15h_wε_k; a strip fifteen web depths wide cannot be meant, and the web thickness t_w is "
    "used, as for the effective web of other GB stiffener checks. Method cited; text not reproduced. Checked "
    "against a public online copy of the text of GB 50017-2017 on 2026-12-20.",
)


def section(width: float, thickness: float, web: float, eps: float, at_end: bool) -> tuple[float, float, float]:
    """Area, moment of inertia about the web mid-plane and web strip length, for a pair of plate stiffeners."""
    strip = 15.0 * web * eps * (1.0 if at_end else 2.0) + thickness
    area = 2.0 * width * thickness + (strip - thickness) * web
    inertia = thickness * (2.0 * width + web) ** 3 / 12.0 + (strip - thickness) * web**3 / 12.0
    return area, inertia, strip


def _formula(v, ctx):
    bs, ts, tw = v["stiffener_width"], v["stiffener_thickness"], v["web_thickness"]
    fy, f, e = v["yield_strength"], v["design_strength"], v["elastic_modulus"]
    eps = math.sqrt(235.0 / fy)
    at_end = v["position"] == "beam_end"
    area, inertia, strip = section(bs, ts, tw, eps, at_end)
    r = math.sqrt(inertia / area)
    lam = v["web_depth"] / r
    lam_n = lam / math.pi * math.sqrt(fy / e)
    phi = stability_factor(lam_n, v["section_class"])
    n = v["reaction"]
    capacity = phi * area * f / 1000.0
    out = {
        "web_strip_length": strip,
        "area": area,
        "moment_of_inertia": inertia,
        "radius_of_gyration": r,
        "slenderness": lam,
        "normalised_slenderness": lam_n,
        "stability_factor": phi,
        "stability_capacity": capacity,
        "stability_utilisation": n / capacity,
    }
    if n > capacity * (1.0 + 1e-12):
        ctx.warn("stability_exceeded", "N/(φ·A·f) > 1: the bearing stiffener is not stable out of the web plane.")
    if bs / ts > 15.0 * eps:
        ctx.warn("outstand_slender", f"b_s/t_s = {bs / ts:.1f} > 15ε_k; check the stiffener outstand by 6.3.6.")
    if v["end_bearing_strength"] is not None:
        cut = v["corner_cut"]
        if cut >= bs:
            raise CalcError(
                "invalid_value",
                "The corner cut is as wide as the stiffener; no bearing area is left.",
                hint="The corner snip must be less than the stiffener width.",
            )
        bearing_area = 2.0 * (bs - cut) * ts
        stress = n * 1000.0 / bearing_area
        out["bearing_area"] = bearing_area
        out["bearing_stress"] = stress
        out["bearing_utilisation"] = stress / v["end_bearing_strength"]
        if stress > v["end_bearing_strength"] * (1.0 + 1e-12):
            ctx.warn("bearing_exceeded", "The end bearing stress exceeds f_ce.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing stiffener of a beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Out-of-plane stability of a pair of plate bearing stiffeners with the web strip of 15ε_k·t_w each "
            "side (one side at a beam end), effective length h_0, and the end bearing stress of a stiffener "
            "planed to bear, per GB 50017 6.3.7."
        ),
        keywords=(
            "GB 50017 bearing stiffener stability",
            "beam support stiffener end bearing stress",
            "bearing stiffener effective web 15 tw εk",
            "concentrated load stiffener axial compression h0",
            "支承加劲肋 稳定",
            "支承加劲肋 端面承压",
            "支座加劲肋 计算",
            "加劲肋 腹板 15twεk",
        ),
        inputs=(
            Param("reaction", "Support reaction or fixed concentrated load N.", unit="kN", symbol="N", **_POS),
            Param(
                "stiffener_width",
                "Outstand width b_s of each stiffener plate from the web face.",
                unit="mm",
                symbol="b_s",
                **_POS,
            ),
            Param("stiffener_thickness", "Stiffener thickness t_s.", unit="mm", symbol="t_s", **_POS),
            Param("web_thickness", "Web thickness t_w.", unit="mm", symbol="t_w", **_POS),
            Param("web_depth", "Computed web depth h_0, the effective length.", unit="mm", symbol="h_0", **_POS),
            Param(
                "position",
                "Stiffener at a beam end (web on one side only) or within the span.",
                kind="choice",
                choices=("within_span", "beam_end"),
            ),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param(
                "section_class",
                "Section class of Table 7.2.1 for the stiffener section about the axis in the web plane.",
                kind="choice",
                choices=("a", "b", "c", "d"),
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus E.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="E = 206×10³ MPa from Table 4.4.8 of GB 50017.",
                **_POS,
            ),
            Param(
                "end_bearing_strength",
                "End bearing strength f_ce (planed and fitted) from Table 4.4.1.",
                unit="MPa",
                symbol="f_ce",
                required=False,
                **_POS,
            ),
            Param(
                "corner_cut",
                "Width of the corner snip at the flange-web weld, taken off the bearing width.",
                unit="mm",
                default=0.0,
                default_reason="Enter the snip of the stiffener corner; with none the full width bears.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("web_strip_length", "Length of web counted with the stiffener (including t_s).", "mm"),
            Output("area", "Area of the stiffener section.", "mm^2", "A"),
            Output("moment_of_inertia", "Moment of inertia about the web mid-plane.", "mm^4", "I_z"),
            Output("radius_of_gyration", "Radius of gyration.", "mm", "i_z"),
            Output("slenderness", "Slenderness h_0/i_z.", "1", "λ_z"),
            Output("normalised_slenderness", "Normalised slenderness.", "1", "λ_n"),
            Output("stability_factor", "Stability factor φ.", "1", "φ"),
            Output("stability_capacity", "φ·A·f.", "kN"),
            Output("stability_utilisation", "N/(φ·A·f).", "1"),
            Output("bearing_area", "End bearing area 2(b_s − cut)·t_s.", "mm^2", "A_ce"),
            Output("bearing_stress", "End bearing stress N/A_ce.", "MPa", "σ_ce"),
            Output("bearing_utilisation", "σ_ce/f_ce.", "1"),
        ),
        formulas=(
            "l_s = t_s + 2·15ε_k·t_w (one side only at a beam end), ε_k = √(235/f_y)",
            "A = 2b_s·t_s + (l_s − t_s)·t_w; I_z = t_s(2b_s + t_w)³/12 + (l_s − t_s)·t_w³/12",
            "λ_z = h_0/i_z; N/(φ·A·f) ≤ 1 (7.2.1)",
            "σ_ce = N/A_ce ≤ f_ce, A_ce = 2(b_s − cut)·t_s",
        ),
        assumptions=(
            "A symmetrical pair of flat plate stiffeners, one on each side of the web.",
            "The printed 15h_wε_k is read as 15t_wε_k; see the source note.",
        ),
        limitations=(
            "Projecting end stiffeners (outstand ≤ 2t), welded ends and the stiffener-to-web welds are not checked.",
            "Single-sided stiffeners and other stiffener shapes are not covered.",
        ),
        sources=(GB_6_3_7, GB_D),
        related=("mechanical/G-5306", "mechanical/G-5208", "mechanical/G-2302"),
        formula=_formula,
    )
)
