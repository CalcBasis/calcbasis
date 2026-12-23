"""mechanical/A-4303 — thin plates under compression, bending and shear (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, load, positive
from ._is8147 import AXIAL, BENDING, IS_NOTE, MODULUS, PROOF_C, ULT, is8147, no_buckling, shear_buckling

CALC_ID = "mechanical/A-4303"


def _exponent(ratio):
    """Exponent n of figure 13, given at stress ratios 1, 0 and -1; straight lines between them."""
    return 1.41 - 0.41 * ratio if ratio >= 0.0 else 1.41 - 0.59 * ratio


def _formula(v, ctx):
    ratio = v["stress_ratio"]
    coefficient = v["buckling_coefficient"]
    if not 2.0e5 <= coefficient <= 1.6e6:
        raise bad(
            "The buckling coefficient is outside figure 12.",
            "Enter it in N/mm2: 2.5e5 for uniform stress, 14.4e5 for bending.",
        )
    slender = coefficient * (v["thickness"] / v["depth"]) ** 2
    share = BENDING if ratio < 1.0 else AXIAL
    cut = no_buckling(v["proof_compression"], v["ultimate_strength"], share)
    allowed = min(slender, cut)
    largest = 0.6 * no_buckling(v["proof_compression"], v["ultimate_strength"])
    shear = min(0.85 * largest, shear_buckling(v["depth"], v["thickness"], v["spacing"], MODULUS.default))
    n = _exponent(ratio)
    first, second = v["compression_stress"] / allowed, v["shear_stress"] / shear
    out = {
        "exponent": n,
        "allowable_compression": allowed,
        "allowable_shear": shear,
        "compression_part": first**n,
        "shear_part": second**2,
    }
    out["utilization"] = first**n + second**2
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The plate does not pass the check.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thin aluminium plates under compression, bending and shear (IS 8147)",
        version="1.0.0",
        summary=(
            "Buckling check of a thin aluminium plate or unstiffened web under axial compression, bending "
            "and shear at the same time, by IS 8147."
        ),
        keywords=(
            "IS 8147 combined compression shear buckling plate",
            "aluminium web interaction bending compression shear",
            "thin aluminium plate buckling coefficient kb",
            "铝合金 印标 薄板 压弯剪 屈曲",
            "铝合金 IS 8147 腹板 组合屈曲",
        ),
        inputs=(
            positive("depth", "Width of the plate across the compression, or clear depth of the web.", "mm", "d"),
            positive("thickness", "Thickness.", "mm", "t"),
            positive("spacing", "Length of the panel; leave out for a long plate.", "mm", "b", required=False),
            load("compression_stress", "Largest compressive stress from axial load and bending.", "MPa", "f_1"),
            Param(
                "stress_ratio",
                "Stress at the other edge over the largest compressive stress; negative for tension.",
                unit="1",
                symbol="f_2/f_1",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            positive(
                "buckling_coefficient",
                (
                    "Buckling coefficient k_b read from figure 12 of the code at 1 − f_2/f_1, in N/mm²: 2.5·10⁵ for "
                    "uniform stress, 4.8·10⁵ for f_2 = 0, 14.4·10⁵ for pure bending."
                ),
                "MPa",
                "k_b",
            ),
            load("shear_stress", "Average shear stress.", "MPa", "f_q"),
            PROOF_C,
            ULT,
        ),
        outputs=(
            Output("utilization", "Result of the check; at most 1.", "1", "U"),
            Output("allowable_compression", "Permissible compressive stress.", "MPa", "p_1"),
            Output("allowable_shear", "Permissible average shear stress.", "MPa", "p_q,av"),
            Output("exponent", "Exponent for the compression part.", "1", "n"),
            Output("compression_part", "Share of compression.", "1", "U_1"),
            Output("shear_part", "Share of shear.", "1", "U_q"),
        ),
        formulas=(
            "p_1 = min(k_b·t²/d², 0.44·f_2c + k·f_u), k = 0.09 for uniform stress, otherwise 0.14",
            "p_q,av from A-3407, with f_2c for the proof stress",
            "n = 1.0 for f_2/f_1 = 1, 1.41 for 0, 2.0 for −1; straight lines between",
            "U_1 = (f_1/p_1)ⁿ, U_q = (f_q/p_q,av)²",
            "U = U_1 + U_q",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "All edges are held against moving out of the plane and can turn.",
        ),
        limitations=(
            IS_NOTE,
            (
                "The axis of figure 12 is printed as 10⁴. Elastic plate theory gives 2.5·10⁵ for uniform "
                "stress, so the axis must mean 10⁵, which this calculation expects."
            ),
            (
                "The whole member must also be checked for column or lateral buckling; its permissible stress "
                "may be lower than p_1."
            ),
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.4.3, 8.3.7.3 and figures 7, 12 and 13", "Buckling under combined stresses."),),
        related=(
            "mechanical/A-3407",
            "mechanical/A-5208",
            "mechanical/A-1611",
            "mechanical/A-4302",
        ),
        formula=_formula,
    )
)
