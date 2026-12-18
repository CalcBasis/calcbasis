"""mechanical/G-5005 — EN 1993-1-5 effective width of an outstand compression element."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5004_en_internal_element_effective_width import plate_slenderness

CALC_ID = "mechanical/G-5005"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="4.4(1) and (2), Table 4.2 (2006 edition with corrigendum AC:2009)",
    note="ρ = 1 for λ_p ≤ 0.748, otherwise ρ = (λ_p − 0.188)/λ_p² ≤ 1, with λ_p = (c/t)/(28.4·ε·√k_σ). Table 4.2 "
    "gives k_σ for the largest compression at the free edge and at the supported edge. Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18.",
)


def outstand_factor(psi: float, peak_at_free_edge: bool) -> float:
    """k_σ of Table 4.2 for the stress ratio ψ = σ2/σ1."""
    if peak_at_free_edge:
        return 0.57 - 0.21 * psi + 0.07 * psi**2
    if psi >= 1.0:
        return 0.43
    if psi > 0.0:
        return 0.578 / (psi + 0.34)
    if psi > -1.0:
        return 1.7 - 5.0 * psi + 17.1 * psi**2
    return 23.8


def outstand_reduction(slenderness: float) -> float:
    """ρ of expression (4.3)."""
    if slenderness <= 0.748:
        return 1.0
    return min(1.0, (slenderness - 0.188) / slenderness**2)


def _formula(v, ctx):
    c, t, fy, psi = v["width"], v["thickness"], v["yield_strength"], v["stress_ratio"]
    free = v["largest_compression"] == "free_edge"
    if not free and psi < -1.0:
        raise CalcError(
            "out_of_scope",
            f"With the largest compression at the supported edge Table 4.2 covers 1 ≥ ψ ≥ −1; ψ is {psi:g}.",
            hint="Enter a stress ratio of −1 or more for this stress distribution.",
        )
    k = outstand_factor(psi, free)
    lam = plate_slenderness(c, t, fy, k)
    rho = outstand_reduction(lam)
    b_c = c if psi >= 0.0 else c / (1.0 - psi)
    b_eff = rho * b_c
    if rho < 1.0:
        ctx.warn(
            "class_4_element",
            f"The outstand is not fully effective: ρ = {rho:.3f}, so {b_c - b_eff:.1f} mm of the compressed "
            "width is left out of the effective section.",
        )
    return {
        "reduction_factor": rho,
        "effective_width": b_eff,
        "ineffective_width": b_c - b_eff,
        "plate_slenderness": lam,
        "buckling_factor": k,
        "compressed_width": b_c,
        "tension_width": c - b_c,
        "epsilon": math.sqrt(235.0 / fy),
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 effective width of an outstand compression element",
        version="1.0.0",
        summary=(
            "Effective width of a plate element supported on one longitudinal edge and free on the other, "
            "such as the outstand of an I-section flange or an angle leg, to EN 1993-1-5 clause 4.4 and "
            "Table 4.2. Covers the largest compression at the free edge or at the supported edge and "
            "returns the buckling factor k_σ, the plate slenderness, the reduction factor ρ and the "
            "effective width."
        ),
        keywords=(
            "outstand flange effective width",
            "class 4 flange",
            "outstand compression element",
            "EN 1993-1-5 table 4.2",
            "plate buckling reduction factor outstand",
            "angle leg local buckling",
            "外伸板件有效宽度",
            "外伸翼缘",
            "4 类截面翼缘",
            "悬伸板件屈曲",
            "角钢肢局部屈曲",
        ),
        inputs=(
            Param(
                "width",
                "Width of the outstand as EN 1993-1-1 Table 5.2 defines it: the flange outstand clear of "
                "the root radius or weld, or the full leg of an angle.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param("thickness", "Thickness of the element.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the element.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "stress_ratio",
                "Ratio of the stress at the other edge to the largest compressive stress, compression "
                "positive: 1 for uniform compression.",
                symbol="ψ",
                hard_min=-3.0,
                hard_max=1.0,
                default=1.0,
                default_reason="uniform compression, the usual case for a flange outstand",
            ),
            Param(
                "largest_compression",
                "Edge at which the largest compressive stress acts. It makes no difference when ψ = 1.",
                kind="choice",
                choices=("free_edge", "supported_edge"),
            ),
        ),
        outputs=(
            Output("reduction_factor", "Reduction factor for plate buckling.", "1", "ρ"),
            Output("effective_width", "Effective width of the compressed part.", "mm", "b_eff"),
            Output("ineffective_width", "Compressed width left out of the effective section.", "mm", "b_c − b_eff"),
            Output("plate_slenderness", "Plate slenderness.", "1", "λ_p"),
            Output("buckling_factor", "Buckling factor of Table 4.2.", "1", "k_σ", intermediate=True),
            Output("compressed_width", "Width of the part in compression.", "mm", "b_c", intermediate=True),
            Output("tension_width", "Width of the part in tension.", "mm", "b_t", intermediate=True),
            Output("epsilon", "Material factor √(235/f_y).", "1", "ε", intermediate=True),
        ),
        formulas=(
            "ε = √(235/f_y)",
            "λ_p = (c/t)/(28.4·ε·√k_σ)",
            "ρ = (λ_p − 0.188)/λ_p² ≤ 1",
            "b_eff = ρ·b_c",
            "b_c = c/(1 − ψ)",
            "k_σ = 0.57 − 0.21·ψ + 0.07·ψ²",
        ),
        assumptions=(
            "ρ = 1 when λ_p ≤ 0.748.",
            "Largest compression at the free edge: k_σ = 0.57 − 0.21·ψ + 0.07·ψ² for 1 ≥ ψ ≥ −3, which gives "
            "0.43 at ψ = 1, 0.57 at ψ = 0 and 0.85 at ψ = −1.",
            "Largest compression at the supported edge: k_σ = 0.43 for ψ = 1; 0.578/(ψ + 0.34) for 1 > ψ > 0; "
            "1.70 for ψ = 0; 1.7 − 5·ψ + 17.1·ψ² for 0 > ψ > −1; 23.8 for ψ = −1.",
            "The compressed width b_c equals c when ψ ≥ 0 and c/(1 − ψ) when ψ < 0. The effective width lies "
            "next to the supported edge when the free edge is in compression, and next to the neutral axis "
            "side of the supported edge otherwise, as drawn in Table 4.2.",
        ),
        limitations=(
            "This gives the effective width of one element; the effective properties of the whole section "
            "need the element widths combined.",
            "The reduced slenderness of clause 4.4(4), edge stiffeners (lips) and shear lag are not covered.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5004", "mechanical/G-5001", "mechanical/G-2201"),
        formula=_formula,
    )
)
