"""mechanical/J-9302 — stacked timber beams that share a load (GB/T 50165)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import gb50165, missing

CALC_ID = "mechanical/J-9302"


def _section(beam):
    """Moment of inertia, section modulus, and shear stress of a unit force."""
    h = beam["depth"]
    if not beam["width"]:
        return math.pi * h**4 / 64.0, math.pi * h**3 / 32.0, 16.0 / (3.0 * math.pi * h**2)
    return beam["width"] * h**3 / 12.0, beam["width"] * h**2 / 6.0, 1.5 / (beam["width"] * h)


def _formula(v, ctx):
    if v["shear"] > 0.0 and v["shear_strength"] is None:
        raise missing(CALC_ID, "a shear force needs shear_strength.", "Give the design shear strength.")
    parts = [_section(beam) for beam in v["beams"]]
    total = sum(part[0] for part in parts)
    if v["lengths"] == "equal":
        shares = [part[0] / total for part in parts]
    else:
        shares = [0.0] * (len(parts) - 1) + [1.0]
    bending = [1e6 * v["moment"] * k / part[1] for k, part in zip(shares, parts, strict=True)]
    shear = [1e3 * v["shear"] * k * part[2] for k, part in zip(shares, parts, strict=True)]
    uses = [
        max(m / v["bending_strength"], t / v["shear_strength"] if v["shear_strength"] else 0.0)
        for m, t in zip(bending, shear, strict=True)
    ]
    worst = max(range(len(uses)), key=lambda i: uses[i])
    if uses[worst] > 1.0 + 1e-9:
        ctx.warn("overloaded", "At least one beam is overstressed.")
    return {
        "utilization": uses[worst],
        "critical_beam": float(worst + 1),
        "critical_share": shares[worst],
        "bending_stress": bending[worst],
        "shear_stress": max(shear),
        "lowest_share": shares[-1],
        "total_inertia": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stacked timber beams that share a load (GB/T 50165)",
        version="1.0.0",
        summary="Shares the load among timber beams that lie on top of each other without joints by their moments of inertia, and checks bending and shear of each.",
        keywords=(
            "stacked beams",
            "loose beams",
            "load sharing",
            "heritage building",
            "叠合梁",
            "叠梁",
            "惯性矩分配",
            "古建筑",
            "木梁",
            "GB/T 50165",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "beams",
                "The beams from top to bottom.",
                kind="table",
                fields=(
                    Param(
                        "depth",
                        "Depth of the beam, or the diameter of a round one.",
                        unit="mm",
                        symbol="h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "width",
                        "Width. 0 stands for a round beam.",
                        unit="mm",
                        symbol="b",
                        required=False,
                        default=0.0,
                        default_reason="round beam",
                        hard_min=0.0,
                    ),
                ),
                min_rows=2,
                max_rows=6,
            ),
            Param(
                "lengths",
                "equal: all beams reach the same supports. short_top: the upper ones are shorter, so the lowest beam takes all.",
                kind="choice",
                choices=("equal", "short_top"),
                required=False,
                default="equal",
                default_reason="beams over the same supports",
            ),
            Param(
                "moment",
                "Design moment of the whole stack.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear",
                "Design shear force of the whole stack.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="bending only",
                hard_min=0.0,
            ),
            Param(
                "bending_strength",
                "Design bending strength, reduced for age with mechanical/J-9301.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength, needed with a shear force.",
                unit="MPa",
                symbol="f_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("critical_beam", "Beam with the highest use, counted from the top.", "1", "j"),
            Output("critical_share", "Share of the load on this beam.", "1", "k_j"),
            Output("bending_stress", "Its bending stress.", "MPa", "σ_m"),
            Output("shear_stress", "Largest shear stress of all beams.", "MPa", "τ"),
            Output("lowest_share", "Share of the load on the lowest beam.", "1", "k_n"),
            Output("total_inertia", "Sum of the moments of inertia.", "mm**4", "I_t"),
        ),
        formulas=(
            "k_j = I_j/Σ I",
            "σ_m = k_j·M/W_j ≤ f_m",
            "τ = 1.5·k_j·V/A_j, or 4/3 for round beams, ≤ f_v",
            "k_n = 1 if the upper beams are shorter",
        ),
        assumptions=(
            "The beams slide freely on each other and bend alike, so each one takes the share of its stiffness.",
            "All beams are of the same wood.",
        ),
        limitations=(
            "Follows GB/T 50165-2020, F.0.8.",
            "Keys, pegs or glue between the beams make the stack stiffer; for those use mechanical/J-6503.",
            "Use the section that is left after rot, insects and cracks.",
            "Beams of different length above each other: only the lowest counts.",
        ),
        sources=(
            gb50165("F.0.8", "Shares by the moments of inertia; the lower beam takes all if the upper one is shorter."),
        ),
        related=(
            "mechanical/J-9301",
            "mechanical/J-6101",
            "mechanical/J-6503",
        ),
        formula=_formula,
    )
)
