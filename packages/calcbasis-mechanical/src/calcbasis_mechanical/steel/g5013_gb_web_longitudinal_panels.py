"""mechanical/G-5013 — web panels with a longitudinal stiffener, GB 50017 clauses 6.3.4 and 6.3.5."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb_web import bending_factor, local_factor, local_slenderness
from .g5105_gb_post_buckling_shear import ETA, critical_shear_stress, shear_slenderness

CALC_ID = "mechanical/G-5013"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

UPPER_BENDING = {"restrained": 75.0, "free": 64.0}
UPPER_LOCAL = {"restrained": 56.0, "free": 40.0}
SHORT_LOCAL = {"restrained": 87.0, "free": 73.0}


def _formula(v, ctx):
    depth, tw, spacing, upper = v["web_depth"], v["web_thickness"], v["stiffener_spacing"], v["stiffener_distance"]
    flange, eta, f, fv = v["compression_flange"], ETA[v["beam_type"]], v["design_strength"], v["shear_design_strength"]
    eps = sqrt(235.0 / v["yield_strength"])
    compressed = v["compression_depth"] if v["compression_depth"] is not None else depth / 2.0
    if compressed > depth or upper >= compressed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stiffener must lie in the compressed part of the web. No result is returned.",
            hint="Measure both distances from the compressed edge of the web.",
        )
    stress = v["shear"] * 1e3 / (depth * tw)
    # Panel between the compression flange and the stiffener
    short = v["short_stiffener_spacing"]
    length = short if short is not None else spacing
    bend_1 = bending_factor(upper / tw / UPPER_BENDING[flange] / eps) * f
    shear_1 = critical_shear_stress(shear_slenderness(upper, tw, length, eta, eps), fv)
    if short is None:
        slender = upper / tw / UPPER_LOCAL[flange] / eps
    else:
        slender = short / tw / SHORT_LOCAL[flange] / eps
        if short / upper > 1.2:
            slender /= sqrt(0.4 + 0.5 * short / upper)
        if short < 0.75 * upper:
            ctx.warn(
                "short_stiffeners_too_close",
                "Keep the short stiffeners at least 0.75 times the stiffener distance apart.",
            )
    local_1 = bending_factor(slender) * f
    use_1 = v["bending_stress"] / bend_1 + (v["local_stress"] / local_1) ** 2 + (stress / shear_1) ** 2
    # Panel between the stiffener and the tension flange
    lower = depth - upper
    bend_2 = bending_factor(lower / tw / 194.0 / eps) * f
    shear_2 = critical_shear_stress(shear_slenderness(lower, tw, spacing, eta, eps), fv)
    at_stiffener = v["bending_stress"] * (compressed - upper) / compressed
    use_2 = (at_stiffener / bend_2) ** 2 + (stress / shear_2) ** 2
    out = {}
    if v["local_stress"] > 0.0:
        local_2 = local_factor(local_slenderness(lower, tw, min(spacing, 2.0 * lower), eps, CALC_ID)) * f
        use_2 += 0.3 * v["local_stress"] / local_2
        out["lower_local_critical"] = local_2
    ratio = spacing / depth
    if ratio <= 0.85:
        inertia = 1.5 * depth * tw**3
    else:
        inertia = (2.5 - 0.45 * ratio) * ratio**2 * depth * tw**3
    if use_1 > 1.0:
        ctx.warn("upper_panel_unstable", f"The sum for the panel at the compression flange is {use_1:.2f}, above 1.")
    if use_2 > 1.0:
        ctx.warn("lower_panel_unstable", f"The sum for the panel at the tension flange is {use_2:.2f}, above 1.")
    if not compressed / 2.5 <= upper <= compressed / 2.0:
        ctx.warn(
            "stiffener_position",
            f"Place the stiffener {compressed / 2.5:.0f} to {compressed / 2.0:.0f} mm from the compressed edge.",
        )
    if not 0.5 <= ratio <= 2.0:
        ctx.warn("spacing_outside_limits", f"The spacing is {ratio:.2f} times the web depth. Keep it at 0.5 to 2.")
    if depth / tw > 250.0:
        ctx.warn("web_too_slender", f"The web depth is {depth / tw:.0f} times its thickness. The limit is 250.")
    return out | {
        "upper_use": use_1,
        "lower_use": use_2,
        "shear_stress": stress,
        "stiffener_stress": at_stiffener,
        "upper_bending_critical": bend_1,
        "upper_shear_critical": shear_1,
        "upper_local_critical": local_1,
        "lower_bending_critical": bend_2,
        "lower_shear_critical": shear_2,
        "needed_longitudinal_inertia": inertia / 1e4,
        "needed_transverse_inertia": 3.0 * depth * tw**3 / 1e4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Web panels with a longitudinal stiffener (GB 50017)",
        version="1.0.0",
        summary="Buckling check of the two web panels above and below a longitudinal stiffener, with or without short stiffeners, and the inertia the stiffeners need, GB 50017-2017 clauses 6.3.4 to 6.3.6.",
        keywords=(
            "GB 50017 6.3.4",
            "GB 50017 6.3.5",
            "longitudinal stiffener web panel",
            "short transverse stiffener",
            "deep crane girder web",
            "stiffened web panel buckling",
            "纵向加劲肋",
            "短加劲肋",
            "同时配置横向和纵向加劲肋的腹板",
            "上区格 下区格",
            "腹板局部稳定",
        ),
        inputs=(
            Param(
                "web_depth",
                "Effective depth of the web: the full web of a welded beam, the flat part between the fillets of a rolled one.",
                unit="mm",
                symbol="h_0",
                **_POS,
            ),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("stiffener_spacing", "Spacing of the transverse stiffeners.", unit="mm", symbol="a", **_POS),
            Param(
                "stiffener_distance",
                "Distance of the longitudinal stiffener from the compressed edge of the web.",
                unit="mm",
                symbol="h_1",
                **_POS,
            ),
            Param(
                "short_stiffener_spacing",
                "Spacing of short stiffeners between the compression flange and the longitudinal stiffener. Leave out when there are none.",
                unit="mm",
                symbol="a_1",
                required=False,
                **_POS,
            ),
            Param(
                "bending_stress",
                "Compressive bending stress at the edge of the web from the average moment in the panel.",
                unit="MPa",
                symbol="σ",
                hard_min=0.0,
            ),
            Param("shear", "Average shear force in the panel.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "local_stress",
                "Local compressive stress at the edge of the web, for example under a crane wheel.",
                unit="MPa",
                symbol="σ_c",
                default=0.0,
                default_reason="No moving or concentrated load between the stiffeners.",
                hard_min=0.0,
            ),
            Param(
                "compression_depth",
                "Depth of the compressed part of the web. Leave out for a doubly symmetric beam, where it is half of the web depth.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the web steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param("design_strength", "Design strength f of the web steel.", unit="MPa", symbol="f", **_POS),
            Param("shear_design_strength", "Shear design strength of the web steel.", unit="MPa", symbol="f_v", **_POS),
            Param(
                "compression_flange",
                "restrained: the compression flange cannot twist, for example under a slab or a rail plate welded to it. free: it can twist.",
                kind="choice",
                choices=("restrained", "free"),
            ),
            Param(
                "beam_type",
                "simply_supported, or frame_beam_end for the region of largest stress at the end of a frame beam.",
                kind="choice",
                choices=("simply_supported", "frame_beam_end"),
                default="simply_supported",
                default_reason="η = 1.11",
            ),
        ),
        outputs=(
            Output(
                "upper_use",
                "Sum for the panel between the compression flange and the stiffener. At most 1.",
                "1",
                "η_1",
            ),
            Output(
                "lower_use", "Sum for the panel between the stiffener and the tension flange. At most 1.", "1", "η_2"
            ),
            Output(
                "needed_longitudinal_inertia", "Least moment of inertia of the longitudinal stiffener.", "cm**4", "I_y"
            ),
            Output(
                "needed_transverse_inertia", "Least moment of inertia of the transverse stiffeners.", "cm**4", "I_z"
            ),
            Output("shear_stress", "Average shear stress in the web.", "MPa", "τ", intermediate=True),
            Output(
                "stiffener_stress", "Bending stress at the longitudinal stiffener.", "MPa", "σ_2", intermediate=True
            ),
            Output(
                "upper_bending_critical",
                "Critical bending stress of the upper panel.",
                "MPa",
                "σ_cr1",
                intermediate=True,
            ),
            Output(
                "upper_shear_critical", "Critical shear stress of the upper panel.", "MPa", "τ_cr1", intermediate=True
            ),
            Output(
                "upper_local_critical", "Critical local stress of the upper panel.", "MPa", "σ_c,cr1", intermediate=True
            ),
            Output(
                "lower_bending_critical",
                "Critical bending stress of the lower panel.",
                "MPa",
                "σ_cr2",
                intermediate=True,
            ),
            Output(
                "lower_shear_critical", "Critical shear stress of the lower panel.", "MPa", "τ_cr2", intermediate=True
            ),
            Output(
                "lower_local_critical",
                "Critical local stress of the lower panel, when there is a local stress.",
                "MPa",
                "σ_c,cr2",
                intermediate=True,
            ),
        ),
        formulas=(
            "η_1 = σ/σ_cr1 + (σ_c/σ_c,cr1)² + (τ/τ_cr1)² ≤ 1",
            "λ_n,b1 = h_1/(75·t_w·ε_k) restrained; h_1/(64·t_w·ε_k) free",
            "λ_n,c1 = h_1/(56·t_w·ε_k) restrained; h_1/(40·t_w·ε_k) free",
            "with short stiffeners: λ_n,c1 = a_1/(87·t_w·ε_k) restrained; a_1/(73·t_w·ε_k) free",
            "a_1 > 1.2·h_1: divide λ_n,c1 by √(0.4 + 0.5·a_1/h_1)",
            "η_2 = (σ_2/σ_cr2)² + (τ/τ_cr2)² + 0.3·σ_c/σ_c,cr2 ≤ 1",
            "h_2 = h_0 − h_1, σ_2 = σ·(h_c − h_1)/h_c, λ_n,b2 = h_2/(194·t_w·ε_k)",
            "I_z = 3·h_0·t_w³",
            "I_y = 1.5·h_0·t_w³ (a ≤ 0.85·h_0); (2.5 − 0.45·a/h_0)·(a/h_0)²·h_0·t_w³",
        ),
        assumptions=(
            "The critical stresses follow the rules of G-5011 with the slenderness given here.",
            "The local critical stress of the upper panel uses the bending rule, as the standard says.",
            "With a > 2·h_2 the local critical stress of the lower panel uses a = 2·h_2.",
        ),
        limitations=(
            "One longitudinal stiffener. Moments of inertia are taken about the middle plane of the web for pairs of stiffeners.",
            "The bearing stiffeners are in G-5303.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://jncc.jinan.gov.cn/attach/0/c24799cca3194d3ba1d87c72caa1c3ef.pdf",
                license_status="method_cited",
                section="6.3.4, 6.3.5 and 6.3.6, formulas (6.3.4-1) to (6.3.6-5)",
                note="Panels above and below a longitudinal stiffener, short stiffeners, stiffness of the stiffeners. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-5012",
            "mechanical/G-5307",
            "mechanical/G-5306",
        ),
        formula=_formula,
    )
)
