"""mechanical/A-7011 — aluminium fatigue below 100 000 cycles (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en1999_fatigue import (
    CATEGORY,
    EN_FATIGUE_NOTE,
    EPS,
    GAMMA_LOAD,
    LOW_ALLOYS,
    SLOPE,
    choice,
    en1999_fatigue,
    outside,
    positive,
)

CALC_ID = "mechanical/A-7011"
# Table F.1: slope for R = -1
STEEP = {
    "1.1_machined_7020": 5.0,
    "1.2_machined_6xxx": 4.0,
    "1.3_plain_7020": 4.0,
    "1.4_plain_6xxx": 4.0,
    "7.6_or_9.1_to_9.4_welded": 3.0,
    "15.1_or_15.2_bolted_7020": 3.3,
}


def _formula(v, ctx):
    reversed_slope, usual, ratio = STEEP[v["detail"]], v["slope"], v["stress_ratio"]
    if reversed_slope > usual * (1.0 + EPS):
        raise CalcError(
            "invalid_value", "The slope does not belong to this detail.", hint="Take category and slope from one table."
        )
    share = min(1.0, -min(ratio, 0.0))
    slope = 1.0 / (share / reversed_slope + (1.0 - share) / usual)
    start = v["category"] * 20.0 ** (1.0 / usual)
    out = {"slope_0": slope, "strength_start": start}
    if v["cycles"] is None and v["stress_range"] is None:
        raise CalcError("missing_input", "Nothing to find on the curve.", hint="Enter cycles, stress_range or both.")
    if v["cycles"] is not None:
        out["design_strength"] = start * (1.0e5 / v["cycles"]) ** (1.0 / slope) / v["gamma_mf"]
    if v["stress_range"] is not None:
        life = 1.0e5 * (start / (v["stress_range"] * v["gamma_ff"] * v["gamma_mf"])) ** slope
        if life > 1.0e5 * (1.0 + EPS):
            raise outside(CALC_ID, "The life is above 100 000 cycles.", "Use the normal curve, A-7006.")
        if life < 1.0e3 * (1.0 - EPS):
            raise outside(CALC_ID, "The life is below 1000 cycles.", "The code gives no curve there.")
        out["life"] = life
    ctx.warn("static_strength", "Check as well that the peak stress stays below the static strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium fatigue with few cycles (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue life and strength of aluminium details between 1000 and 100 000 cycles, with the steeper curve of "
            "Eurocode 9 part 1-3, annex F."
        ),
        keywords=(
            "aluminium low cycle fatigue",
            "aluminum fatigue below 100000 cycles",
            "low cycle range slope m0 Eurocode 9",
            "铝合金 低周疲劳",
            "EN 1999-1-3 附录 F 低循环疲劳",
        ),
        inputs=(
            choice("detail", "Detail of table F.1, with the numbers of A-7001, A-7003 and A-7005.", *STEEP),
            CATEGORY,
            SLOPE,
            Param(
                "stress_ratio",
                "Lowest over highest applied stress. −1 is full reversal, 0 pulsating tension.",
                unit="1",
                symbol="R",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            positive("stress_range", "Stress range, for the life.", "MPa", "Δσ", required=False),
            positive(
                "cycles",
                "Number of cycles, for the strength.",
                "1",
                "N",
                required=False,
                hard_min=1.0e3,
                hard_min_exclusive=False,
                hard_max=1.0e5,
            ),
            positive("gamma_mf", "Partial factor for the fatigue strength (A-7007 gives values).", "1", "γ_Mf"),
            GAMMA_LOAD,
        ),
        outputs=(
            Output("life", "Cycles to failure.", "1", "N_i"),
            Output("design_strength", "Design fatigue strength at the number of cycles.", "MPa", "Δσ_Rd"),
            Output("slope_0", "Slope below 100 000 cycles.", "1", "m_0"),
            Output("strength_start", "Fatigue strength at 100 000 cycles.", "MPa", "Δσ_5", intermediate=True),
        ),
        formulas=(
            "m_0 = m_1 for R ≥ 0; m_r = 5, 4, 4, 4, 3 or 3.3 at R = −1 for the details in the order above",
            "1/m_0 = −R/m_r + (1 + R)/m_1 between",
            "Δσ_5 = Δσ_C·20^(1/m_1)",
            "N_i = 10⁵·(Δσ_5/(γ_Ff·γ_Mf·Δσ))^m_0",
            "Δσ_Rd = Δσ_5·(10⁵/N)^(1/m_0)/γ_Mf",
        ),
        assumptions=("The stress ratio comes from the applied stresses alone, without residual stress.",),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Bolted joints: the table gives values for alloy 7020 only.",
        ),
        sources=(en1999_fatigue("Annex F, equation (F.1) and table F.1", "Low cycle range."),),
        related=("mechanical/A-7001", "mechanical/A-7003", "mechanical/A-7006"),
        formula=_formula,
    )
)
