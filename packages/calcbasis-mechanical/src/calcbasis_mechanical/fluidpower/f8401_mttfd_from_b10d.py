"""mechanical/F-8401 — MTTFd of a wearing component from B10d."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8401"

OMRON_B10D = Source(
    title="Calculating the PFHD value (probability of dangerous failure per hour)",
    publisher="Omron",
    license_status="method_cited",
    url="https://automation-knowledge-base.omron.eu/support/solutions/articles/"
    "103000339651-calculating-the-pfhd-value-probability-of-dangerous-failure-per-hour-",
    note="Read for MTTFd = B10d/(0.1·n_op), PFHD = 1/(MTTFd·8760 h) and the worked example of 1,000,000 operations.",
)
FESTO_SAFETY = Source(
    title="Safety engineering guidelines: pneumatic and electric solutions, page 19",
    publisher="Festo",
    license_status="method_cited",
    url="https://www.festo.com/PDF_Flip/safety/en/files/assets/basic-html/page19.html",
    note="Read for n_op = d_op·h_op·3600/t_cycle, B10d = 2·B10 and the cap of 100 years for a channel. The standard ISO "
    "13849-1 behind it was not read.",
)

HOURS = 8760.0
CAP = 100.0


def _formula(v, ctx):
    if (v["b10d"] is None) == (v["b10"] is None):
        raise CalcError(
            "missing_input" if v["b10d"] is None else "invalid_value",
            f"{CALC_ID}: give either b10d or b10.",
            hint="b10d counts dangerous failures only; from b10 it follows with the share of dangerous failures.",
        )
    timing = [v[n] for n in ("days_per_year", "hours_per_day", "cycle_time")]
    if v["operations_per_year"] is not None:
        if any(x is not None for x in timing):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give operations_per_year or the working time with cycle_time, not both.",
                hint="The number of operations follows from days, hours and cycle time.",
            )
        operations = v["operations_per_year"]
    else:
        if any(x is None for x in timing):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give operations_per_year, or days_per_year, hours_per_day and cycle_time.",
                hint="One operation is one full switching cycle of the component.",
            )
        operations = timing[0] * timing[1] * 3600.0 / timing[2]
    life = v["b10d"] if v["b10d"] is not None else v["b10"] / v["dangerous_share"]
    years = life / (0.1 * operations)
    out = {
        "operations_used": operations,
        "b10d_used": life,
        "mttfd": years,
        "mttfd_capped": min(years, CAP),
        "replacement_time": life / operations,
        "failure_rate": 1.0 / (years * HOURS),
    }
    if years < 3.0:
        ctx.warn("very_short_life", "Below 3 years the component is not good enough for a safety function.")
    if v["planned_use"] is not None:
        ratio = v["planned_use"] / out["replacement_time"]
        out["replacements"] = max(0, math.ceil(ratio * (1.0 - 1e-12)) - 1)
        if out["replacements"] > 0:
            ctx.warn("replace_in_time", "The component must be replaced before the end of the planned use.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="MTTFd from B10d for valves and other wearing parts",
        version="1.0.0",
        summary=(
            "Mean time to dangerous failure MTTFd of a valve, cylinder or contactor in a safety function from its "
            "B10d or B10 value and the number of operations per year, with the time after which it must be "
            "replaced."
        ),
        keywords=(
            "MTTFd",
            "B10d",
            "mean time to dangerous failure",
            "valve safety function reliability",
            "T10d replacement time",
            "MTTFd 计算",
            "B10d 换成 MTTFd",
            "平均危险失效时间",
            "安全功能 阀 寿命",
            "气动阀 安全回路 可靠性",
        ),
        inputs=(
            positive(
                "b10d",
                "Operations after which 10 % of the components have failed dangerously.",
                "1",
                "B_10d",
                required=False,
            ),
            positive(
                "b10",
                "Operations after which 10 % of the components have failed in any way.",
                "1",
                "B_10",
                required=False,
            ),
            Param(
                "dangerous_share",
                "Share of dangerous failures, used with b10.",
                symbol="x_d",
                required=False,
                default=0.5,
                default_reason="B10d = 2·B10, Festo",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("operations_per_year", "Operations per year.", "1/year", "n_a", required=False),
            positive("days_per_year", "Working days per year.", "1", "d_a", required=False, hard_max=366.0),
            positive("hours_per_day", "Working hours per day.", "1", "h_d", required=False, hard_max=24.0),
            positive("cycle_time", "Time from one operation to the next.", "s", "t_z", required=False),
            positive(
                "planned_use",
                "Planned time of use, to see how often the part must be replaced.",
                "year",
                "T_M",
                required=False,
            ),
        ),
        outputs=(
            Output("operations_used", "Operations per year.", "1/year", "n_op"),
            Output("b10d_used", "B10d value used.", "1", "B_d"),
            Output("mttfd", "Mean time to dangerous failure of the component.", "year", "MTTF_d"),
            Output("mttfd_capped", "The same, but not more than 100 years.", "year", "MTTF_c"),
            Output(
                "replacement_time",
                "Time until 10 % have failed dangerously: replace the component by then.",
                "year",
                "T_10d",
            ),
            Output("failure_rate", "Mean rate of dangerous failures of the component alone.", "1/h", "λ_d"),
            Output("replacements", "Replacements within the planned time of use.", "1", "n_E"),
        ),
        formulas=(
            "n_op = d_a·h_d·3600/t_z",
            "B_d = B_10d or B_10/x_d",
            "MTTF_d = B_d/(0.1·n_op)",
            "MTTF_c = min(MTTF_d, 100 a)",
            "T_10d = B_d/n_op",
            "λ_d = 1/(MTTF_d·8760 h)",
        ),
        assumptions=(
            ("The failure rate is taken as constant up to the replacement time."),
            ("The component is used within the limits of its data sheet, with filtered air or clean oil."),
        ),
        limitations=(
            (
                "This is the value of one component. The performance level of a safety function also needs the "
                "category, the diagnostic coverage and the common cause failures."
            ),
            ("For a channel with several components the reciprocals of their values add up."),
        ),
        sources=(
            OMRON_B10D,
            FESTO_SAFETY,
        ),
        related=(
            "mechanical/F-9103",
            "mechanical/F-9205",
        ),
        formula=_formula,
    )
)
