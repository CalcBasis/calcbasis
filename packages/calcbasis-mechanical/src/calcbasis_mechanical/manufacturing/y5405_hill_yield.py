"""mechanical/Y-5405 — hill 1948 yield locus of a rolled sheet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HILL_LOCUS

CALC_ID = "mechanical/Y-5405"


def _formula(v, ctx):
    h = v["r_0"] / (1.0 + v["r_0"])
    g = 1.0 / (1.0 + v["r_0"])
    f = h / v["r_90"]
    n = 0.5 * (f + g) * (1.0 + 2.0 * v["r_45"])

    def effective(x, y, shear):
        # written as a sum of squares, so that rounding never makes it negative
        return math.sqrt(g * x * x + f * y * y + h * (x - y) ** 2 + 2.0 * n * shear * shear)

    base, turn = v["yield_stress"], math.radians(v["direction"])
    s2, c2 = math.sin(turn) ** 2, math.cos(turn) ** 2
    total = effective(v["stress_x"], v["stress_y"], v["shear_stress"])
    if total > base * (1.0 + 1e-9):
        ctx.warn("sheet_yields", "The stresses lie outside the yield locus: the sheet yields.")
    return {
        "coefficient_f": f,
        "coefficient_g": g,
        "coefficient_h": h,
        "coefficient_n": n,
        "directional_yield": base / effective(c2, s2, math.sqrt(s2 * c2)),
        "directional_r": (h + (2.0 * n - f - g - 4.0 * h) * s2 * c2) / (f * s2 + g * c2),
        "biaxial_yield": base / math.sqrt(f + g),
        "plane_strain_yield": base / math.sqrt(g + f * h / (f + h)),
        "effective_stress": total,
        "use": 100.0 * total / base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hill 1948 yield locus of a rolled sheet",
        version="1.0.0",
        summary="Coefficients of Hill's 1948 yield function from three r values, the yield stress and r value in any direction, and the yield stress in even biaxial tension and in plane strain.",
        keywords=(
            "Hill 48",
            "anisotropic yield",
            "r value",
            "yield locus",
            "biaxial yield",
            "屈服轨迹",
            "各向异性",
            "厚向异性系数",
            "双向拉伸",
        ),
        inputs=(
            Param(
                "yield_stress",
                "Yield stress along the rolling direction.",
                unit="MPa",
                symbol="σ_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("r_0", "r value along the rolling direction.", symbol="r_0", hard_min=0.0, hard_min_exclusive=True),
            Param("r_45", "r value at 45°.", symbol="r_45", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "r_90", "r value across the rolling direction.", symbol="r_90", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "direction",
                "Direction of a tensile strip, from the rolling direction.",
                unit="deg",
                symbol="θ",
                required=False,
                default=0.0,
                default_reason="along the rolling direction",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "stress_x",
                "Stress along the rolling direction, for a check.",
                unit="MPa",
                symbol="σ_x",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "stress_y",
                "Stress across the rolling direction.",
                unit="MPa",
                symbol="σ_y",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "shear_stress",
                "Shear stress in the plane of the sheet.",
                unit="MPa",
                symbol="τ_xy",
                required=False,
                default=0.0,
                default_reason="none",
            ),
        ),
        outputs=(
            Output("coefficient_f", "Coefficient F.", "1", "F_h"),
            Output("coefficient_g", "Coefficient G.", "1", "G_h"),
            Output("coefficient_h", "Coefficient H.", "1", "H_h"),
            Output("coefficient_n", "Coefficient N.", "1", "N_h"),
            Output("directional_yield", "Yield stress of a strip in the direction.", "MPa", "σ_θ"),
            Output("directional_r", "r value in the direction.", "1", "r_θ"),
            Output("biaxial_yield", "Yield stress in even biaxial tension.", "MPa", "σ_b"),
            Output("plane_strain_yield", "Yield stress along rolling when the width is held.", "MPa", "σ_p"),
            Output("effective_stress", "Effective stress of the stresses given.", "MPa", "σ_e"),
            Output("use", "Effective stress over the yield stress.", "percent", "u_s"),
        ),
        formulas=(
            "H = r_0/(1 + r_0), G = 1/(1 + r_0), F = H/r_90",
            "N = (F + G)·(1 + 2·r_45)/2",
            "σ_e² = (G + H)·σ_x² − 2·H·σ_x·σ_y + (F + H)·σ_y² + 2·N·τ_xy²",
            "r_θ = (H + (2·N − F − G − 4·H)·sin²θ·cos²θ)/(F·sin²θ + G·cos²θ)",
            "σ_b = σ_0/√(F + G)",
        ),
        assumptions=(
            "The sheet is in plane stress, with its symmetry along and across the rolling direction.",
            "The coefficients come from the r values, so the yield stresses in other directions are predicted, not fitted.",
        ),
        limitations=(
            "For aluminium with r values below 1 the 1948 function gives too low a biaxial yield stress; newer functions (Barlat) need more tests and are not in here.",
        ),
        sources=(HILL_LOCUS,),
        related=(
            "mechanical/Y-5403",
            "mechanical/Y-5402",
            "mechanical/Y-5204",
        ),
        formula=_formula,
    )
)
