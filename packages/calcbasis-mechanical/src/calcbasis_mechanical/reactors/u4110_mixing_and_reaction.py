"""mechanical/U-4110 — mixing time against reaction time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive
from ._kinetics import CONCENTRATION, RATE_CONSTANTS, RateLaw

CALC_ID = "mechanical/U-4110"


def _formula(v, ctx):
    law = RateLaw(CALC_ID, v)
    speed, time = law.speed / 60.0, v["mixing_time"]
    x = law.conversion(speed * time)
    out = {
        "reacted_share": x,
        "reaction_time": 1.0 / speed,
        "time_ratio": speed * time,
        "longest_mixing": law.integral(v["tolerated_share"]) / speed,
    }
    if v["space_time"] is not None:
        out["turnover_share"] = time / (60.0 * v["space_time"])
        if out["turnover_share"] > 0.1:
            ctx.warn("slow_mixing", "The mixing takes more than a tenth of the residence or dosing time.")
    if x > v["tolerated_share"]:
        ctx.warn("mixing_matters", "More than the tolerated share reacts before the tank is mixed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mixing time compared with reaction time",
        version="1.0.0",
        summary=(
            "Tells how much of a reactant would react before a tank is mixed, from the mixing time and the rate, "
            "and which mixing time or rate would keep that share small."
        ),
        keywords=(
            "mixing time reaction time",
            "mixing sensitive reaction",
            "Damkohler number mixing",
            "fast reaction in stirred tank",
            "混合时间与反应时间",
            "混合影响判断",
            "快反应混合",
            "达姆科勒数",
            "混合敏感",
        ),
        inputs=(
            positive("mixing_time", "Time to mix the tank (see S-5005).", "s", "θ_m"),
            Param(
                "order",
                "Order of the reaction.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            *RATE_CONSTANTS,
            CONCENTRATION,
            Param(
                "tolerated_share",
                "Share that may react before the tank is mixed.",
                unit="1",
                symbol="X_a",
                hard_min=0.001,
                hard_max=0.9,
                required=False,
                default=0.05,
                default_reason="choice of this calculation",
            ),
            positive(
                "space_time", "Residence time of a continuous tank, or time of the dosing.", "min", "τ", required=False
            ),
        ),
        outputs=(
            Output(
                "reacted_share",
                "Share that reacts within the mixing time in a portion with the concentration given.",
                "1",
                "X_m",
            ),
            Output("reaction_time", "Reaction time: inverse of the rate over the concentration.", "s", "θ_r"),
            Output("time_ratio", "Mixing time over reaction time.", "1", "f_t"),
            Output("longest_mixing", "Longest mixing time that keeps to the tolerated share.", "s", "θ_a"),
            Output("turnover_share", "Mixing time over residence or dosing time.", "1", "f_s"),
        ),
        formulas=(
            "θ_r = 1/s, s = k·C_A0^(n−1) = r_0/C_A0, f_t = θ_m/θ_r",
            "∫ dX/(1 − X)^n = s·θ from 0 to X_m at θ = θ_m, and to X_a at θ = θ_a",
            "f_s = θ_m/(60·τ)",
        ),
        assumptions=(
            (
                "The rate is that of the mixed reactants at the concentration given: close to the feed point it can "
                "be far higher."
            ),
        ),
        limitations=(
            (
                "Only mixing of the whole tank is covered. Fast reactions beside slower ones also depend on the "
                "mixing in the smallest eddies near the feed: test at two speeds and two feed points."
            ),
            "The limit of the tolerated share is a choice, not a rule.",
        ),
        sources=(
            own(
                "Reaction during the mixing time",
                "The batch equation solved for the mixing time; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/S-5005",
            "mechanical/U-3101",
            "mechanical/U-4106",
            "mechanical/U-3304",
        ),
        formula=_formula,
    )
)
