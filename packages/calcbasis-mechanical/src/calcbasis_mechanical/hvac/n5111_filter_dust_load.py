"""mechanical/N-5111 — dust a filter has to hold and when to change it."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_440, missing, scope_error

CALC_ID = "mechanical/N-5111"


def _formula(v, ctx):
    rate = v["concentration"] * v["efficiency"] * v["flow"] / 1000.0
    if v["interval"] is None and v["capacity"] is None:
        raise missing(
            CALC_ID,
            "neither the time between changes nor the holding capacity is given.",
            "Give the interval to get the dust, or the capacity to get the life.",
        )
    out = {
        "rate": rate,
        "caught": rate * 1000.0,
        "passing": v["concentration"] * (1.0 - v["efficiency"]),
        "yearly_dust": rate * v["running_hours"],
    }
    if v["interval"] is not None:
        out["dust_load"] = rate * v["interval"]
    if v["capacity"] is not None:
        if rate <= 0.0:
            raise scope_error(
                CALC_ID,
                "the filter catches no dust, so its capacity never fills.",
                "Give a concentration and an efficiency above zero.",
            )
        life = v["capacity"] / rate
        out["life"] = life
        out["changes_per_year"] = v["running_hours"] / life
        if v["interval"] is not None and v["interval"] > life:
            ctx.warn("too_long", "The time between changes is longer than the holding capacity lasts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dust load of an air filter and the time between changes (JGJ/T 440)",
        version="1.0.0",
        summary=(
            "Dust that an air filter of a fresh air system has to hold after clause 4.6.2 of JGJ/T 440: from the "
            "outdoor concentration, the efficiency of the filter and the fresh air flow over the time between "
            "changes, or the time a given holding capacity lasts."
        ),
        keywords=(
            "filter dust holding capacity",
            "dust load of a filter",
            "filter replacement interval",
            "fresh air filter",
            "PM2.5 filter life",
            "TSP PM10 PM2.5 filter",
            "过滤器容尘量",
            "更换周期",
            "新风过滤器",
            "颗粒物浓度",
            "过滤效率",
        ),
        inputs=(
            Param(
                "concentration",
                "Yearly mean concentration of the particles outdoors: the total suspended particles for a coarse filter, PM10 for a medium one, PM2.5 for a fine one, as the mean of the last three years at the site.",
                unit="mg/m**3",
                symbol="C_x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "efficiency",
                "Efficiency of the filter for those particles. Between 0 and 1, or in percent with the unit %.",
                symbol="E_x",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flow",
                "Design fresh air flow of the system.",
                unit="m**3/h",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "interval",
                "Time between changes, to work out the dust the filter has to hold.",
                unit="h",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "capacity",
                "Dust the filter can hold, from the data of the maker, to work out how long it lasts.",
                unit="g",
                symbol="D_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "running_hours",
                "Hours the system runs in a year, for the changes a year.",
                unit="h",
                symbol="t_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
                default=8760.0,
                default_reason="the system runs the whole year",
            ),
        ),
        outputs=(
            Output("dust_load", "Dust the filter holds over the time between changes.", "g", "D"),
            Output("rate", "Dust the filter catches each hour.", "g/h", "D_h"),
            Output("life", "How long the holding capacity lasts.", "h", "t_c"),
            Output("changes_per_year", "Changes a year.", "1/a", "n_y"),
            Output("yearly_dust", "Dust the filter catches in a year of running.", "g", "D_y"),
            Output("passing", "Concentration of the particles that pass the filter.", "mg/m**3", "C_2"),
            Output("caught", "Particles the filter catches each hour.", "mg/h", "m_h"),
        ),
        formulas=(
            "D = C_x·E_x·Q_d·t/1000",
            "t_c = 1000·D_c/(C_x·E_x·Q_d)",
            "n_y = t_y/t_c",
            "C_2 = C_x·(1 − E_x)",
        ),
        assumptions=(
            ("The concentration outdoors and the flow of the system are constant over the whole time between changes."),
            "All of the particles the filter takes out stay in it.",
            "The filter is changed on time, before its resistance grows past what the fan can take.",
        ),
        limitations=(
            (
                "The standard prints the efficiency in percent while the formula divides by 1000 only. The efficiency "
                "has to go in as a fraction; taken as a percent number the dust comes out a hundred times too large."
            ),
            (
                "One class of filter is matched to one kind of particle: a coarse filter to the total suspended "
                "particles, a medium one to PM10, a fine one to PM2.5. Mixing the class and the concentration gives "
                "the wrong dust."
            ),
            (
                "Dust is not the only reason to change a filter. The resistance, the smell and damp also end its "
                "life, and a filter in a damp duct can grow mould long before it is full."
            ),
            (
                "For several filters in series, work each stage out with the concentration that reaches it; "
                "mechanical/N-5110 gives those concentrations."
            ),
        ),
        sources=(JGJ_440,),
        related=(
            "mechanical/N-5110",
            "mechanical/N-1205",
            "mechanical/N-3302",
            "mechanical/N-5001",
        ),
        formula=_formula,
    )
)
