"""mechanical/G-9407 — sign or billboard on a single circular hollow post: bending, torsion and deflection."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9407"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Cantilever post under an eccentric sign load (statics and elementary beam and torsion theory)",
    license_status="own_derivation",
    note="Wind force on the sign F = q·B·H at the sign centre, height z above the base and eccentric by e from the "
    "post axis; optional wind on the post w per unit length up to the post top L. Base moment M = F·z + w·L²/2, "
    "torque T = F·e, shear V = F + w·L. Circular hollow section: W = π(D⁴ − d⁴)/(32D), W_t = 2W, A = π(D² − d²)/4; "
    "σ = M/W, τ = T/W_t + 2V/A (peak shear of a thin tube at the neutral axis, taken as coincident, which is "
    "conservative), σ_eq = √(σ² + 3τ²). Deflection at the sign centre F·z³/(3EI) + w·z²(6L² − 4Lz + z²)/(24EI); "
    "twist T·z/(GJ). No code coefficient; the wind pressure comes from the wind code in use.",
)


def chs_properties(d_out: float, t: float) -> dict[str, float]:
    """Area, I, W, J of a circular hollow section (mm units)."""
    d_in = d_out - 2.0 * t
    i = math.pi * (d_out**4 - d_in**4) / 64.0
    return {"A": math.pi * (d_out**2 - d_in**2) / 4.0, "I": i, "W": 2.0 * i / d_out, "J": 2.0 * i}


def _formula(v, ctx):
    q, bw, hs, z, e = v["wind_pressure"], v["sign_width"], v["sign_height"], v["sign_centre_height"], v["eccentricity"]
    dd, t, f, w = v["post_diameter"], v["post_thickness"], v["design_strength"], v["post_wind_load"]
    length = v["post_length"] if v["post_length"] is not None else z + hs / 2.0
    if 2 * t >= dd:
        raise CalcError("invalid_value", "The wall thickness must be less than half the diameter.",
                        hint="Check post_diameter and post_thickness.")  # fmt: skip
    if length < z:
        raise CalcError(
            "invalid_value", "The post must reach the sign centre.", hint="post_length ≥ sign_centre_height."
        )
    s = chs_properties(dd, t)
    force = q * bw * hs  # kN (kN/m² · m · m)
    m = force * z + w * length**2 / 2.0  # kN·m
    torque = force * e
    shear = force + w * length
    sigma = m * 1e6 / s["W"]
    tau = torque * 1e6 / (2.0 * s["W"]) + 2.0 * shear * 1e3 / s["A"]
    seq = math.sqrt(sigma**2 + 3.0 * tau**2)
    ei = v["elastic_modulus"] * s["I"] * 1e-9  # kN·m²
    gj = v["elastic_modulus"] / 2.6 * s["J"] * 1e-9
    defl = force * z**3 / (3.0 * ei) + w * z**2 * (6 * length**2 - 4 * length * z + z**2) / (24.0 * ei)
    if seq > f:
        ctx.warn("stress_exceeded", f"The equivalent stress {seq:.0f} MPa exceeds {f:.0f} MPa.")
    return {
        "sign_force": force,
        "base_moment": m,
        "base_torque": torque,
        "base_shear": shear,
        "bending_stress": sigma,
        "shear_stress": tau,
        "equivalent_stress": seq,
        "stress_ratio": seq / f,
        "deflection": defl * 1e3,
        "twist": math.degrees(torque * z / gj),
        "section_modulus": s["W"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sign or billboard on a single post: bending and torsion",
        version="1.0.0",
        summary=(
            "Base moment, torque and shear of a single circular hollow post carrying a sign panel under wind, "
            "with the sign centre offset from the post axis; bending, torsional and shear stress combined by von "
            "Mises, deflection and twist at the sign centre."
        ),
        keywords=(
            "sign post",
            "billboard post",
            "signboard torsion",
            "single pole sign",
            "广告牌",
            "标志牌 立柱",
            "单立柱 弯扭",
        ),
        inputs=(
            Param(
                "wind_pressure",
                "Design wind pressure on the sign, force coefficient included.",
                unit="kN/m**2",
                symbol="q",
                **_POS,
            ),
            Param("sign_width", "Sign width.", unit="m", symbol="B", **_POS),
            Param("sign_height", "Sign height.", unit="m", symbol="H", **_POS),
            Param("sign_centre_height", "Height of the sign centre above the post base.", unit="m", symbol="z", **_POS),
            Param(
                "eccentricity",
                "Horizontal distance from the post axis to the sign centre (0 for a centred sign).",
                unit="m",
                symbol="e",
                hard_min=0.0,
            ),
            Param("post_diameter", "Post outside diameter.", unit="mm", symbol="D", **_POS),
            Param("post_thickness", "Post wall thickness.", unit="mm", symbol="t", **_POS),
            Param("design_strength", "Design strength of the post steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "post_length",
                "Post length above the base; leave empty to stop at the top of the sign.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "post_wind_load",
                "Wind load on the post itself per unit length.",
                unit="kN/m",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="Sign load only.",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity (G = E/2.6).",
                unit="MPa",
                symbol="E",
                required=False,
                default=206000.0,
                default_reason="Steel, as in GB 50017.",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("base_moment", "Bending moment at the post base.", "kN*m", "M"),
            Output("base_torque", "Torque in the post.", "kN*m", "T"),
            Output("base_shear", "Shear at the post base.", "kN", "V"),
            Output("equivalent_stress", "Von Mises stress at the base.", "MPa", "σ_eq"),
            Output("stress_ratio", "σ_eq/f.", "1", "σ_eq/f"),
            Output("deflection", "Horizontal deflection at the sign centre.", "mm", "δ"),
            Output("twist", "Twist of the post at the sign centre.", "deg", "φ"),
            Output("sign_force", "Wind force on the sign.", "kN", "F", intermediate=True),
            Output("bending_stress", "M/W.", "MPa", "σ", intermediate=True),
            Output("shear_stress", "T/W_t + 2V/A.", "MPa", "τ", intermediate=True),
            Output("section_modulus", "W.", "mm**3", "W", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "F = q·B·H,   M = F·z + w·L²/2,   T = F·e,   V = F + w·L",
            "σ = M/W,   τ = T/(2W) + 2V/A,   σ_eq = √(σ² + 3τ²)",
            "δ = F·z³/(3EI) + w·z²(6L² − 4Lz + z²)/(24EI),   φ = T·z/(GJ)",
        ),
        assumptions=("Post fixed at the base; circular hollow section; elastic small deflection.",),
        limitations=(
            "Wind pressures, fatigue of the base detail, local buckling of thin tubes and two-post signs are not "
            "covered.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9403",),
        formula=_formula,
    )
)
