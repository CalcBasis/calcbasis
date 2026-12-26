"""mechanical/J-6410 — timber beam with a notch at the support (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DEPTH, EC5_SCOPE, F_VD, TIMBER, WIDTH, en1995, scope_error

CALC_ID = "mechanical/J-6410"


_NOTCH = {"solid": 5.0, "glulam": 6.5, "lvl": 4.5}


def _formula(v, ctx):
    depth, left = v["depth"], v["remaining_depth"]
    if left >= depth:
        raise scope_error(CALC_ID, "the remaining depth is not below the full depth.", "Without a notch use J-6404.")
    ratio, factor = left / depth, 1.0
    if v["notch_side"] == "same":
        root = math.sqrt(depth)
        peak = math.sqrt(ratio * (1.0 - ratio))
        peak += 0.8 * v["support_distance"] / depth * math.sqrt(1.0 / ratio - ratio**2)
        factor = min(1.0, _NOTCH[v["timber"]] * (1.0 + 1.1 * v["slope"] ** 1.5 / root) / (root * peak))
        if ratio < 0.5:
            ctx.warn("deep_notch", "The notch takes more than half of the depth, which is poor practice.")
    stress = 1500.0 * v["shear_force"] / (v["crack_factor"] * v["width"] * left)
    use = stress / (factor * v["shear_strength"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam can split at the notch.")
    return {
        "utilization": use,
        "shear_stress": stress,
        "notch_factor": factor,
        "capacity": v["shear_force"] / use,
        "depth_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam with a notch at the support (Eurocode 5)",
        version="1.0.0",
        summary="Shear at the notched end of a timber beam with the reduction factor k_v for the stress peak at the corner of the notch.",
        keywords=(
            "notched beam",
            "notch at support",
            "kv",
            "tapered notch",
            "end notch",
            "切口梁",
            "支座切口",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force at the support.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WIDTH,
            DEPTH,
            Param(
                "remaining_depth",
                "Depth that is left at the support.",
                unit="mm",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_side",
                "same: the notch is at the bottom, on the side of the support. opposite: it is at the top.",
                kind="choice",
                choices=("same", "opposite"),
                required=False,
                default="same",
                default_reason="a notch above the support",
            ),
            Param(
                "support_distance",
                "Distance from the line of the support reaction to the corner of the notch.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            Param(
                "slope",
                "Slope of the notch: length of the taper over its height; 0 for a square notch.",
                symbol="i",
                required=False,
                default=0.0,
                default_reason="a square notch",
                hard_min=0.0,
            ),
            TIMBER,
            F_VD,
            Param(
                "crack_factor",
                "Share of the width that is free of cracks: 0.67 recommended for solid timber and glulam, 1.0 for LVL.",
                symbol="k_cr",
                required=False,
                default=0.67,
                default_reason="solid timber or glulam",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("shear_stress", "Shear stress in the remaining depth.", "MPa", "τ_d"),
            Output("notch_factor", "Reduction factor for the notch.", "1", "k_v"),
            Output("capacity", "Largest design shear force.", "kN", "V_Rd"),
            Output("depth_ratio", "Remaining depth over the full depth.", "1", "α"),
        ),
        formulas=(
            "τ_d = 1.5·V/(k_cr·b·h_ef) ≤ k_v·f_v,d",
            "k_v = min(1, k_n·(1 + 1.1·i^1.5/√h)/(√h·(√(α·(1 - α)) + 0.8·x/h·√(1/α - α²))))",
            "α = h_ef/h, k_n = 5 (solid), 6.5 (glulam), 4.5 (LVL); notch on the opposite side: k_v = 1",
        ),
        assumptions=(
            "The section is a rectangle and the grain runs along the beam.",
            "The crack factor of 6.1.7 also holds at the notch; the equation for notched beams does not show it. Give 1.0 to leave it out.",
        ),
        limitations=(
            EC5_SCOPE,
            "Not for a notch away from the support or with screws or glued plates as reinforcement.",
            "A notch in tension away from the support needs the check for bending with the reduced depth.",
        ),
        sources=(en1995("6.5.2, 6.1.7", "Equations 6.60 to 6.63 and the crack factor."),),
        related=(
            "mechanical/J-6404",
            "mechanical/J-6403",
            "mechanical/J-6401",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)
