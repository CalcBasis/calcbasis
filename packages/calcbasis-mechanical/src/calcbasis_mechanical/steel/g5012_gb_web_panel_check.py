"""mechanical/G-5012 — web panel between transverse stiffeners, GB 50017 clause 6.3.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb_web import BENDING, bending_factor, local_factor, local_slenderness
from .g5105_gb_post_buckling_shear import ETA, critical_shear_stress, shear_slenderness

CALC_ID = "mechanical/G-5012"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    depth, tw, spacing = v["web_depth"], v["web_thickness"], v["stiffener_spacing"]
    eps = sqrt(235.0 / v["yield_strength"])
    compressed = v["compression_depth"] if v["compression_depth"] is not None else depth / 2.0
    if compressed > depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the compressed part is deeper than the web. No result is returned.",
            hint="Enter the depth from the neutral axis to the compressed edge of the web.",
        )
    slender, ratio = depth / tw, spacing / depth
    bending = bending_factor(2.0 * compressed / tw / BENDING[v["compression_flange"]] / eps) * v["design_strength"]
    shear = shear_slenderness(depth, tw, spacing, ETA[v["beam_type"]], eps)
    shear = critical_shear_stress(shear, v["shear_design_strength"])
    stress = v["shear"] * 1e3 / (depth * tw)
    parts = [(v["bending_stress"] / bending) ** 2, (stress / shear) ** 2, 0.0]
    out = {"shear_stress": stress, "bending_critical_stress": bending, "shear_critical_stress": shear}
    if v["local_stress"] > 0.0:
        local = local_factor(local_slenderness(depth, tw, spacing, eps, CALC_ID)) * v["design_strength"]
        out["local_critical_stress"] = local
        parts[2] = v["local_stress"] / local
    out["bending_part"], out["shear_part"], out["local_part"] = parts
    out["use"] = sum(parts)
    if out["use"] > 1.0:
        ctx.warn("panel_unstable", f"The sum is {out['use']:.2f}, above 1. The web panel can buckle.")
    longest = 2.5 if v["local_stress"] == 0.0 and slender <= 100.0 else 2.0
    if not 0.5 <= ratio <= longest:
        ctx.warn(
            "spacing_outside_limits", f"The spacing is {ratio:.2f} times the web depth. Keep it at 0.5 to {longest:g}."
        )
    limit = 170.0 if v["compression_flange"] == "restrained" else 150.0
    if 2.0 * compressed / tw > limit * eps:
        ctx.warn(
            "longitudinal_stiffener_needed",
            f"The compressed web is slender: 2 h_c/t_w is {2.0 * compressed / tw:.0f}, above {limit * eps:.0f}. Add a longitudinal stiffener.",
        )
    if slender > 250.0:
        ctx.warn("web_too_slender", f"The web depth is {slender:.0f} times its thickness. The limit is 250.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web panel with transverse stiffeners only (GB 50017)",
        version="1.0.0",
        summary="Buckling check of a beam web panel between transverse stiffeners under bending, shear and local compression together, GB 50017-2017 clause 6.3.3.",
        keywords=(
            "GB 50017 6.3.3",
            "腹板局部稳定",
            "web panel stability check",
            "transverse stiffener spacing check",
            "crane girder web buckling",
            "web bending shear interaction GB 50017",
            "横向加劲肋 区格稳定",
            "腹板区格稳定",
            "仅配置横向加劲肋的腹板",
            "吊车梁腹板稳定",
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
            Output("use", "Sum of the three parts. At most 1.", "1", "η_w"),
            Output("bending_part", "Part of the bending stress.", "1", "(σ/σ_cr)²"),
            Output("shear_part", "Part of the shear stress.", "1", "(τ/τ_cr)²"),
            Output("local_part", "Part of the local stress.", "1", "σ_c/σ_c,cr"),
            Output("shear_stress", "Average shear stress in the web.", "MPa", "τ"),
            Output("bending_critical_stress", "Critical stress in bending.", "MPa", "σ_cr", intermediate=True),
            Output("shear_critical_stress", "Critical stress in shear.", "MPa", "τ_cr", intermediate=True),
            Output(
                "local_critical_stress",
                "Critical stress in local compression, when there is a local stress.",
                "MPa",
                "σ_c,cr",
                intermediate=True,
            ),
        ),
        formulas=(
            "η_w = (σ/σ_cr)² + (τ/τ_cr)² + σ_c/σ_c,cr ≤ 1",
            "τ = V/(h_0·t_w)",
            "σ_cr, τ_cr, σ_c,cr: see G-5011",
        ),
        assumptions=(
            "Welded beam, so the web depth equals the effective depth.",
            "The bending stress and the shear come from the average moment and shear in the panel.",
            "The local stress is found with ψ = 1.",
        ),
        limitations=(
            "Beams that use the strength after buckling follow G-5105 and G-5106 instead.",
            "The stiffeners themselves are sized in G-5306.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://jncc.jinan.gov.cn/attach/0/c24799cca3194d3ba1d87c72caa1c3ef.pdf",
                license_status="method_cited",
                section="6.3.2, 6.3.3 and 6.3.6, formulas (6.3.3-1) to (6.3.3-17)",
                note="Interaction of three stresses, limits of the stiffener spacing and of the web slenderness. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-5011",
            "mechanical/G-5013",
            "mechanical/G-5306",
        ),
        formula=_formula,
    )
)
