"""mechanical/F-1308 — time until a filter element is full."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

PARKER_FILTRATION = Source(
    title="The handbook of hydraulic filtration (HTM-5)",
    publisher="Parker Hannifin",
    license_status="method_cited",
    section="Multipass test and element loading",
    url="https://parker.com/content/dam/Parker-com/Literature/EMHFF/Miscellaneous/HTM-5.pdf",
    note="Read for the dirt holding capacity as a result of the multipass test, its sample report (120.28 g injected, "
    "119.27 g held back) and the steep rise of the pressure drop near the end. The handbook gives no formula for the life.",
)
FILTER_BALANCE = Source(
    title="CalcBasis derivation: balance of the dirt that comes in and the dirt the element can hold",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)

CALC_ID = "mechanical/F-1308"


def _formula(v, ctx):
    flow, level = v["flow"], v["dirt_level"]
    if v["dirt_rate"] is not None:
        if flow is not None or level is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give either the dirt per hour or the flow with its dirt level, not both.",
                hint="dirt_rate is all that is needed when you know the dirt that comes in.",
            )
        rate = v["dirt_rate"]
    elif flow is None or level is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the dirt that reaches the element is not known.",
            hint="Give dirt_rate, or flow together with dirt_level (mg of dirt per litre in front of the filter).",
        )
    else:
        rate = 60.0 * flow * level / 1000.0
    held = v["held_share"] * rate
    usable = v["dirt_capacity"] * v["used_capacity_share"]
    life = usable / held
    out = {"element_life": life, "dirt_per_hour": held, "usable_capacity": usable}
    if v["hours_per_day"] is not None:
        out["life_in_days"] = life / v["hours_per_day"]
    wanted = v["wanted_life"]
    if wanted is not None:
        out["capacity_needed"] = wanted * held / v["used_capacity_share"]
        if wanted > life * (1.0 + 1e-9):
            ctx.warn(
                "element_too_small", "The element is full before the wanted time: take a longer one or two of them."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Filter element life from its dirt holding capacity",
        version="1.0.0",
        summary=(
            "Running hours until a hydraulic filter element has taken up the dirt it can hold, from the dirt that "
            "comes into the system per hour or from the flow and the dirt level in front of the filter, and the "
            "capacity needed for a wanted change interval."
        ),
        keywords=(
            "filter element life",
            "dirt holding capacity",
            "filter change interval",
            "hours until the filter element is full",
            "ingression rate filter",
            "纳垢容量",
            "滤芯寿命",
            "换芯周期",
            "滤芯多久换一次",
            "污染物侵入量 滤芯",
        ),
        inputs=(
            positive(
                "dirt_capacity",
                "Dirt the element holds up to its final pressure drop, from the data sheet.",
                "g",
                "m_c",
            ),
            positive("dirt_rate", "Dirt that reaches the element per hour.", "g/h", "m_d", required=False),
            positive("flow", "Flow through the filter.", "L/min", "Q", required=False),
            positive("dirt_level", "Dirt in the oil in front of the filter.", "mg/L", "c", required=False),
            Param(
                "held_share",
                "Share of this dirt the element holds back.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="a fine element holds nearly all of it by weight",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "used_capacity_share",
                "Share of the capacity you want to use before the change.",
                symbol="x",
                required=False,
                default=1.0,
                default_reason="element used up to its final pressure drop",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("hours_per_day", "Running hours per day.", "1", "h_d", required=False, hard_max=24.0),
            positive("wanted_life", "Wanted running time between two changes.", "h", "t_w", required=False),
        ),
        outputs=(
            Output("element_life", "Running time until the element is full.", "h", "t"),
            Output("life_in_days", "The same in days of the calendar.", "day", "t_d"),
            Output("dirt_per_hour", "Dirt the element takes up per hour.", "g/h", "m_h"),
            Output("usable_capacity", "Dirt the element takes up until the change.", "g", "m_u"),
            Output("capacity_needed", "Dirt holding capacity for the wanted time.", "g", "m_n"),
        ),
        formulas=(
            "m_d = c·Q",
            "m_h = η·m_d",
            "m_u = x·m_c",
            "t = m_u/m_h, t_d = t/h_d",
            "m_n = m_h·t_w/x",
        ),
        assumptions=(("The dirt comes in evenly and the element holds as much of it as of the test dust."),),
        limitations=(
            (
                "Elements hold more or less of real dirt than of test dust, and a cold start or a flow that "
                "pulses shortens the life. Change by the clogging indicator and use this only to plan."
            ),
            (
                "The dirt that comes in differs by orders of magnitude between machines: measure it, for example "
                "from the time an element lasted."
            ),
        ),
        sources=(
            FILTER_BALANCE,
            PARKER_FILTRATION,
        ),
        related=(
            "mechanical/F-1306",
            "mechanical/F-1305",
            "mechanical/F-1310",
            "mechanical/F-1301",
        ),
        formula=_formula,
    )
)
