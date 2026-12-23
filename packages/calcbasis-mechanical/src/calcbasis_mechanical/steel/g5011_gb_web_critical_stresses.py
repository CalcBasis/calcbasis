"""mechanical/G-5011 — critical stresses of a beam web panel, GB 50017 clause 6.3.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb_web import BENDING, bending_factor, local_factor, local_slenderness
from .g5105_gb_post_buckling_shear import ETA, critical_shear_stress, shear_slenderness

CALC_ID = "mechanical/G-5011"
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
    bending = 2.0 * compressed / tw / BENDING[v["compression_flange"]] / eps
    shear = shear_slenderness(depth, tw, spacing, ETA[v["beam_type"]], eps)
    local = local_slenderness(depth, tw, spacing, eps, CALC_ID)
    if depth / tw > 250.0:
        ctx.warn("web_too_slender", f"The web depth is {depth / tw:.0f} times its thickness. The limit is 250.")
    return {
        "bending_critical_stress": bending_factor(bending) * v["design_strength"],
        "shear_critical_stress": critical_shear_stress(shear, v["shear_design_strength"]),
        "local_critical_stress": local_factor(local) * v["design_strength"],
        "bending_slenderness": bending,
        "shear_slenderness": shear,
        "local_slenderness": local,
        "steel_grade_factor": eps,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Critical stresses of a beam web panel (GB 50017)",
        version="1.0.0",
        summary="Critical stress of a beam web panel under bending, under shear and under local compression, each acting alone, GB 50017-2017 clause 6.3.3.",
        keywords=(
            "GB 50017 6.3.3",
            "腹板局部稳定",
            "web panel critical stress",
            "GB 50017 web buckling",
            "critical shear stress of web",
            "local compression buckling of web",
            "腹板临界应力",
            "正则化宽厚比",
            "弯曲临界应力",
            "剪切临界应力",
            "局部压应力临界值",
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
            Output("bending_critical_stress", "Critical stress in bending.", "MPa", "σ_cr"),
            Output("shear_critical_stress", "Critical stress in shear.", "MPa", "τ_cr"),
            Output("local_critical_stress", "Critical stress in local compression.", "MPa", "σ_c,cr"),
            Output("bending_slenderness", "Normalized slenderness in bending.", "1", "λ_n,b", intermediate=True),
            Output("shear_slenderness", "Normalized slenderness in shear.", "1", "λ_n,s", intermediate=True),
            Output(
                "local_slenderness", "Normalized slenderness in local compression.", "1", "λ_n,c", intermediate=True
            ),
            Output("steel_grade_factor", "Steel grade factor.", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y)",
            "λ_n,b = 2·h_c/(177·t_w·ε_k) restrained; 2·h_c/(138·t_w·ε_k) free",
            "σ_cr = f (λ_n,b ≤ 0.85); (1 − 0.75·(λ_n,b − 0.85))·f (≤ 1.25); 1.1·f/λ_n,b²",
            "a ≤ h_0: λ_n,s = h_0/(37·η·t_w·ε_k·√(4 + 5.34·(h_0/a)²))",
            "a > h_0: λ_n,s = h_0/(37·η·t_w·ε_k·√(5.34 + 4·(h_0/a)²))",
            "τ_cr = f_v (λ_n,s ≤ 0.8); (1 − 0.59·(λ_n,s − 0.8))·f_v (≤ 1.2); 1.1·f_v/λ_n,s²",
            "a ≤ 1.5·h_0: λ_n,c = h_0/(28·t_w·ε_k·√(10.9 + 13.4·(1.83 − a/h_0)³))",
            "a > 1.5·h_0: λ_n,c = h_0/(28·t_w·ε_k·√(18.9 − 5·a/h_0))",
            "σ_c,cr = f (λ_n,c ≤ 0.9); (1 − 0.79·(λ_n,c − 0.9))·f (≤ 1.2); 1.1·f/λ_n,c²",
        ),
        assumptions=(
            "Each critical stress holds for that stress alone. G-5012 combines them.",
            "η is 1.11 for a simply supported beam and 1 at the end of a frame beam.",
        ),
        limitations=(
            "The stiffener spacing must be 0.5 to 2 times the web depth.",
            "Webs with a longitudinal stiffener are in G-5013.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://jncc.jinan.gov.cn/attach/0/c24799cca3194d3ba1d87c72caa1c3ef.pdf",
                license_status="method_cited",
                section="6.3.3, formulas (6.3.3-3) to (6.3.3-17)",
                note="Three critical stresses from the normalized slenderness. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-5012",
            "mechanical/G-5013",
            "mechanical/G-5105",
        ),
        formula=_formula,
    )
)
