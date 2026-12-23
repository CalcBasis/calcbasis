"""mechanical/A-7007 — fatigue check of aluminium details (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fatigue import (
    CATEGORY,
    CURVE_KIND,
    EN_FATIGUE_NOTE,
    EPS,
    GAMMA_LOAD,
    LOW_ALLOYS,
    SLOPE,
    Curve,
    choice,
    en1999_fatigue,
    need,
    passes,
    positive,
)

CALC_ID = "mechanical/A-7007"
# Table L.2, consequence classes 1 to 3
FACTORS = {"safe_life_1": (1.1, 1.2, 1.3), "safe_life_2": (1.0, 1.1, 1.2), "damage_tolerant": (1.0, 1.0, 1.1)}
CUTS = {"none": 0.0, "0.1": 0.1, "0.2": 0.2, "0.3": 0.3}


def _formula(v, ctx):
    table = max(1.0, FACTORS[v["approach"]][int(v["consequence_class"][2]) - 1] - CUTS[v["reduction"]])
    factor = v["national_factor"] or table
    if factor < table * (1.0 - EPS):
        ctx.warn("below_recommended", f"Your partial factor is below the recommended {table:g}.")
    curve = Curve(v["category"], v["slope"], v["curve_type"])
    stress = v["stress_range"] * v["concentration_factor"] * v["gamma_ff"]
    if v["check"] == "equivalent":
        strength = v["category"]
    elif v["check"] == "unlimited":
        strength = curve.limit
    else:
        cycles = need(v, "cycles", "A limited life")
        strength = curve.limit if cycles > curve.knee else curve.strength(cycles)
        if cycles < 1.0e5:
            ctx.warn("few_cycles", "Below 100 000 cycles also check the peak stress against the static strength.")
    use = stress * factor / strength
    passes(ctx, use, "The detail")
    return {
        "utilization": use,
        "design_strength": strength / factor,
        "design_stress": stress,
        "partial_factor": factor,
        "strength": strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue check of aluminium details (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue check of an aluminium detail with one stress range by Eurocode 9 part 1-3: for a number of cycles, "
            "for an unlimited life, or with the damage equivalent stress range."
        ),
        keywords=(
            "aluminium fatigue check Eurocode 9",
            "aluminum fatigue verification constant amplitude",
            "damage equivalent stress range aluminium",
            "铝合金 疲劳验算 欧标 等效应力幅",
            "EN 1999-1-3 常幅疲劳",
        ),
        inputs=(
            choice(
                "check",
                "cycles for a limited number of equal cycles, unlimited for any number, equivalent for the damage "
                "equivalent range at 2 million cycles.",
                "cycles",
                "unlimited",
                "equivalent",
            ),
            positive("stress_range", "Nominal stress range from the characteristic loads.", "MPa", "Δσ_E"),
            positive("cycles", "Number of cycles in the design life.", "1", "n", required=False),
            CATEGORY,
            SLOPE,
            CURVE_KIND,
            choice(
                "approach",
                "Design concept: safe life with no planned inspection for fatigue (1), safe life with a general "
                "inspection programme (2), or damage tolerant with regular inspection for cracks.",
                *FACTORS,
            ),
            choice("consequence_class", "Consequence class of EN 1990.", "CC1", "CC2", "CC3"),
            choice(
                "reduction",
                "Reduction of the partial factor by the notes b, c and d of table L.2, such as 0.1 for the areas of a "
                "welded part away from the welds.",
                *CUTS,
                default="none",
                default_reason="Full partial factor, the safe choice.",
            ),
            positive(
                "national_factor",
                "Partial factor of your national annex or, for bonded joints, 3.0.",
                "1",
                "γ_NA",
                required=False,
            ),
            GAMMA_LOAD,
            positive(
                "concentration_factor",
                "Stress concentration by the shape of the part that the detail category does not contain.",
                "1",
                "K_gt",
                default=1.0,
                default_reason="No holes, corners or offsets near the detail.",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("design_strength", "Design fatigue strength.", "MPa", "Δσ_Rd"),
            Output("design_stress", "Design stress range.", "MPa", "Δσ_Ed"),
            Output("partial_factor", "Partial factor for the strength.", "1", "γ_Mf"),
            Output("strength", "Fatigue strength on the curve.", "MPa", "Δσ_R", intermediate=True),
        ),
        formulas=(
            "Δσ_Ed = γ_Ff·K_gt·Δσ_E",
            "Δσ_R = Δσ_C (equivalent), Δσ_D (unlimited), Δσ_C·(2·10⁶/n)^(1/m_1) ≥ Δσ_D (cycles)",
            "Δσ_D = Δσ_C·(2·10⁶/N_D)^(1/m_1)",
            "γ_Mf = 1.1, 1.2, 1.3 (safe life 1), 1.0, 1.1, 1.2 (safe life 2), 1.0, 1.0, 1.1 (tolerant)",
            "Δσ_Rd = Δσ_R/γ_Mf, U = Δσ_Ed/Δσ_Rd",
        ),
        assumptions=(
            "Partial factors stand for consequence classes CC1, CC2 and CC3. After a reduction they stay at 1.0 or more.",
            "All cycles have the same range. Beyond the knee of the curve the constant amplitude limit then counts.",
            "The concentration factor is applied to all three checks.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Loads of changing size need a damage sum or a damage equivalent range.",
            "Damage equivalent factors for steel structures may not fit aluminium, which has other slopes.",
            "In severe marine air and sea water use the limit from A-7001 to A-7005.",
        ),
        sources=(
            en1999_fatigue(
                "2.2.1, 2.4, 5.8.2, 6.2.1; annex L, table L.2 and equations (L.8) to (L.10)", "Fatigue verification."
            ),
        ),
        related=("mechanical/A-7001", "mechanical/A-7002", "mechanical/A-7003", "mechanical/A-7006"),
        formula=_formula,
    )
)
