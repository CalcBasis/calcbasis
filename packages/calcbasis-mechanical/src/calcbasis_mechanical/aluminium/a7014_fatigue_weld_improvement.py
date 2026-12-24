"""mechanical/A-7014 — fatigue strength of aluminium welds after treatment of the weld toe (EN 1999-1-3 annex H)."""

from __future__ import annotations

from math import log

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en1999_fatigue import (
    CATEGORY,
    EN_FATIGUE_NOTE,
    EPS,
    GAMMA_LOAD,
    LOW_ALLOYS,
    SLOPE,
    Curve,
    choice,
    en1999_fatigue,
    positive,
)

CALC_ID = "mechanical/A-7014"
PIVOT, REFERENCE = 1.0e5, 2.0e6  # cycles: no gain, full gain
SINGLE = 1.3  # H.1(3): up to 30 % of the stress range for one method
CUT_BELOW, CUT_LIMIT, CUT_SHARE = 0.5, 2.0, 0.05  # H.2(2): mm, mm, share of the thickness


def _formula(v, ctx):
    gain = v["improvement_factor"]
    combined = v["treatment"] == "grinding_and_hammer_peening"
    largest = 1.0 + 2.0 * (SINGLE - 1.0) if combined else SINGLE
    if gain > largest * (1.0 + EPS):
        raise CalcError(
            "invalid_value",
            f"The code names a gain of up to {100.0 * (largest - 1.0):.0f} % for this treatment.",
            hint=f"Enter an improvement_factor of at most {largest:.2f}.",
        )
    old = Curve(v["category"], v["slope"], "welded")
    start = old.strength(PIVOT)
    better = gain * v["category"]
    if better >= start * (1.0 - EPS):
        raise CalcError(
            "invalid_value",
            "The turned curve would be flat or rise.",
            hint="Check category, slope and improvement_factor.",
        )
    slope = log(REFERENCE / PIVOT) / log(start / better)
    out = {
        "improved_category": better,
        "improved_slope": slope,
        "improved_limit": gain * old.limit,
        "improved_cut_off": gain * old.cut_off,
        "strength_start": start,
    }
    cycles, stress, gamma = v["cycles"], v["stress_range"], v["gamma_mf"]
    if cycles is not None:
        if cycles <= PIVOT:
            strength = old.strength(cycles)
        elif cycles < REFERENCE:
            strength = start * (PIVOT / cycles) ** (1.0 / slope)
        else:
            strength = gain * old.strength(cycles)
        out["design_strength"] = strength / gamma
        out["strength_gain"] = strength / old.strength(cycles)
    if stress is not None:
        design = stress * v["gamma_ff"] * gamma
        before = old.life(design)
        if design >= start:
            life = before
        elif design > better:
            life = PIVOT * (start / design) ** slope
        else:
            life = old.life(design / gain)
        if life is None:
            ctx.warn("no_damage", "After the treatment the stress range is below the cut-off limit and does no damage.")
        else:
            out["life"] = life
            if before is not None:
                out["life_gain"] = life / before
        if before is not None:
            out["life_before"] = before
        if design >= start * (1.0 - EPS):
            ctx.warn("no_gain", "At 100 000 cycles and fewer the code expects no gain from the treatment.")
    if v["treatment"].startswith("grinding") and v["thickness"] is not None:
        depth, allowed = v["undercut"] + CUT_BELOW, min(CUT_LIMIT, CUT_SHARE * v["thickness"])
        out |= {"grinding_depth": depth, "largest_depth": allowed}
        if depth > allowed * (1.0 + EPS):
            ctx.warn(
                "groove_too_deep",
                "The groove would be deeper than 2 mm or 5 % of the thickness. Repair the undercut by welding first.",
            )
        elif v["thickness"] < 10.0:
            ctx.warn("thin_plate", "Below 10 mm count the loss of thickness in the stress.")
    ctx.warn(
        "verify_by_tests",
        "The code wants the gain shown by tests. Check also places that the treatment does not reach, such as the weld root.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue strength of aluminium joints after toe grinding or peening (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue curve, strength and life of an aluminium weld whose toe is ground, remelted or peened, with the gain "
            "that Eurocode 9 part 1-3, annex H, allows, and the depth of the ground groove."
        ),
        keywords=(
            "aluminium weld toe grinding fatigue improvement",
            "hammer peening aluminum weld fatigue strength",
            "TIG dressing aluminium weld fatigue life",
            "EN 1999-1-3 annex H improvement of welds",
            "铝合金 焊趾 打磨 疲劳",
            "铝合金 焊缝 锤击 疲劳强度 提高",
            "铝合金 TIG 重熔 焊趾 疲劳寿命",
        ),
        inputs=(
            CATEGORY,
            SLOPE,
            choice(
                "treatment",
                "Treatment of the weld toe.",
                "grinding",
                "tig_or_plasma_dressing",
                "peening",
                "grinding_and_hammer_peening",
            ),
            Param(
                "improvement_factor",
                "Strength at 2 million cycles after the treatment over that before, from tests. At most 1.3 for one method "
                "and 1.6 for grinding with hammer peening.",
                unit="1",
                symbol="k_i",
                hard_min=1.0,
                hard_max=1.6,
            ),
            positive("cycles", "Number of cycles, for the strength.", "1", "N", required=False),
            positive(
                "stress_range", "Stress range from the characteristic loads, for the life.", "MPa", "Δσ", required=False
            ),
            positive("gamma_mf", "Partial factor for the fatigue strength (A-7007 gives values).", "1", "γ_Mf"),
            GAMMA_LOAD,
            positive("thickness", "Thickness of the plate, for the depth of grinding.", "mm", "t", required=False),
            Param(
                "undercut",
                "Depth of the deepest undercut at the toe.",
                unit="mm",
                symbol="d_u",
                hard_min=0.0,
                default=0.0,
                default_reason="No visible undercut.",
            ),
        ),
        outputs=(
            Output("improved_category", "Fatigue strength at 2 million cycles after the treatment.", "MPa", "Δσ_C,i"),
            Output("improved_slope", "Slope of the turned curve from 100 000 to 2 million cycles.", "1", "m_i"),
            Output(
                "design_strength", "Fatigue strength at the number of cycles over its partial factor.", "MPa", "Δσ_Rd"
            ),
            Output("strength_gain", "Strength after over strength before, at the number of cycles.", "1", "k_N"),
            Output("life", "Cycles to failure after the treatment.", "1", "N_i"),
            Output("life_before", "Cycles to failure without the treatment.", "1", "N_0"),
            Output("life_gain", "Life after over life before.", "1", "k_L"),
            Output("grinding_depth", "Least depth of the groove: 0.5 mm below the undercut.", "mm", "d_g"),
            Output("largest_depth", "Largest depth of the groove.", "mm", "d_max"),
            Output("improved_limit", "Constant amplitude fatigue limit after the treatment.", "MPa", "Δσ_D,i"),
            Output("improved_cut_off", "Cut-off limit after the treatment.", "MPa", "Δσ_L,i"),
            Output(
                "strength_start",
                "Strength at 100 000 cycles, the same before and after.",
                "MPa",
                "Δσ_5",
                intermediate=True,
            ),
        ),
        formulas=(
            "Δσ_C,i = k_i·Δσ_C",
            "Δσ_5 = Δσ_C·20^(1/m_1)",
            "m_i = ln(20)/ln(Δσ_5/Δσ_C,i)",
            "Δσ_R = Δσ_5·(10⁵/N)^(1/m_i) from 10⁵ to 2·10⁶ cycles, then k_i times the curve without treatment",
            "N_i = 10⁵·(Δσ_5/Δσ_d)^m_i for Δσ_C,i < Δσ_d < Δσ_5, Δσ_d = γ_Ff·γ_Mf·Δσ",
            "d_g = d_u + 0.5 mm ≤ d_max = min(2 mm, 0.05·t)",
        ),
        assumptions=(
            "The curve turns about its point at 100 000 cycles, as the code says. The full gain is reached at 2 million "
            "cycles and stays the same beyond. The code does not say where the full gain starts; this choice is ours.",
            "For grinding with hammer peening the double gain of the code is read as 2·30 % = 60 %.",
            "The crack starts at the weld toe, and the toe is treated over its whole length.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Annex H is informative. It gives upper bounds, not design values.",
            "Not for joints that corrode freely in water: the gain is then often lost.",
            "Peening: high compression in service can undo the gain.",
            "Before the treatment a test must show that there are no surface cracks.",
        ),
        sources=(en1999_fatigue("6.5 and annex H; 6.2.1, equations (6.1) and (6.2)", "Improvement of welds."),),
        related=("mechanical/A-7006", "mechanical/A-7003", "mechanical/A-7007", "mechanical/W-35"),
        formula=_formula,
    )
)
