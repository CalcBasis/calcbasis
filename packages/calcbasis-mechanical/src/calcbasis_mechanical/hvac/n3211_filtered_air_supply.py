"""mechanical/N-3211 — air a shelter takes in through its filters."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RFJ_013_FILTER

CALC_ID = "mechanical/N-3211"


def _formula(v, ctx):
    people = v["person_rate"] * v["occupants"]
    leakage = v["leakage_share"] * v["clean_volume"]
    lock = v["lock_changes"] * v["lock_volume"]
    pressure = leakage + lock + v["laboratory_exhaust"]
    supply = max(people, pressure)
    if people > pressure:
        ctx.warn(
            "people_govern",
            "The people need more air than the pressure and the gas lock do, so the work is sized on them.",
        )
    return {
        "air_supply": supply,
        "people_demand": people,
        "pressure_demand": pressure,
        "leakage": leakage,
        "lock_flow": lock,
        "fan_flow": v["fan_margin"] * supply,
        "governing": 1.0 if people >= pressure else 2.0,
        "filters": float(math.ceil(supply / 500.0)),
    }


register(
    Calculation(
        id=CALC_ID,
        name=("Air a civil air defence work takes in through its filters, and the fan that is chosen for it (RFJ 013)"),
        version="1.0.0",
        summary=(
            "Air a civil air defence work takes in while it runs on its filters, after clause 5.2.5 of RFJ 013: "
            "the larger of what the sheltered people need and what keeps the work above the pressure outside "
            "while the smallest gas lock gets its air changes, with the air a laboratory throws out added to the "
            "second, and the fan that clause 5.2.6 asks to be chosen 20 % above it."
        ),
        keywords=(
            "filtered air supply",
            "gas filtration ventilation",
            "gas lock air changes",
            "overpressure leakage of a shelter",
            "filter fan",
            "滤毒式进风量",
            "滤毒通风",
            "防毒通道换气次数",
            "超压漏风量",
            "滤毒风机",
        ),
        inputs=(
            Param(
                "occupants", "People sheltered in the work.", symbol="N", hard_min=1.0, hard_max=100000.0, whole=True
            ),
            Param(
                "person_rate",
                "Fresh air each person gets while the work runs on its filters.",
                unit="m**3/h",
                symbol="q_R",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                default=5.0,
                default_reason="a usual figure for a sheltered person",
            ),
            Param(
                "clean_volume",
                "Effective volume of the clean zone, for the air that leaks out while the work is held above the pressure outside. The clause takes 7 % of it an hour.",
                unit="m**3",
                symbol="V_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "leakage_share",
                "Share of the effective volume of the clean zone that leaks out in an hour. The clause sets 7 %.",
                unit="1/h",
                symbol="k_L",
                hard_min=0.0,
                hard_max=0.5,
                default=0.07,
                default_reason="the 7 % of the clause",
            ),
            Param(
                "lock_volume",
                "Volume of the smallest gas lock.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "lock_changes",
                "Air changes of the smallest gas lock.",
                unit="1/h",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=40.0,
                default_reason="a usual figure for a gas lock",
            ),
            Param(
                "laboratory_exhaust",
                "Air a chemical defence laboratory throws out of the work. The note of the clause adds it to the second figure. Leave it out where there is none.",
                unit="m**3/h",
                symbol="q_c",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no laboratory that throws air out",
            ),
            Param(
                "fan_margin",
                "How much larger the fan is chosen than the air the work takes in. Clause 5.2.6 asks for 1.2.",
                unit="1",
                symbol="k_f",
                hard_min=1.0,
                hard_max=2.0,
                default=1.2,
                default_reason="the 1.2 of clause 5.2.6",
            ),
        ),
        outputs=(
            Output("air_supply", "Air the work takes in through its filters.", "m**3/h", "Q"),
            Output("people_demand", "What the sheltered people need.", "m**3/h", "Q_1"),
            Output(
                "pressure_demand",
                "What keeps the work above the pressure outside and gives the gas lock its air changes.",
                "m**3/h",
                "Q_2",
            ),
            Output("leakage", "Air that leaks out while the work is held above the pressure outside.", "m**3/h", "q_L"),
            Output("lock_flow", "Air that goes through the smallest gas lock.", "m**3/h", "q_V"),
            Output("fan_flow", "Air the filter fan is chosen for.", "m**3/h", "Q_f"),
            Output(
                "governing", "1 when the people set the air, 2 when the pressure and the gas lock set it.", "1", "g"
            ),
            Output("filters", "Filter absorbers of the usual 500 m³/h, rounded up.", "1", "n_f"),
        ),
        formulas=(
            "Q_1 = q_R·N",
            "Q_2 = q_L + K·V + q_c, with q_L = k_L·V_0",
            "Q = max(Q_1, Q_2), Q_f = k_f·Q",
        ),
        assumptions=(
            (
                "The work is held above the pressure outside all the time it runs on its filters, so the leakage is "
                "the 7 % the clause sets."
            ),
            "The smallest gas lock is the one that sets the air, which is what the clause asks for.",
            "The people are the sheltered ones; people at work need more and that has to be put in instead.",
        ),
        limitations=(
            (
                "The 5 m³/(p·h) is a usual figure, not a value of this clause. The fresh air each kind of work has to "
                "give is set in table 5.1.1 and in the codes for shelters."
            ),
            (
                "The leakage of 7 % is for a work whose gas tightness has been checked. A work that leaks more needs "
                "the leakage measured."
            ),
            (
                "The filters are counted with 500 m³/h each, which is the size that is usually fitted. Use the rating "
                "of the filter that is really used."
            ),
            (
                "The air that goes in while the work runs clean, and the air of the inner circulation while it is "
                "shut, are other figures. Use mechanical/N-3210 for the shut case."
            ),
        ),
        sources=(RFJ_013_FILTER,),
        related=(
            "mechanical/N-3210",
            "mechanical/N-1201",
            "mechanical/N-3201",
            "mechanical/N-3309",
        ),
        formula=_formula,
    )
)
