"""mechanical/G-3211 — GB 50017 distortional buckling of the bottom flange of frame beams at supports."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import stability_factor

CALC_ID = "mechanical/G-3211"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.2.7, expressions (6.2.7-1) to (6.2.7-6); stability factor of class b sections, Annex D",
    note="Frame beam with a concrete slab on its top flange and hogging moment at the support: no check when "
    "λ_n,b ≤ 0.45; otherwise M_x/(φ_d·W_1x·f) ≤ 1.0 with φ_d the class b column factor for "
    "λ_e = π·λ_n,b·√(E/f_y), λ_n,b = √(f_y/σ_cr), "
    "σ_cr = (3.46·b_1·t_1³ + h_w·t_w³·(7.27·γ + 3.3)·φ_1)/(h_w²·(12·b_1·t_1 + 1.78·h_w·t_w))·E, "
    "γ = (b_1/t_w)·√(b_1·t_1/(h_w·t_w)) and φ_1 = ½·(5.436·γ·h_w²/l² + l²/(5.436·γ·h_w²)). The class b "
    "factor is computed with the Annex D formulas (as in G-2302) instead of read from Table D.0.2. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)


def critical_stress(b_1: float, t_1: float, h_w: float, t_w: float, length: float, modulus: float):
    """(γ, φ_1, σ_cr) of (6.2.7-4) to (6.2.7-6)."""
    gamma = b_1 / t_w * math.sqrt(b_1 * t_1 / (h_w * t_w))
    ratio = 5.436 * gamma * h_w**2 / length**2
    phi_1 = 0.5 * (ratio + 1.0 / ratio)
    stress = (
        (3.46 * b_1 * t_1**3 + h_w * t_w**3 * (7.27 * gamma + 3.3) * phi_1)
        / (h_w**2 * (12.0 * b_1 * t_1 + 1.78 * h_w * t_w))
        * modulus
    )
    return gamma, phi_1, stress


def _formula(v, ctx):
    f_y, modulus = v["yield_strength"], v["elastic_modulus"]
    gamma, phi_1, stress = critical_stress(
        v["flange_width"], v["flange_thickness"], v["web_depth"], v["web_thickness"], v["length"], modulus
    )
    lam = math.sqrt(f_y / stress)
    phi_d = stability_factor(lam, "b")
    out = {
        "normalised_slenderness": lam,
        "critical_stress": stress,
        "equivalent_slenderness": math.pi * lam * math.sqrt(modulus / f_y),
        "stability_factor": phi_d,
        "gamma": gamma,
        "phi_1": phi_1,
        "utilization": v["moment_x"] * 1e6 / (phi_d * v["section_modulus_1x"] * v["design_strength"]),
    }
    if lam <= 0.45:
        ctx.warn("check_not_required", "λ_n,b ≤ 0.45: the bottom flange need not be checked.")
    elif out["utilization"] > 1.0:
        ctx.warn(
            "restraint_required",
            "The check fails: provide knee braces, or transverse stiffeners as wide as the beam at not more than "
            "twice the beam depth, over the unrestrained length of the compression flange.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bottom flange stability of frame beams at supports (GB 50017)",
        version="1.0.0",
        summary=(
            "Distortional buckling check of the compressed bottom flange of a frame beam in hogging bending "
            "under a concrete slab, GB 50017 clause 6.2.7: critical stress with the web restraining the "
            "flange, normalised slenderness, whether a check is needed at all, and the check with the class b "
            "column curve."
        ),
        keywords=(
            "GB 50017 frame beam bottom flange stability",
            "distortional buckling hogging moment beam",
            "negative moment region bottom flange buckling",
            "composite floor beam bottom flange check",
            "框架梁下翼缘稳定",
            "负弯矩区畸变屈曲",
            "畸变屈曲临界应力",
            "梁下翼缘受压 隅撑",
        ),
        inputs=(
            Param("moment_x", "Design hogging moment at the support.", unit="kN*m", symbol="M_x", hard_min=0.0),
            Param("flange_width", "Width of the compression (bottom) flange.", unit="mm", symbol="b_1", **_POS),
            Param("flange_thickness", "Thickness of that flange.", unit="mm", symbol="t_1", **_POS),
            Param("web_depth", "Depth of the web.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "length",
                "Clear distance from the column to a secondary beam at least half as deep as the main beam; "
                "otherwise half the clear span of the beam.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "section_modulus_1x",
                "Gross section modulus for the extreme compression fibre.",
                unit="mm**3",
                symbol="W_1x",
                **_POS,
            ),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "M_x/(φ_d·W_1x·f); not more than 1.0.", "1", "U"),
            Output("normalised_slenderness", "λ_n,b; no check needed up to 0.45.", "1", "λ_n,b"),
            Output("critical_stress", "Distortional buckling stress.", "MPa", "σ_cr"),
            Output("stability_factor", "Class b column factor for λ_e.", "1", "φ_d"),
            Output("equivalent_slenderness", "λ_e = π·λ_n,b·√(E/f_y).", "1", "λ_e", intermediate=True),
            Output("gamma", "γ = (b_1/t_w)·√(b_1·t_1/(h_w·t_w)).", "1", "γ", intermediate=True),
            Output("phi_1", "φ_1 of (6.2.7-6).", "1", "φ_1", intermediate=True),
        ),
        formulas=(
            "M_x/(φ_d·W_1x·f) ≤ 1.0",
            "λ_e = π·λ_n,b·√(E/f_y), λ_n,b = √(f_y/σ_cr)",
            "σ_cr = (3.46·b_1·t_1³ + h_w·t_w³·(7.27·γ + 3.3)·φ_1)/(h_w²·(12·b_1·t_1 + 1.78·h_w·t_w))·E",
            "γ = (b_1/t_w)·√(b_1·t_1/(h_w·t_w))",
            "φ_1 = ½·(5.436·γ·h_w²/l² + l²/(5.436·γ·h_w²))",
        ),
        assumptions=("The top flange is held by the concrete slab against lateral movement and twist.",),
        limitations=(
            "Applies to the hogging moment region of frame beams with a concrete slab on the top flange.",
            "If the check fails, the standard requires knee braces or full-width transverse stiffeners at not "
            "more than twice the beam depth.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3204", "mechanical/G-2302", "mechanical/G-3205"),
        formula=_formula,
    )
)
