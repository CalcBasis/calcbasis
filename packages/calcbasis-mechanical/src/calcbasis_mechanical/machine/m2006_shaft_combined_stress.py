"""mechanical/M-2006 — shaft under steady bending, torsion and axial force: equivalent stress and diameter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER, nasa_rp1123, section

CALC_ID = "mechanical/M-2006"

# criterion -> factor α on the torque in M_e = √(M² + (α·T)²)
TORQUE_FACTOR = {"von_mises": math.sqrt(0.75), "tresca": 1.0}

TRESCA = Source(
    title="Maximum shear stress criterion for plane bending and torsion",
    license_status="public_domain",
    note="σ_eq = √(σ² + 4τ²). With σ = M/Z and τ = T/(2Z) this is √(M² + T²)/Z, a factor α = 1 on the torque; the "
    "distortion energy criterion √(σ² + 3τ²) is α = √3/2. The form √(M² + (α·T)²) with a smaller α for a steady "
    "torque is used in Chinese machine design texts; no value of α is suggested here because none was read in "
    "a source that can be cited.",
)


def equivalent_stress(moment: float, torque: float, axial: float, alpha: float, d: float, ratio: float) -> float:
    """Equivalent stress (MPa) for moments in N·mm and the axial force in N (magnitudes)."""
    _polar, zp = section(d, ratio)
    z = 0.5 * zp
    area = 0.25 * math.pi * d * d * (1.0 - ratio * ratio)
    return math.hypot(moment / z + axial / area, alpha * torque / z)


def _formula(v, ctx):
    moment, torque, axial = v["bending_moment"] * 1e3, v["torque"] * 1e3, abs(v["axial_force"]) * 1e3
    if moment == 0.0 and torque == 0.0 and axial == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: all loads are zero.", hint="Give a moment, torque or force.")
    d = v["outer_diameter"]
    ratio = v["inner_diameter"] / d
    if v["criterion"] == "torque_factor":
        alpha = v["torque_factor"]
        if alpha is None:
            raise CalcError(
                "missing_input",
                f'{CALC_ID}: criterion "torque_factor" needs torque_factor.',
                hint="Give α, or choose von_mises or tresca.",
            )
    else:
        alpha = TORQUE_FACTOR[v["criterion"]]
        if v["torque_factor"] is not None:
            ctx.warn("torque_factor_ignored", 'torque_factor is used only with the criterion "torque_factor".')
    _polar, zp = section(d, ratio)
    z = 0.5 * zp
    area = 0.25 * math.pi * d * d * (1.0 - ratio * ratio)
    stress = equivalent_stress(moment, torque, axial, alpha, d, ratio)
    out = {
        "equivalent_stress": stress,
        "bending_stress": moment / z,
        "axial_stress": axial / area,
        "shear_stress": torque / zp,
        "equivalent_moment": stress * z / 1e3,
        "torque_factor_used": alpha,
    }
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["utilization"] = stress / allowable
        low = high = d
        while equivalent_stress(moment, torque, axial, alpha, high, ratio) > allowable:
            high *= 2.0
        while equivalent_stress(moment, torque, axial, alpha, low, ratio) < allowable:
            low *= 0.5
        for _ in range(100):
            middle = 0.5 * (low + high)
            if equivalent_stress(moment, torque, axial, alpha, middle, ratio) > allowable:
                low = middle
            else:
                high = middle
        out["required_diameter"] = high
        if stress > allowable:
            ctx.warn(
                "above_allowable",
                f"The equivalent stress {stress:.4g} MPa is above the allowable {allowable:g} MPa; the shaft needs "
                f"an outside diameter of {high:.4g} mm at the same bore ratio.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft under bending, torsion and axial force: equivalent stress and required diameter",
        version="1.0.0",
        summary=(
            "Bending, axial and shear stress of a solid or hollow round shaft under steady load, combined into "
            "one equivalent stress by the distortion energy or maximum shear criterion, or with a factor α on "
            "the torque. With an allowable stress it gives the utilization and the diameter needed."
        ),
        keywords=(
            "shaft design",
            "combined bending and torsion",
            "equivalent bending moment",
            "von Mises shaft",
            "shaft diameter",
            "static strength of a shaft",
            "弯扭合成",
            "当量弯矩",
            "当量应力",
            "轴的强度校核",
            "轴径计算",
            "第三强度理论",
            "第四强度理论",
        ),
        inputs=(
            Param(
                "bending_moment",
                "Bending moment at the section; for two planes the resultant √(M_x² + M_y²).",
                unit="N*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param("torque", "Torque at the section.", unit="N*m", symbol="T", hard_min=0.0),
            Param(
                "axial_force",
                "Axial force; the sign does not matter because bending gives both signs of stress.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="no axial force",
            ),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            Param(
                "criterion",
                "von_mises: distortion energy, for ductile steel. tresca: maximum shear stress, more cautious. "
                "torque_factor: √(M² + (α·T)²) with your own α.",
                kind="choice",
                choices=("von_mises", "tresca", "torque_factor"),
                default="von_mises",
                default_reason="distortion energy, as in NASA RP-1123",
            ),
            Param(
                "torque_factor",
                "Factor α on the torque, only for the criterion torque_factor.",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "allowable_stress",
                "Allowable normal stress, for example yield strength over the safety factor (optional).",
                unit="MPa",
                symbol="σ_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_stress", "Equivalent stress at the surface.", "MPa", "σ_eq"),
            Output("utilization", "Equivalent stress over the allowable stress.", "1", "u"),
            Output("required_diameter", "Outside diameter for the allowable stress, same bore ratio.", "mm", "d_req"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_b"),
            Output("axial_stress", "Axial stress (magnitude).", "MPa", "σ_a"),
            Output("shear_stress", "Torsional shear stress.", "MPa", "τ"),
            Output("equivalent_moment", "Bending moment that alone gives the equivalent stress.", "N*m", "M_e"),
            Output("torque_factor_used", "Factor on the torque that was used.", "1", "α", intermediate=True),
        ),
        formulas=(
            "k = d_i/d",
            "Z = π·d³·(1 − k⁴)/32",
            "A = π·d²·(1 − k²)/4",
            "σ_b = M/Z, σ_a = |F|/A, τ = T/(2Z)",
            "σ_eq = √((σ_b + σ_a)² + (α·T/Z)²)",
            "α = √3/2 (von Mises), 1 (Tresca)",
            "M_e = σ_eq·Z",
        ),
        assumptions=(
            "Steady loads on a ductile material, linear elastic, nominal stresses.",
            "Transverse shear is neglected; it is zero where the bending stress is largest.",
        ),
        limitations=(
            "Not a fatigue check: in a rotating shaft the bending stress alternates and notches govern.",
            "Column buckling under an axial compression is not checked.",
            "For brittle materials multiply the loads by the stress concentration factors and use the tensile "
            "strength.",
        ),
        checks=(BORE_CHECK,),
        sources=(
            nasa_rp1123(
                "Eqs. (3) to (6)",
                "σ_ef = 32/(π·d³)·B·{[M + F·d·(1 + k²)/8]² + ¾·T²}^½ with B = 1/(1 − k⁴), and the diameter that "
                "keeps it at the yield strength over the safety factor. Recommends safety factors of 1.3 to 6, "
                "and not below 1.5 without special reasons.",
            ),
            TRESCA,
        ),
        related=("mechanical/M-2001", "mechanical/M-2005", "mechanical/V-7103", "mechanical/M-2205"),
        formula=_formula,
    )
)
