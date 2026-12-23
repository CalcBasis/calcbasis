"""mechanical/A-7006 — fatigue strength curves of aluminium (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._en1999_fatigue import (
    CATEGORY,
    CURVE_KIND,
    EN_FATIGUE_NOTE,
    GAMMA_LOAD,
    LOW_ALLOYS,
    SLOPE,
    Curve,
    choice,
    en1999_fatigue,
    positive,
)

CALC_ID = "mechanical/A-7006"


def _formula(v, ctx):
    if v["cycles"] is None and v["stress_range"] is None:
        raise CalcError("missing_input", "Nothing to find on the curve.", hint="Enter cycles, stress_range or both.")
    late = 1.0e7 if v["late_knee"] == "yes" else None
    curve = Curve(v["category"], v["slope"], v["curve_type"], knee=late)
    out = {"limit": curve.limit, "cut_off": curve.cut_off, "slope_2": curve.second, "knee_cycles": curve.knee}
    if v["cycles"] is not None:
        out["strength"] = curve.strength(v["cycles"])
        out["design_strength"] = out["strength"] / v["gamma_mf"]
        if v["cycles"] < 1.0e5:
            ctx.warn("few_cycles", "Below 100 000 cycles the curve is very cautious. See A-7011.")
    if v["stress_range"] is not None:
        life = curve.life(v["stress_range"] * v["gamma_ff"] * v["gamma_mf"])
        if life is None:
            ctx.warn("no_damage", "The stress range is below the cut-off limit and does no damage.")
        else:
            out["life"] = life
            if life < 1.0e5:
                ctx.warn("few_cycles", "Below 100 000 cycles the curve is very cautious. See A-7011.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue strength curve of aluminium (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength at a number of cycles, and cycles to failure at a stress range, on the curves of Eurocode "
            "9 part 1-3 with two slopes and a cut-off limit."
        ),
        keywords=(
            "aluminium S-N curve Eurocode 9",
            "aluminum fatigue life cycles to failure",
            "fatigue strength at 10 million cycles aluminium",
            "铝合金 S-N 曲线 疲劳寿命",
            "EN 1999-1-3 双斜率 截止限",
        ),
        inputs=(
            CATEGORY,
            SLOPE,
            CURVE_KIND,
            positive("cycles", "Number of cycles, for the strength.", "1", "N", required=False),
            positive(
                "stress_range", "Stress range from the characteristic loads, for the life.", "MPa", "Δσ", required=False
            ),
            positive("gamma_mf", "Partial factor for the fatigue strength (A-7007 gives values).", "1", "γ_Mf"),
            GAMMA_LOAD,
            choice(
                "late_knee",
                "yes in severe marine air and sea water: the knee moves to 10 million cycles.",
                "no",
                "yes",
                default="no",
                default_reason="Mild surroundings.",
            ),
        ),
        outputs=(
            Output("life", "Cycles to failure at the stress range.", "1", "N_i"),
            Output("strength", "Fatigue strength at the number of cycles.", "MPa", "Δσ_R"),
            Output("design_strength", "Fatigue strength over its partial factor.", "MPa", "Δσ_Rd"),
            Output("limit", "Constant amplitude fatigue limit.", "MPa", "Δσ_D"),
            Output("cut_off", "Cut-off limit at 100 million cycles.", "MPa", "Δσ_L"),
            Output("slope_2", "Slope beyond the knee.", "1", "m_2", intermediate=True),
            Output("knee_cycles", "Cycles at the knee.", "1", "N_D", intermediate=True),
        ),
        formulas=(
            "m_2 = m_1 + 2 for welded details, m_2 = m_1 for plain and bolted ones",
            "Δσ_D = Δσ_C·(2·10⁶/N_D)^(1/m_1), Δσ_L = Δσ_D·(N_D/10⁸)^(1/m_2)",
            "Δσ_R = Δσ_C·(2·10⁶/N)^(1/m_1) up to N_D, then Δσ_D·(N_D/N)^(1/m_2), from 10⁸ on Δσ_L",
            "Δσ_d = γ_Ff·γ_Mf·Δσ, Δσ_Rd = Δσ_R/γ_Mf",
            "N_i = 2·10⁶·(Δσ_C/Δσ_d)^m_1 for Δσ_d ≥ Δσ_D, else N_D·(Δσ_D/Δσ_d)^m_2",
        ),
        assumptions=(
            "The curve is the mean of the tests less two standard deviations.",
            "Beyond the knee it is meant for loads of changing size. If every cycle is below the constant amplitude "
            "limit, there is no damage at all.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Below 100 000 cycles also check that the peak stress stays below the static strength.",
        ),
        sources=(
            en1999_fatigue("6.2.1, equations (6.1) and (6.2), figure 6.1; tables J.2 to J.16", "Strength curves."),
        ),
        related=("mechanical/A-7001", "mechanical/A-7007", "mechanical/A-7011"),
        formula=_formula,
    )
)
