"""mechanical/A-7103 — number of load cycles without fatigue check (US 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, aa1967
from ._en1999 import EPS, choice, positive

CALC_ID = "mechanical/A-7103"


def _formula(v, ctx):
    limit = 20000.0 if v["welded"] == "yes" else 100000.0
    yearly = v["cycles_per_day"] * v["days_per_year"]
    total = yearly * v["service_life"]
    share = total / limit
    if share > 1.0 + EPS:
        ctx.warn(
            "fatigue_check",
            "The number of full loads is above the limit. The stresses need a fatigue check of their own.",
        )
    if v["stress_raisers"] == "yes":
        ctx.warn(
            "stress_raisers",
            "With sharp inner corners or other stress raisers the limit does not hold. Check fatigue in any case.",
        )
    return {
        "cycles": total,
        "cycle_limit": limit,
        "cycle_ratio": share,
        "years_to_limit": limit / yearly,
        "cycles_per_day_limit": limit / v["service_life"] / v["days_per_year"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="When aluminium structures need a fatigue check (US specification 1967)",
        version="1.0.0",
        summary=(
            "Number of full live loads in the life of an aluminium structure against the limits below which "
            "the US specification of 1967 asks for static stresses only."
        ),
        keywords=(
            "aluminium fatigue check needed number of cycles",
            "aluminum 100000 cycles 20000 welded limit",
            "Aluminum Association 1967 4.8 fatigue repetitions",
            "美标 1967 铝 疲劳 循环次数 界限",
            "铝结构 何时 需要 疲劳验算",
        ),
        inputs=(
            positive("cycles_per_day", "Full live loads per day.", "1", "n_d"),
            positive("service_life", "Life of the structure in years.", "1", "Y"),
            positive(
                "days_per_year",
                "Days of use per year.",
                "1",
                "D",
                hard_max=366.0,
                default=365.0,
                default_reason="Every day.",
            ),
            choice("welded", "yes if the member has welds.", "no", "yes"),
            choice(
                "stress_raisers",
                "yes with sharp inner corners or other places of high local stress.",
                "no",
                "yes",
                default="no",
                default_reason="Smooth shapes, as the rule assumes.",
            ),
        ),
        outputs=(
            Output("cycles", "Full live loads in the life.", "1", "N"),
            Output("cycle_limit", "Limit for static design.", "1", "N_lim"),
            Output("cycle_ratio", "Loads over limit; at most 1 without a fatigue check.", "1", "r_N"),
            Output("years_to_limit", "Years until the limit is reached.", "1", "Y_lim"),
            Output("cycles_per_day_limit", "Most full loads per day over the life.", "1", "n_max"),
        ),
        formulas=(
            "N = n_d·D·Y",
            "N_lim = 100 000 without welds, 20 000 with welds",
            "r_N = N/N_lim",
            "Y_lim = N_lim/(n_d·D), n_max = N_lim/(D·Y)",
        ),
        assumptions=("Each cycle brings the full design live load and takes it off again.",),
        limitations=(
            AA_NOTE,
            "Many smaller loads, wind or vibration can also cause fatigue and are not counted here.",
            (
                "Newer codes, such as mechanical/A-7007 to Eurocode 9, work with stress ranges instead of a "
                "fixed number."
            ),
        ),
        sources=(aa1967("4.8", "Number of repetitions without a fatigue analysis."),),
        related=(
            "mechanical/A-7007",
            "mechanical/A-7006",
        ),
        formula=_formula,
    )
)
