"""mechanical/G-5004 — EN 1993-1-5 effective width of an internal compression element."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5004"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="4.4(1) and (2), Table 4.1 (2006 edition with corrigendum AC:2009)",
    note="ρ = 1 for λ_p ≤ 0.5 + √(0.085 − 0.055·ψ), otherwise ρ = (λ_p − 0.055·(3 + ψ))/λ_p² ≤ 1, with "
    "λ_p = (b/t)/(28.4·ε·√k_σ) and ε = √(235/f_y). Table 4.1 gives k_σ and the split of the effective width "
    "between the two edges. Method cited; text not reproduced. Checked against the text of EN 1993-1-5:2006 "
    "(BS EN copy with the corrigendum) on 2026-12-18.",
)


def internal_factor(psi: float) -> float:
    """k_σ of Table 4.1 for the stress ratio ψ = σ2/σ1, 1 ≥ ψ ≥ −3."""
    if psi >= 1.0:
        return 4.0
    if psi > 0.0:
        return 8.2 / (1.05 + psi)
    if psi > -1.0:
        return 7.81 - 6.29 * psi + 9.78 * psi**2
    if psi == -1.0:
        return 23.9
    return 5.98 * (1.0 - psi) ** 2


def plate_slenderness(width: float, thickness: float, fy: float, k_sigma: float) -> float:
    """λ_p = (b/t)/(28.4·ε·√k_σ)."""
    return width / thickness / (28.4 * math.sqrt(235.0 / fy) * math.sqrt(k_sigma))


def internal_reduction(slenderness: float, psi: float) -> float:
    """ρ of expression (4.2)."""
    if slenderness <= 0.5 + math.sqrt(0.085 - 0.055 * psi):
        return 1.0
    return min(1.0, (slenderness - 0.055 * (3.0 + psi)) / slenderness**2)


def _formula(v, ctx):
    b, t, fy, psi = v["width"], v["thickness"], v["yield_strength"], v["stress_ratio"]
    k = internal_factor(psi)
    lam = plate_slenderness(b, t, fy, k)
    rho = internal_reduction(lam, psi)
    b_c = b if psi >= 0.0 else b / (1.0 - psi)
    b_eff = rho * b_c
    if psi >= 0.0:
        b_e1 = 2.0 / (5.0 - psi) * b_eff
    else:
        b_e1 = 0.4 * b_eff
    if rho < 1.0:
        ctx.warn(
            "class_4_element",
            f"The element is not fully effective: ρ = {rho:.3f}, so {b_c - b_eff:.1f} mm of the compressed "
            "width is left out of the effective section.",
        )
    return {
        "reduction_factor": rho,
        "effective_width": b_eff,
        "effective_width_edge_1": b_e1,
        "effective_width_edge_2": b_eff - b_e1,
        "ineffective_width": b_c - b_eff,
        "plate_slenderness": lam,
        "slenderness_limit": 0.5 + math.sqrt(0.085 - 0.055 * psi),
        "buckling_factor": k,
        "compressed_width": b_c,
        "epsilon": math.sqrt(235.0 / fy),
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 effective width of an internal compression element",
        version="1.0.0",
        summary=(
            "Effective width of a plate element supported on both longitudinal edges, such as a web or the "
            "flange of a box section, to EN 1993-1-5 clause 4.4 and Table 4.1. From the width, thickness, "
            "yield strength and stress ratio ψ it returns the buckling factor k_σ, the plate slenderness, "
            "the reduction factor ρ and the effective width with its split between the two edges."
        ),
        keywords=(
            "effective width",
            "class 4 section",
            "plate buckling reduction factor rho",
            "internal compression element",
            "EN 1993-1-5 table 4.1",
            "Winter formula",
            "slender web effective section",
            "有效宽度",
            "4 类截面",
            "板件屈曲折减系数",
            "内部受压板件",
            "腹板有效截面",
        ),
        inputs=(
            Param(
                "width",
                "Width of the element as EN 1993-1-1 Table 5.2 defines it: the clear web depth, the flange "
                "width between webs, or b − 3t for a rectangular hollow section.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Thickness of the element.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the element.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "stress_ratio",
                "Ratio of the stress at the less compressed edge to the largest compressive stress, "
                "compression positive: 1 for uniform compression, −1 for pure bending.",
                symbol="ψ",
                hard_min=-3.0,
                hard_max=1.0,
                default=1.0,
                default_reason="uniform compression, the most severe case",
            ),
        ),
        outputs=(
            Output("reduction_factor", "Reduction factor for plate buckling.", "1", "ρ"),
            Output("effective_width", "Effective width of the compressed part.", "mm", "b_eff"),
            Output("effective_width_edge_1", "Effective width next to the more compressed edge.", "mm", "b_e1"),
            Output(
                "effective_width_edge_2",
                "Effective width at the other edge or, with ψ < 0, next to the neutral axis.",
                "mm",
                "b_e2",
            ),
            Output("ineffective_width", "Compressed width left out of the effective section.", "mm", "b_c − b_eff"),
            Output("plate_slenderness", "Plate slenderness.", "1", "λ_p"),
            Output("slenderness_limit", "Slenderness up to which the element is fully effective.", "1", "λ_p,lim"),
            Output("buckling_factor", "Buckling factor of Table 4.1.", "1", "k_σ", intermediate=True),
            Output("compressed_width", "Width of the part in compression.", "mm", "b_c", intermediate=True),
            Output("epsilon", "Material factor √(235/f_y).", "1", "ε", intermediate=True),
        ),
        formulas=(
            "ε = √(235/f_y)",
            "λ_p = (b/t)/(28.4·ε·√k_σ)",
            "ρ = (λ_p − 0.055·(3 + ψ))/λ_p² ≤ 1",
            "b_eff = ρ·b_c",
            "b_c = b/(1 − ψ)",
            "b_e1 = 2·b_eff/(5 − ψ)",
        ),
        assumptions=(
            "ρ = 1 when λ_p ≤ 0.5 + √(0.085 − 0.055·ψ).",
            "k_σ from Table 4.1: 4.0 for ψ = 1; 8.2/(1.05 + ψ) for 1 > ψ > 0; 7.81 for ψ = 0; "
            "7.81 − 6.29·ψ + 9.78·ψ² for 0 > ψ > −1; 23.9 for ψ = −1; 5.98·(1 − ψ)² for −1 > ψ ≥ −3.",
            "The compressed width b_c equals b when ψ ≥ 0 and b/(1 − ψ) when ψ < 0. With ψ < 0 the split is "
            "b_e1 = 0.4·b_eff and b_e2 = 0.6·b_eff.",
            "The element is long (a/b ≥ 1) and has no longitudinal stiffeners.",
        ),
        limitations=(
            "This gives the effective width of one element. The effective area, section modulus and shift "
            "of the neutral axis of a whole class 4 section need the element widths combined, with ψ of a "
            "web taken from the section with effective flanges (clause 4.4(3)).",
            "The reduced slenderness of clause 4.4(4), column-type buckling of short plates (4.4(6)) and "
            "shear lag are not covered.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5005", "mechanical/G-5001", "mechanical/G-2201"),
        formula=_formula,
    )
)
