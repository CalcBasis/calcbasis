"""mechanical/J-6001 — timber tension member (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-6001"


def _formula(v, ctx):
    net = v["width"] * (v["depth"] - v["hole_width"])
    if net <= 0.0:
        raise scope_error(CALC_ID, "the holes take the whole section.", "Check hole_width.")
    stress = 1000.0 * v["force"] / net
    use = stress / v["tensile_strength"]
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The tensile stress is above the design strength.")
    return {
        "utilization": use,
        "net_area": net,
        "stress": stress,
        "capacity": v["tensile_strength"] * net / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber tension member (GB 50005)",
        version="1.0.0",
        summary="Tension along the grain on the net section of a timber member with holes or notches.",
        keywords=(
            "tension member",
            "net section",
            "tie",
            "轴心受拉",
            "净截面",
            "下弦",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("force", "Design tensile force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hole_width",
                "Sum of the depths of all holes and notches that lie within a length of 150 mm, as seen from the end of the member.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no holes",
                hard_min=0.0,
            ),
            Param(
                "tensile_strength",
                "Design tensile strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("net_area", "Net area.", "mm**2", "A_n"),
            Output("stress", "Tensile stress on the net area.", "MPa", "σ_t"),
            Output("capacity", "Largest design force.", "kN", "N_u"),
        ),
        formulas=(
            "N/A_n ≤ f_t",
            "A_n = b·(h - d)",
        ),
        assumptions=(
            "The holes run through the full width of the section.",
            "The force acts in the centre of the net section.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "If the notches move the net section off the line of the force, use mechanical/J-6201.",
        ),
        sources=(gb50005("5.1.1", "Equation 5.1.1."),),
        related=(
            "mechanical/J-5001",
            "mechanical/J-5002",
            "mechanical/J-6201",
        ),
        formula=_formula,
    )
)
