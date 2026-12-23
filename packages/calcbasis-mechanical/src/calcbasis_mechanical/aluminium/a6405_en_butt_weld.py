"""mechanical/A-6405 — butt welds in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_W, bad, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-6405"


def _formula(v, ctx):
    plate = v["thickness"]
    throat = plate
    if v["penetration"] == "partial":
        throat = need(v, "throat", "A weld with partial penetration")
        if throat > plate:
            raise bad("The throat is larger than the plate thickness.", "Check throat and thickness.")
        ctx.warn("secondary_only", "The code allows partial penetration only for secondary parts that carry no load.")
    length = v["length"] - (2.0 * plate if v["run_off_plates"] == "no" else 0.0)
    if length <= 0.0:
        raise bad("No weld length is left after the ends.", "Use a longer weld or run-off plates.")
    area = throat * length
    strength = v["weld_strength"] / v["gamma_mw"]
    normal, shear = v["normal_force"] * 1.0e3 / area, v["shear_force"] * 1.0e3 / area
    combined = sqrt(normal**2 + 3.0 * shear**2)
    use = combined / strength
    passes(ctx, use, "The weld")
    return {
        "utilization": use,
        "normal_stress": normal,
        "shear_stress": shear,
        "combined_stress": combined,
        "normal_resistance": area * strength / 1.0e3,
        "shear_resistance": area * strength / sqrt(3.0) / 1.0e3,
        "effective_length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Butt welds in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Strength of the weld metal of an aluminium butt weld by Eurocode 9, under force across the weld, shear "
            "along it, or both."
        ),
        keywords=(
            "butt weld aluminium Eurocode 9",
            "aluminum groove weld strength fw gamma Mw",
            "full penetration butt weld EN 1999",
            "欧标铝合金 对接焊缝",
            "EN 1999 对接焊缝承载力 铝",
        ),
        inputs=(
            load("normal_force", "Design force across the weld, tension or compression.", "kN", "N_Ed"),
            load("shear_force", "Design shear force along the weld.", "kN", "V_Ed"),
            positive("length", "Total length of the weld.", "mm", "L_w"),
            positive("thickness", "Thickness of the thinner part.", "mm", "t"),
            choice(
                "penetration",
                "Full or partial penetration.",
                "full",
                "partial",
                default="full",
                default_reason="Required for parts that carry load.",
            ),
            positive("throat", "Throat of a weld with partial penetration.", "mm", "t_e", required=False),
            choice(
                "run_off_plates",
                "yes if run-on and run-off plates are used at the weld ends.",
                "no",
                "yes",
                default="no",
                default_reason="Gives the shorter effective length.",
            ),
            positive(
                "weld_strength",
                "Characteristic strength of the weld metal for the alloy and filler, table 8.8.",
                "MPa",
                "f_w",
            ),
            GAMMA_W,
        ),
        outputs=(
            Output("utilization", "Combined stress over design strength.", "1", "U"),
            Output("normal_stress", "Stress across the weld.", "MPa", "σ_Ed"),
            Output("shear_stress", "Shear stress along the weld.", "MPa", "τ_Ed"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_c"),
            Output("normal_resistance", "Force across the weld that it carries alone.", "kN", "N_Rd"),
            Output("shear_resistance", "Shear force that it carries alone.", "kN", "V_Rd"),
            Output("effective_length", "Effective length.", "mm", "L_e", intermediate=True),
        ),
        formulas=(
            "L_e = L_w − 2·t; L_e = L_w with run-off plates",
            "σ_Ed = N_Ed/(t_e·L_e), τ_Ed = V_Ed/(t_e·L_e); t_e = t for full penetration",
            "σ_c = √(σ_Ed² + 3·τ_Ed²) ≤ f_w/γ_Mw",
            "N_Rd = t_e·L_e·f_w/γ_Mw, V_Rd = N_Rd/√3",
            "U = σ_c·γ_Mw/f_w",
        ),
        assumptions=("Even stress along the weld. Weld reinforcement does not count.",),
        limitations=(
            EN_NOTE,
            "Also check the soft zone beside the weld (A-6407); it is often weaker than the weld.",
            "With two different alloys use the lower weld metal strength.",
            "Fatigue is not covered.",
        ),
        sources=(en1999("8.6.3.2", "Butt welds, formulas (8.29) to (8.31), and the effective length."),),
        related=("mechanical/A-6407", "mechanical/A-6406", "mechanical/A-6401"),
        formula=_formula,
    )
)
