"""mechanical/A-7013 — fatigue of bonded aluminium lap joints (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fatigue import (
    EN_FATIGUE_NOTE,
    EPS,
    GAMMA_LOAD,
    Curve,
    choice,
    en1999_fatigue,
    load,
    outside,
    passes,
    positive,
)

CALC_ID = "mechanical/A-7013"
STRENGTH = {"epoxy_one_part_hot": 35.0, "epoxy_two_part_cold": 25.0, "acrylic_two_part_cold": 20.0}


def _formula(v, ctx):
    if v["thinner_part"] > 8.0 * (1.0 + EPS):
        raise outside(CALC_ID, "The thinner part is above 8 mm.", "Fatigue tests are needed for thicker parts.")
    shear = v["shear_strength"] or STRENGTH[v["adhesive"]]
    if v["shear_strength"] is None:
        ctx.warn("typical_strength", f"A typical strength of {shear:g} MPa is used. Take the value of your adhesive.")
    length = min(v["lap_length"], 15.0)
    curve = Curve(0.11 * shear, 6.0, "bolted")
    stress = v["force_range"] / length  # kN/m over mm is MPa
    strength = curve.strength(v["cycles"])
    use = stress * v["gamma_ff"] * v["gamma_mf"] / strength
    passes(ctx, use, "The bond")
    if v["cycles"] < 1.0e5:
        ctx.warn("few_cycles", "Below 100 000 cycles also check the static strength of the bond.")
    return {
        "utilization": use,
        "stress_range": stress,
        "design_strength": strength / v["gamma_mf"],
        "reference_strength": curve.category,
        "effective_length": length,
        "limit": curve.limit,
        "cut_off": curve.cut_off,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of bonded aluminium lap joints (EN 1999-1-3)",
        version="1.0.0",
        summary="Fatigue check of the bond line of a glued aluminium lap joint by Eurocode 9 part 1-3, annex E.",
        keywords=(
            "bonded aluminium joint fatigue",
            "aluminum adhesive lap joint fatigue strength",
            "glued aluminium fatigue epoxy",
            "铝合金 胶接接头 疲劳",
            "EN 1999-1-3 附录 E 粘接 疲劳",
        ),
        inputs=(
            load("force_range", "Range of the force per width of the joint, for one bond line.", "kN/m", "Δq"),
            positive("lap_length", "Length of the lap along the force.", "mm", "L"),
            positive("thinner_part", "Thickness of the thinner part.", "mm", "t"),
            positive("cycles", "Number of cycles in the design life.", "1", "n"),
            choice(
                "adhesive",
                "Modified epoxy of one part, cured hot, or of two parts, cured cold, or a modified two-part acrylic.",
                *STRENGTH,
            ),
            positive(
                "shear_strength",
                "Characteristic shear strength of the adhesive from lap shear tests.",
                "MPa",
                "f_v",
                required=False,
            ),
            positive(
                "gamma_mf",
                "Partial factor for the fatigue strength.",
                "1",
                "γ_Mf",
                default=3.0,
                default_reason="Recommended value of annex E(5).",
            ),
            GAMMA_LOAD,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("stress_range", "Effective shear stress range.", "MPa", "Δτ"),
            Output("design_strength", "Design fatigue strength.", "MPa", "Δτ_Rd"),
            Output("reference_strength", "Fatigue strength at 2 million cycles.", "MPa", "Δτ_C"),
            Output("effective_length", "Lap length that counts.", "mm", "L_a", intermediate=True),
            Output("limit", "Fatigue strength at 5 million cycles.", "MPa", "Δτ_D", intermediate=True),
            Output("cut_off", "Fatigue strength at 100 million cycles.", "MPa", "Δτ_L", intermediate=True),
        ),
        formulas=(
            "L_a = L ≤ 15 mm, Δτ = Δq/L_a",
            "Δτ_C = 0.11·f_v, f_v = 35, 25 or 20 MPa for the three adhesives if not given",
            "Δτ_Rd = Δτ_C·(2·10⁶/n)^(1/6)/γ_Mf, n ≤ 10⁸",
            "U = γ_Ff·Δτ/Δτ_Rd",
        ),
        assumptions=(
            "One slope of 6 up to 100 million cycles, constant beyond, as in table E.1 and figure E.1. Table E.2 lists "
            "0.065·f_v at 100 million cycles, which does not fit that slope. The lower value of the curve, 0.057·f_v, is "
            "used.",
            "The bond cracks along the glue line, from the leading edge.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            "Rolled, extruded and forged parts, degreased or with a chromate layer, between −20 °C and +60 °C.",
            "Only for symmetrical double lap joints. Avoid peeling and keep the metal below its yield strength.",
            "Test critical joints under the real conditions. Wet surroundings shorten the life.",
        ),
        sources=(en1999_fatigue("Annex E, equation (E.1), tables E.1 and E.2, figure E.1", "Bonded joints."),),
        related=("mechanical/A-7006", "mechanical/M-8301"),
        formula=_formula,
    )
)
