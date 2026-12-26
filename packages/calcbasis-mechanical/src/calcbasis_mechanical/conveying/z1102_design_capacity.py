"""mechanical/Z-1102 — design flow of a conveyor from the yearly tonnage."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DEMAND, one_of

CALC_ID = "mechanical/Z-1102"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("yearly_mass", "design_flow"))
    hours = v["days"] * v["hours"] * v["availability"]
    mean = v["yearly_mass"] / hours if given == "yearly_mass" else v["design_flow"] / v["unevenness"]
    return {
        "running_hours": hours,
        "mean_flow": mean,
        "needed_flow": mean * v["unevenness"],
        "mass_per_year": mean * hours,
        "utilisation": 1.0 / v["unevenness"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design flow of a conveyor from the yearly tonnage",
        version="1.0.0",
        summary="Mean and design flow of a conveyor from the tonnes per year, the running time and the unevenness of the feed, or the tonnes per year that a given flow allows.",
        keywords=(
            "conveyor design capacity",
            "annual tonnage",
            "peak factor of the feed",
            "availability",
            "hourly capacity from yearly production",
            "设计输送量",
            "年运量",
            "不均匀系数",
            "年工作时间",
            "小时输送量",
        ),
        inputs=(
            Param(
                "yearly_mass",
                "Mass per year. Give this or design_flow.",
                unit="t",
                symbol="M_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_flow",
                "Flow the conveyor is built for, to find the mass per year.",
                unit="t/h",
                symbol="Q_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "days", "Working days per year.", symbol="n_d", hard_min=0.0, hard_min_exclusive=True, hard_max=366.0
            ),
            Param(
                "hours",
                "Planned hours per working day.",
                unit="hour",
                symbol="h_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=24.0,
            ),
            Param(
                "availability",
                "Share of the planned hours that the line really runs, stops for faults and shifts taken off.",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "unevenness",
                "Highest flow over the mean flow while running, 1 for a perfectly even feed.",
                symbol="k",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("running_hours", "Hours of real running per year.", "hour", "t_a"),
            Output("mean_flow", "Mean flow while running.", "t/h", "Q_a"),
            Output("needed_flow", "Flow the conveyor must carry.", "t/h", "Q_d"),
            Output("mass_per_year", "Mass per year.", "t", "M_a"),
            Output("utilisation", "Mean over design flow.", "1", "u"),
        ),
        formulas=(
            "t_a = n_d·h_d·A_v",
            "Q_a = M_a/t_a, Q_d = k·Q_a",
            "u = 1/k",
        ),
        assumptions=("Every working day has the same planned hours.",),
        limitations=(
            "The unevenness must come from the feed, for example from the cycle of the loader or the size of the crusher; no value is suggested here.",
            "A buffer bin evens out the feed; use the unevenness behind it.",
        ),
        sources=(DEMAND,),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-2006",
            "mechanical/Z-2007",
        ),
        formula=_formula,
    )
)
