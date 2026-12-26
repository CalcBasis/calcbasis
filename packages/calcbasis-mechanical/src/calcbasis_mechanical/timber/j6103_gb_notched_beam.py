"""mechanical/J-6103 — notched timber beam at the support (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-6103"


def _formula(v, ctx):
    depth, left = v["depth"], v["remaining_depth"]
    if left >= depth:
        raise scope_error(CALC_ID, "the net depth is not below the full depth.", "Without a notch use J-6102.")
    stress = 1500.0 * v["shear_force"] / (v["width"] * left) * (depth / left) ** 2
    use, share, limit = stress / v["shear_strength"], 1.0 - left / depth, 0.25 if v["product"] == "sawn" else 0.1
    if share > limit * (1.0 + 1e-9):
        ctx.warn("notch_too_deep", "The notch is deeper than the standard allows at a support.")
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam can split at the notch.")
    return {
        "utilization": use,
        "shear_stress": stress,
        "capacity": v["shear_force"] / use,
        "notch_share": share,
        "notch_limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Notched timber beam at the support (GB 50005)",
        version="1.0.0",
        summary="Shear at the support of a rectangular timber beam with a notch on its tension side, and the limit for the depth of the notch.",
        keywords=(
            "notched beam",
            "end notch",
            "切口",
            "支座切口",
            "木梁受剪",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force at the support, with all loads.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "remaining_depth",
                "Net depth at the notch.",
                unit="mm",
                symbol="h_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "product",
                "sawn or glulam.",
                kind="choice",
                choices=("sawn", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn timber",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("shear_stress", "Shear stress with the effect of the notch.", "MPa", "τ_v"),
            Output("capacity", "Largest design shear force.", "kN", "V_u"),
            Output("notch_share", "Depth of the notch over the depth of the beam.", "1", "r"),
            Output("notch_limit", "Largest share that the standard allows.", "1", "r_lim"),
        ),
        formulas=(
            "3·V/(2·b·h_n)·(h/h_n)² ≤ f_v",
            "(h - h_n)/h ≤ 1/4 (sawn), 1/10 (glulam)",
        ),
        assumptions=("The beam is simply supported and the notch is at the bottom, above the support.",),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "No notch is allowed near a support with a negative moment.",
            "The formula does not reward a taper, although the standard recommends one.",
        ),
        sources=(gb50005("5.2.6, 5.2.7", "Equation 5.2.7 and the limits for notches."),),
        related=(
            "mechanical/J-6102",
            "mechanical/J-6101",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
