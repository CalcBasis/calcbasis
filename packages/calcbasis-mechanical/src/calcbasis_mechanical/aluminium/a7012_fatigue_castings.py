"""mechanical/A-7012 — fatigue strength of aluminium castings (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fatigue import CATEGORY_OUT, EN_FATIGUE_NOTE, EPS, Curve, choice, en1999_fatigue, outside, positive

CALC_ID = "mechanical/A-7012"
# Tables I.1 to I.3: largest pore in mm, category of the plain casting, category at bolts
GRADES = ((0.2, 71.0, 45.0), (0.5, 50.0, 40.0), (0.9, 40.0, 25.0), (1.5, 32.0, 20.0), (2.0, 25.0, 16.0))


def _formula(v, ctx):
    pore = v["pore_diameter"]
    grade = next((g for g in GRADES if pore <= g[0] * (1.0 + EPS)), None)
    if grade is None:
        raise outside(CALC_ID, "Pores above 2 mm are not covered.", "Ask the foundry for a better quality level.")
    if pore < 0.6:
        ctx.warn("special_casting", "Pores below 0.6 mm need a skilled foundry and special test equipment.")
    bolted = v["place"] == "at_bolts"
    curve = Curve(grade[2 if bolted else 1], 4.0 if bolted else 7.0, "bolted" if bolted else "plain")
    return {
        "category": curve.category,
        "slope_1": curve.slope,
        "limit": curve.limit,
        "cut_off": curve.cut_off,
        "strength_start": curve.strength(1.0e5),
        "allowed_pore": grade[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue strength of aluminium castings (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of aluminium castings, plain or at bolts, from the largest pore that the foundry allows, "
            "by Eurocode 9 part 1-3."
        ),
        keywords=(
            "aluminium casting fatigue strength",
            "aluminum cast pore diameter fatigue category",
            "cast node fatigue Eurocode 9",
            "铝合金铸件 疲劳强度",
            "EN 1999-1-3 铸铝 气孔 疲劳",
        ),
        inputs=(
            positive("pore_diameter", "Largest pore diameter that is allowed and tested for.", "mm", "d_pore"),
            choice(
                "place", "plain for the casting itself, at_bolts for a bolted joint in bearing.", "plain", "at_bolts"
            ),
        ),
        outputs=(
            CATEGORY_OUT[0],
            Output("slope_1", "Slope of the whole curve.", "1", "m_1"),
            *CATEGORY_OUT[3:5],
            Output("strength_start", "Fatigue strength at 100 000 cycles.", "MPa", "Δσ_5"),
            Output("allowed_pore", "Largest pore of this quality level.", "mm", "d_max", intermediate=True),
        ),
        formulas=(
            "d_max = 0.2, 0.5, 0.9, 1.5, 2.0 mm: Δσ_C = 71, 50, 40, 32, 25 in the plain casting, m_1 = 7",
            "Δσ_C = 45, 40, 25, 20, 16 at bolts for the same pores, m_1 = 4",
            "Δσ_D = Δσ_C (plain), Δσ_C·(2/5)^(1/4) (at bolts)",
            "Δσ_L = Δσ_C·(1/50)^(1/m_1), Δσ_5 = Δσ_C·20^(1/m_1)",
        ),
        assumptions=("The curve has one slope up to 100 million cycles.",),
        limitations=(
            EN_FATIGUE_NOTE,
            "For the casting alloys of table 3.3 of EN 1999-1-1, with stresses from an elastic analysis.",
            "Welded, pinned and bonded castings are not covered.",
            "Have the foundry confirm the values used in the design.",
        ),
        sources=(en1999_fatigue("Annex I, tables I.1 to I.3", "Castings."),),
        related=("mechanical/A-7005", "mechanical/A-7006", "mechanical/A-7007"),
        formula=_formula,
    )
)
