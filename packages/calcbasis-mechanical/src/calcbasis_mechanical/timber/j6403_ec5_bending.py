"""mechanical/J-6403 — timber beam in bending about one or two axes (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DEPTH, EC5_SCOPE, F_MD, F_MZD, MOMENT_Z, WIDTH, bending_stresses, en1995, two_axes

CALC_ID = "mechanical/J-6403"


def _formula(v, ctx):
    strong, weak = bending_stresses(v)
    k_m = 0.7 if v["product"] == "timber" else 1.0
    use = two_axes(
        0.0, strong / v["bending_strength"], weak / (v["bending_strength_weak"] or v["bending_strength"]), k_m
    )
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending stress is above the design strength.")
    return {
        "utilization": use,
        "stress_strong": strong,
        "stress_weak": weak,
        "moment_capacity": v["bending_strength"] * v["width"] * v["depth"] ** 2 / 6e6,
        "redistribution_factor": k_m,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam in bending about one or two axes (Eurocode 5)",
        version="1.0.0",
        summary="Bending stress of a rectangular timber beam about one or both axes against the design strength, with the factor k_m for biaxial bending.",
        keywords=(
            "timber beam",
            "bending",
            "biaxial bending",
            "purlin",
            "km",
            "木梁受弯",
            "双向受弯",
            "檩条",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "moment",
                "Design moment about the strong axis.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MOMENT_Z,
            WIDTH,
            DEPTH,
            F_MD,
            F_MZD,
            Param(
                "product",
                "timber: solid timber, glulam or LVL. board: other wood-based products.",
                kind="choice",
                choices=("timber", "board"),
                required=False,
                default="timber",
                default_reason="a beam of solid timber, glulam or LVL",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("stress_strong", "Bending stress about the strong axis.", "MPa", "σ_m,y,d"),
            Output("stress_weak", "Bending stress about the weak axis.", "MPa", "σ_m,z,d"),
            Output(
                "moment_capacity", "Moment about the strong axis that the beam can carry on its own.", "kN*m", "M_Rd"
            ),
            Output("redistribution_factor", "Factor k_m.", "1", "k_m"),
        ),
        formulas=(
            "σ_m,y,d = 6·M_y/(b·h²), σ_m,z,d = 6·M_z/(h·b²)",
            "σ_m,y,d/f_m,y,d + k_m·σ_m,z,d/f_m,z,d ≤ 1",
            "k_m·σ_m,y,d/f_m,y,d + σ_m,z,d/f_m,z,d ≤ 1",
            "k_m = 0.7 for timber, 1.0 for boards",
        ),
        assumptions=(
            "The section is a full rectangle without holes.",
            "The compression edge is held sideways, or mechanical/J-6407 shows that it does not matter.",
        ),
        limitations=(
            EC5_SCOPE,
            "Shear, support pressure and deflection need their own checks.",
            "Not for tapered or curved beams.",
        ),
        sources=(en1995("6.1.6", "Equations 6.11 and 6.12 and the factor k_m."),),
        related=(
            "mechanical/J-6404",
            "mechanical/J-6407",
            "mechanical/J-6411",
            "mechanical/J-5101",
            "mechanical/J-6405",
        ),
        formula=_formula,
    )
)
