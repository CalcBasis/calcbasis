"""mechanical/U-2204 — catalyst charge for the end of its life."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CATALYSIS_CHAPTER, one_of, own, positive, scope_error

CALC_ID = "mechanical/U-2204"


def _formula(v, ctx):
    k, m = v["decay_constant"], v["activity_order"]
    fresh = v["fresh_mass"]
    if one_of(CALC_ID, v, ("run_time", "charge")) == "run_time":
        time = v["run_time"]
        if abs(m - 1.0) < 1e-9:
            log = -k * time
        else:
            base = 1.0 + (m - 1.0) * k * time
            if base <= 0.0:
                raise scope_error(CALC_ID, "the catalyst is dead before the end of the run.", "Give a shorter run.")
            log = -math.log(base) / (m - 1.0)
        if log < -100.0:
            raise scope_error(CALC_ID, "nothing of the activity is left at the end of the run.", "Give a shorter run.")
        activity = math.exp(log)
        charge = fresh / activity
    else:
        charge = v["charge"]
        activity = fresh / charge
        if activity >= 1.0:
            raise scope_error(
                CALC_ID, "the charge does not give the conversion even when fresh.", "Load more than fresh_mass."
            )
        time = -math.log(activity) / k if abs(m - 1.0) < 1e-9 else (activity ** (1.0 - m) - 1.0) / ((m - 1.0) * k)
    out = {
        "charge_result": charge,
        "time_result": time,
        "activity_end": activity,
        "yearly_use": charge * v["operating_hours"] / time,
        "decay_time": 1.0 / k,
    }
    if v["conversion"] is not None:
        out["conversion_start"] = -math.expm1(math.log1p(-v["conversion"]) / activity)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Catalyst charge for the end of its life and time between changes",
        version="1.0.0",
        summary=(
            "Catalyst to load so that the conversion is still reached at the end of the run, or the time until a "
            "charge no longer reaches it, with the conversion at the start and the catalyst used up per year."
        ),
        keywords=(
            "catalyst charge",
            "catalyst life",
            "end of run activity",
            "catalyst replacement interval",
            "excess catalyst",
            "催化剂装量",
            "催化剂寿命",
            "更换周期",
            "末期活性",
            "催化剂年耗量",
        ),
        inputs=(
            positive("fresh_mass", "Mass of fresh catalyst that just gives the conversion.", "kg", "W_f"),
            Param(
                "conversion",
                "Conversion needed, for the conversion at the start.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99999,
                required=False,
            ),
            positive("decay_constant", "Decay constant of the activity.", "1/h", "k_d"),
            Param(
                "activity_order",
                "Order of the decay in the activity.",
                unit="1",
                symbol="m_d",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            positive("run_time", "Time between two changes. Give this or the charge.", "h", "θ", required=False),
            positive("charge", "Mass of catalyst in the reactor.", "kg", "W_g", required=False),
            positive(
                "operating_hours",
                "Operating hours per year.",
                "h",
                "h_a",
                required=False,
                default=8000.0,
                default_reason="usual for continuous plants",
            ),
        ),
        outputs=(
            Output("charge_result", "Mass of catalyst to load.", "kg", "W"),
            Output("time_result", "Time until the conversion is no longer reached.", "h", "t_r"),
            Output("activity_end", "Activity then, over that of fresh catalyst.", "1", "a_e"),
            Output("conversion_start", "Conversion with the fresh charge, first order.", "1", "X_s"),
            Output("yearly_use", "Catalyst used up per year.", "kg", "W_a"),
            Output(
                "decay_time",
                "Time constant of the decay: the activity falls to about a third in it, for first order.",
                "h",
                "t_d",
            ),
        ),
        formulas=(
            "W·a_e = W_f",
            "a_e = exp(−k_d·t_r) (m_d = 1), [1 + (m_d − 1)·k_d·t_r]^(−1/(m_d − 1)) (other)",
            "X_s = 1 − (1 − X)^(1/a_e), W_a = W·h_a/t_r, t_d = 1/k_d",
        ),
        assumptions=(
            ("The rate per mass is proportional to the activity, and the activity is the same everywhere in the bed."),
            "Constant temperature. The whole charge is changed at once.",
        ),
        limitations=(
            "Pore diffusion hides part of the decay at first; the end then comes faster.",
            "Conversion at the start is for a first order reaction in plug flow.",
            "A higher conversion at the start means more heat and more side products.",
        ),
        sources=(
            CATALYSIS_CHAPTER,
            own("Charge for the end of the run", "Mass times activity at the end equals the mass of fresh catalyst."),
        ),
        related=(
            "mechanical/U-2202",
            "mechanical/U-2203",
            "mechanical/U-3206",
            "mechanical/U-9203",
        ),
        formula=_formula,
    )
)
