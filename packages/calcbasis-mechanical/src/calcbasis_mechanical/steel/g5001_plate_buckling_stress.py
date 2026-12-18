"""mechanical/G-5001 — elastic critical buckling stress of a rectangular plate under in-plane direct stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5001"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

THEORY = Source(
    title="Elastic buckling of flat rectangular plates (Timoshenko & Gere, Theory of Elastic Stability; "
    "Gerard & Becker, Handbook of Structural Stability Part I, NACA TN 3781, 1957)",
    license_status="public_domain",
    note="σ_cr = k·π²·E/(12·(1 − ν²))·(t/b)². For a plate simply supported on all four edges under uniform "
    "compression k = (m·b/a + a/(m·b))². Long-plate coefficients for other edge conditions: 6.97 both edges "
    "clamped, 5.42 one clamped and one simply supported, 0.425 one simply supported and one free, 1.277 "
    "one clamped and one free.",
)
GRADIENT = Source(
    title="EN 1993-1-5:2006 Table 4.1, buckling factor of internal compression elements under a stress gradient",
    publisher="CEN",
    license_status="cited_only",
    note="The expressions for k_σ as a function of the stress ratio ψ, valid for 1 ≥ ψ ≥ −3. Checked against the "
    "text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18. Their end values, 4.0 for uniform "
    "compression and 23.9 for pure bending, agree with plate theory.",
)

LONG_PLATE = {
    "simply_supported": 4.0,
    "clamped": 6.97,
    "clamped_simply_supported": 5.42,
    "simply_supported_free": 0.425,
    "clamped_free": 1.277,
}


def uniform_factor(aspect: float) -> tuple[float, int]:
    """k and number of half-waves for a plate simply supported on four edges, uniform compression."""
    best, waves = min(((m / aspect + aspect / m) ** 2, m) for m in range(1, max(2, int(aspect) + 3)))
    return best, waves


def gradient_factor(psi: float) -> float:
    """k_σ of a long plate simply supported on both edges, stress ratio ψ = σ2/σ1 (σ1 the larger compression)."""
    if psi >= 1.0:
        return 4.0
    if psi > 0.0:
        return 8.2 / (1.05 + psi)
    if psi > -1.0:
        return 7.81 - 6.29 * psi + 9.78 * psi**2
    return 5.98 * (1.0 - psi) ** 2


def euler_stress(modulus: float, poisson: float, thickness: float, width: float) -> float:
    return math.pi**2 * modulus / (12.0 * (1.0 - poisson**2)) * (thickness / width) ** 2


def _formula(v, ctx):
    b, t = v["width"], v["thickness"]
    edges = v["edges"]
    psi = v["stress_ratio"]
    length = v["length"]
    waves = 0.0
    if edges == "simply_supported":
        if psi < 1.0:
            k = gradient_factor(psi)
            if length is not None and length < b:
                ctx.warn(
                    "short_plate_gradient",
                    "The stress-gradient factor is for a long plate; a plate shorter than its width has a "
                    "higher factor, so the result is conservative.",
                )
        elif length is not None:
            k, m = uniform_factor(length / b)
            waves = float(m)
        else:
            k = 4.0
    else:
        if psi < 1.0:
            raise CalcError(
                "out_of_scope",
                f'A stress gradient is covered only for a plate simply supported on both edges; edges is "{edges}".',
                hint='Use stress_ratio 1 (uniform compression) for this edge condition, or edges "simply_supported".',
            )
        k = LONG_PLATE[edges]
        if length is not None and length < b:
            ctx.warn(
                "short_plate",
                "The coefficient is the long-plate value; a plate shorter than its width buckles at a "
                "higher stress, so the result is conservative.",
            )
    sigma_e = euler_stress(v["elastic_modulus"], v["poisson_ratio"], t, b)
    sigma_cr = k * sigma_e
    out = {
        "critical_stress": sigma_cr,
        "buckling_factor": k,
        "reference_stress": sigma_e,
        "width_to_thickness": b / t,
    }
    if waves:
        out["half_waves"] = waves
    fy = v["yield_strength"]
    if fy is not None:
        out["plate_slenderness"] = math.sqrt(fy / sigma_cr)
        if sigma_cr > fy:
            ctx.warn(
                "yields_before_buckling",
                "The elastic critical stress is above the yield strength: the plate yields before it "
                "buckles elastically, and the critical stress is not a usable strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic buckling stress of a rectangular plate",
        version="1.0.0",
        summary=(
            "Elastic critical stress of a flat rectangular plate compressed in its plane, σ_cr = "
            "k·π²·E/(12·(1 − ν²))·(t/b)². The buckling factor k covers five conditions of the unloaded edges, "
            "the effect of plate length for a plate simply supported all round, and a linear stress "
            "gradient from uniform compression through pure bending. Also returns the plate slenderness "
            "√(f_y/σ_cr) when the yield strength is given."
        ),
        keywords=(
            "plate buckling stress",
            "buckling coefficient k",
            "elastic critical stress of plate",
            "local buckling",
            "plate slenderness",
            "stress gradient buckling factor",
            "板件屈曲",
            "屈曲系数",
            "弹性屈曲应力",
            "局部屈曲",
            "薄板稳定",
        ),
        inputs=(
            Param("width", "Width of the plate across the direction of stress.", unit="mm", symbol="b", **_POS),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "edges",
                "Support of the two unloaded (longitudinal) edges. The loaded edges are simply supported.",
                kind="choice",
                choices=tuple(LONG_PLATE),
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
                default=0.3,
                default_reason="0.3 is the usual value for steel in the elastic range.",
            ),
            Param(
                "stress_ratio",
                "Ratio of the stress at one edge to the larger compressive stress at the other: 1 uniform "
                "compression, 0 triangular, −1 pure bending. Compression positive.",
                symbol="ψ",
                hard_min=-3.0,
                hard_max=1.0,
                default=1.0,
                default_reason="Uniform compression unless a gradient is given.",
            ),
            Param(
                "length",
                "Length of the plate in the direction of stress. Leave out for a long plate.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength, for the plate slenderness.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_stress", "Elastic critical buckling stress, at the more compressed edge.", "MPa", "σ_cr"),
            Output("buckling_factor", "Buckling factor.", "1", "k"),
            Output("plate_slenderness", "Plate slenderness √(f_y/σ_cr), when the yield strength is given.", "1", "λ_p"),
            Output("half_waves", "Number of buckling half-waves along the length.", "1", "m"),
            Output("reference_stress", "Reference stress π²·E/(12·(1 − ν²))·(t/b)².", "MPa", "σ_E", intermediate=True),
            Output("width_to_thickness", "Width divided by thickness.", "1", "b/t", intermediate=True),
        ),
        formulas=(
            "σ_E = π²·E/(12·(1 − ν²))·(t/b)²",
            "σ_cr = k·σ_E",
            "k = (m·b/a + a/(m·b))²",
            "k = 8.2/(1.05 + ψ)",
            "k = 7.81 − 6.29·ψ + 9.78·ψ²",
            "k = 5.98·(1 − ψ)²",
            "λ_p = √(f_y/σ_cr)",
        ),
        assumptions=(
            "The plate is flat, isotropic and elastic, and the loaded edges are simply supported.",
            "k = (m·b/a + a/(m·b))² is for four simply supported edges under uniform compression, with m the "
            "number of half-waves that gives the lowest value; for a long plate it is 4.",
            "The three expressions in ψ apply for 1 > ψ > 0, 0 ≥ ψ > −1 and −1 ≥ ψ ≥ −3 to a long plate "
            "simply supported on both edges.",
            "Long-plate factors for the other edge conditions: 6.97 (clamped), 5.42 (clamped and simply "
            "supported), 0.425 (simply supported and free), 1.277 (clamped and free).",
        ),
        limitations=(
            "This is the elastic critical stress, not a design resistance: post-buckling strength, "
            "imperfections and yielding are handled by effective width or reduction factor methods.",
            "Stress gradients with a free edge, shear and combined loading are not covered here; see G-5002 "
            "and G-5003.",
        ),
        sources=(THEORY, GRADIENT),
        related=("mechanical/G-5002", "mechanical/G-5003", "mechanical/G-3408"),
        formula=_formula,
    )
)
