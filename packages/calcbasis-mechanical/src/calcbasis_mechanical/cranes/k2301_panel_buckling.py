"""mechanical/K-2301 — buckling of a plate panel in a crane girder (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-2301"
SAFETY = {
    "between_stiffeners": {"I": (1.5, 0.075), "II": (1.35, 0.05), "III": (1.25, 0.025)},
    "whole_plate": {"I": (1.71, 0.180), "II": (1.50, 0.125), "III": (1.35, 0.075)},
}


def _direct(alpha: float, ratio: float) -> float:
    """Buckling coefficient for compression and bending, table 23(a), rows i to iv."""
    if ratio >= 0.0:
        shape = 4.0 if alpha >= 1.0 else (alpha + 1.0 / alpha) ** 2
        return shape * 2.1 / (ratio + 1.1)
    bending = 23.9 if alpha >= 2.0 / 3.0 else 15.87 + 1.87 / alpha**2 + 8.6 * alpha**2
    if ratio <= -1.0:
        return bending
    return (1.0 + ratio) * _direct(alpha, 0.0) - ratio * bending + 10.0 * ratio * (1.0 + ratio)


def _formula(v, ctx):
    width, thickness = v["panel_width"], v["thickness"]
    alpha = v["panel_length"] / width
    ratio = v["stress_ratio"]
    sigma, tau = v["compression_stress"], v["shear_stress"]
    if sigma == 0.0 and tau == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the panel has no stress.", hint="Enter compression or shear.")
    basic = math.pi**2 * 1e3 * v["elastic_modulus"] / (12.0 * (1.0 - 0.3**2)) * (thickness / width) ** 2
    k_direct = _direct(alpha, ratio)
    k_shear = 5.34 + 4.0 / alpha**2 if alpha >= 1.0 else 4.0 + 5.34 / alpha**2
    critical, critical_shear = k_direct * basic, k_shear * basic
    psi = max(ratio, -1.0)
    part = sigma / critical
    combined = math.sqrt(sigma**2 + 3.0 * tau**2)
    ideal = combined / (
        (1.0 + psi) / 4.0 * part + math.sqrt(((3.0 - psi) / 4.0 * part) ** 2 + (tau / critical_shear) ** 2)
    )
    base, slope = SAFETY[v["panel"]][v["load_case"]]
    needed = base + slope * ((psi if sigma > 0.0 else 1.0) - 1.0)
    limit = v["yield_strength"]
    usable = min(ideal, limit)
    if ideal > limit * (1.0 + 1e-9):
        ctx.warn(
            "above_yield",
            "The elastic buckling stress is above the yield strength. The page stops at the yield strength.",
        )
    use = needed * combined / usable
    if use > 1.0 + 1e-9:
        ctx.warn("buckling", "The plate can buckle: the safety is below the value of IS 807.")
    return {
        "utilization": 100.0 * use,
        "safety": usable / combined,
        "required_safety": needed,
        "combined_stress": combined,
        "ideal_stress": ideal,
        "usable_stress": usable,
        "critical_stress": critical,
        "critical_shear": critical_shear,
        "coefficient": k_direct,
        "shear_coefficient": k_shear,
        "aspect_ratio": alpha,
        "basic_stress": basic,
        "least_thickness": thickness * math.sqrt(needed * combined / ideal),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate buckling of a web or flange panel of a crane girder",
        version="1.0.0",
        summary="Safety against buckling of a flat plate panel between stiffeners under compression, bending and shear, with the buckling coefficients and safety factors of IS 807.",
        keywords=(
            "crane girder web buckling",
            "plate buckling coefficient",
            "local buckling panel between stiffeners",
            "compression bending shear interaction",
            "IS 807 table 22 23",
            "起重机 腹板 局部稳定",
            "板件屈曲系数",
            "区格 临界应力",
        ),
        inputs=(
            positive("panel_length", "Length of the panel along the girder, between cross stiffeners.", "mm", "a"),
            positive("panel_width", "Width of the panel across the compression.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            optional_zero(
                "compression_stress",
                "Largest compression at the edge, as a positive number.",
                "MPa",
                "σ_1",
                "no compression",
            ),
            Param(
                "stress_ratio",
                "Stress at the other edge over the largest compression: 1 even compression, 0 triangle, -1 pure bending. Tension is negative.",
                unit="1",
                symbol="ψ",
                default=1.0,
                default_reason="even compression, the worst case",
                hard_max=1.0,
                hard_min=-10.0,
            ),
            optional_zero("shear_stress", "Shear stress in the panel.", "MPa", "τ", "no shear"),
            positive("yield_strength", "Yield strength of the plate.", "MPa", "f_y"),
            Param(
                "panel",
                "Panel between stiffeners, or a whole plate without stiffeners.",
                kind="choice",
                choices=tuple(SAFETY),
                default="between_stiffeners",
                default_reason="usual check",
            ),
            Param(
                "load_case",
                "Load case of IS 807: I work without wind, II work with wind, III exceptional loads.",
                kind="choice",
                choices=("I", "II", "III"),
                default="I",
                default_reason="work without wind",
            ),
            positive(
                "elastic_modulus",
                "Modulus of elasticity.",
                "GPa",
                "E",
                required=False,
                default=206.0,
                default_reason="steel, fits the value 1378 in IS 807",
            ),
        ),
        outputs=(
            Output("utilization", "Required safety over safety.", "percent", "η"),
            Output("safety", "Safety against buckling.", "1", "s"),
            Output("required_safety", "Safety that IS 807 asks for.", "1", "s_req"),
            Output("combined_stress", "Combined stress in the panel.", "MPa", "σ_v"),
            Output("ideal_stress", "Combined stress at elastic buckling.", "MPa", "σ_vki"),
            Output("usable_stress", "The same, at most the yield strength.", "MPa", "σ_u"),
            Output("critical_stress", "Compression that buckles the panel without shear.", "MPa", "σ_1ki"),
            Output("critical_shear", "Shear that buckles the panel without compression.", "MPa", "τ_ki"),
            Output("coefficient", "Buckling coefficient for compression.", "1", "K_σ"),
            Output("shear_coefficient", "Buckling coefficient for shear.", "1", "K_τ"),
            Output("aspect_ratio", "Length over width.", "1", "α"),
            Output("basic_stress", "Basic buckling stress of the plate.", "MPa", "σ_c"),
            Output(
                "least_thickness", "Thickness for the required safety at the same stresses, elastic.", "mm", "t_min"
            ),
        ),
        formulas=(
            "α = a/b, σ_c = π²·E/(12·(1 − 0.3²))·(t/b)²",
            "K_σ = 8.4/(ψ + 1.1) for α ≥ 1, (α + 1/α)²·2.1/(ψ + 1.1) for α < 1, with 0 ≤ ψ ≤ 1",
            "K_σ = 23.9 for α ≥ 2/3, 15.87 + 1.87/α² + 8.6·α² for α < 2/3, with ψ ≤ −1",
            "K_σ = (1 + ψ)·K_σ(0) − ψ·K_σ(−1) + 10·ψ·(1 + ψ) for −1 < ψ < 0",
            "K_τ = 5.34 + 4/α² for α ≥ 1, 4 + 5.34/α² for α < 1",
            "σ_1ki = K_σ·σ_c, τ_ki = K_τ·σ_c, σ_v = √(σ_1² + 3·τ²)",
            "σ_vki = σ_v/[(1 + ψ)/4·σ_1/σ_1ki + √(((3 − ψ)/4·σ_1/σ_1ki)² + (τ/τ_ki)²)]",
            "σ_u = min(σ_vki, f_y), s = σ_u/σ_v, η = s_req/s",
            "s_req = 1.5 + 0.075·(ψ − 1), 1.35 + 0.05·(ψ − 1), 1.25 + 0.025·(ψ − 1) between stiffeners, for load cases I, II, III",
            "s_req = 1.71 + 0.18·(ψ − 1), 1.5 + 0.125·(ψ − 1), 1.35 + 0.075·(ψ − 1) for a whole plate",
            "t_min = t·√(s_req·σ_v/σ_vki)",
        ),
        assumptions=(
            "All four edges are held straight and can turn.",
            "For ψ below −1 the interaction and the safety use ψ = −1. For shear alone the safety uses ψ = 1.",
        ),
        limitations=(
            INDIAN,
            "IS 807 asks for a lower stress when the elastic buckling stress is above the elastic limit, but gives no rule. The page stops at the yield strength, so a thick panel can have less reserve than shown.",
            "The stiffeners must be stiff enough to hold the edges. That is a separate check.",
            "The wheel load on the top edge of the web is not included.",
            "The formula for combined stress is printed with errors in IS 807. The page uses the form that gives the two special cases printed below it.",
        ),
        sources=(
            is807(
                "16.1, 16.2, tables 22 and 23(a)",
                "Basic buckling stress, coefficients, combined stress and safety factors. The loads count with impact and duty factor.",
            ),
        ),
        related=(
            "mechanical/G-5001",
            "mechanical/G-5002",
            "mechanical/K-2309",
            "mechanical/K-3007",
        ),
        formula=_formula,
    )
)
