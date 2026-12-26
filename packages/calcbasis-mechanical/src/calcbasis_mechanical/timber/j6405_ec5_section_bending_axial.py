"""mechanical/J-6405 — timber section in bending with tension or compression (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DEPTH, EC5_SCOPE, F_MD, F_MZD, MOMENT_Y, MOMENT_Z, WIDTH, bending_stresses, en1995, two_axes

CALC_ID = "mechanical/J-6405"


def _formula(v, ctx):
    axial = 1000.0 * v["axial_force"] / (v["width"] * v["depth"])
    part = abs(axial) / v["axial_strength"]
    if axial < 0.0:
        ctx.warn("check_buckling", "The member is in compression: check buckling with mechanical/J-6406 as well.")
        part = part**2
    strong, weak = bending_stresses(v)
    k_m = 0.7 if v["product"] == "timber" else 1.0
    use = two_axes(
        part, strong / v["bending_strength"], weak / (v["bending_strength_weak"] or v["bending_strength"]), k_m
    )
    if use > 1.0 + 1e-9 or abs(axial) > v["axial_strength"] * (1.0 + 1e-9):
        ctx.warn("overloaded", "The section is not strong enough for these forces together.")
    return {
        "utilization": use,
        "axial_stress": axial,
        "stress_strong": strong,
        "stress_weak": weak,
        "axial_part": part,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber section in bending with tension or compression (Eurocode 5)",
        version="1.0.0",
        summary="Strength of a rectangular timber section under an axial force with bending about one or two axes, without buckling.",
        keywords=(
            "combined bending and tension",
            "combined bending and compression",
            "tie beam",
            "rafter",
            "bottom chord",
            "拉弯",
            "压弯",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param("axial_force", "Design axial force; tension positive, compression negative.", unit="kN", symbol="N"),
            MOMENT_Y,
            MOMENT_Z,
            WIDTH,
            DEPTH,
            Param(
                "axial_strength",
                "Design strength along the grain: in tension for a pull, in compression for a push.",
                unit="MPa",
                symbol="f_0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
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
            Output("axial_stress", "Axial stress; tension positive.", "MPa", "σ_0,d"),
            Output("stress_strong", "Bending stress about the strong axis.", "MPa", "σ_m,y,d"),
            Output("stress_weak", "Bending stress about the weak axis.", "MPa", "σ_m,z,d"),
            Output("axial_part", "Part of the axial force in the sum.", "1", "U_N"),
        ),
        formulas=(
            "tension: U_N = σ_0,d/f_0,d",
            "compression: U_N = (σ_0,d/f_0,d)²",
            "U = U_N + max(σ_m,y,d/f_m,y,d + k_m·σ_m,z,d/f_m,z,d, k_m·σ_m,y,d/f_m,y,d + σ_m,z,d/f_m,z,d)",
        ),
        assumptions=(
            "The section is a full rectangle; take the net width if holes weaken it.",
            "The moments include the effect of an axial force that acts off centre.",
        ),
        limitations=(
            EC5_SCOPE,
            "Buckling and lateral buckling are not included.",
            "The square for compression reflects that timber yields in compression; it is not allowed for tension.",
        ),
        sources=(en1995("6.2.3, 6.2.4", "Equations 6.17 to 6.20."),),
        related=(
            "mechanical/J-6403",
            "mechanical/J-6406",
            "mechanical/J-6407",
            "mechanical/J-6401",
        ),
        formula=_formula,
    )
)
