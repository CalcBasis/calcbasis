"""mechanical/U-8005 — hazard class of a reaction process."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import HEBEI, scope_error, temperature

CALC_ID = "mechanical/U-8005"


def _formula(v, ctx):
    start, high = v["process_temperature"], v["highest_reaction"]
    limit, day = v["technical_limit"], v["temperature_24h"]
    if high < start or limit < start or day <= start:
        raise scope_error(
            CALC_ID,
            "the process temperature must be the lowest of the four.",
            "Check the temperatures; a process at or above TD24 is not safe.",
        )
    if high < limit and high < day:
        grade = 1 if limit < day else 2
    elif high < day:
        grade = 3
    elif limit < day:
        grade = 4
    else:
        grade = 5
        if limit <= high:
            ctx.warn("order_not_listed", "This order is not in the table of the source; class 5 is used.")
    if grade >= 3:
        ctx.warn("high_class", "Class 3 or higher: more data on the runaway and more safeguards are needed.")
    return {"hazard_class": grade, "margin_limit": limit - high, "margin_decomposition": day - high}


register(
    Calculation(
        id=CALC_ID,
        name="Hazard class 1 to 5 of a reaction process from four temperatures",
        version="1.0.0",
        summary=(
            "Hazard class of a batch or semi-batch process from the order of the process temperature, the highest "
            "temperature of the wanted reaction, the boiling or pressure limit and the temperature with 24 h to "
            "the maximum rate, with the margins between them."
        ),
        keywords=(
            "process hazard class",
            "criticality class",
            "MTSR MTT TD24",
            "reaction hazard level",
            "Stoessel criticality",
            "reaction safety assessment",
            "工艺危险度",
            "反应工艺危险度等级",
            "MTSR",
            "MTT",
            "TD24",
            "技术最高温度",
            "精细化工",
        ),
        inputs=(
            temperature("process_temperature", "Temperature of the process.", "t_p"),
            temperature(
                "highest_reaction",
                "Highest temperature that the wanted reaction reaches after a loss of cooling, MTSR (see U-8002).",
                "t_s",
            ),
            temperature(
                "technical_limit",
                "Technical limit MTT: boiling point in an open system, temperature at the highest allowed pressure in a closed one.",
                "t_m",
            ),
            temperature(
                "temperature_24h",
                "Temperature with 24 h to the maximum rate of the decomposition, TD24 (see U-8101).",
                "t_24",
            ),
        ),
        outputs=(
            Output("hazard_class", "Hazard class of the process.", "1", "N_c"),
            Output("margin_limit", "Technical limit less highest temperature of the reaction.", "delta_degC", "Δ_m"),
            Output(
                "margin_decomposition",
                "Temperature with 24 h less highest temperature of the reaction.",
                "delta_degC",
                "Δ_24",
            ),
        ),
        formulas=(
            "class 1: t_p < t_s < t_m < t_24; class 2: t_p < t_s < t_24 < t_m",
            "class 3: t_p ≤ t_m < t_s < t_24; class 4: t_p ≤ t_m < t_24 < t_s; class 5: t_p < t_24 < t_s < t_m",
            "Δ_m = t_m − t_s, Δ_24 = t_24 − t_s",
        ),
        assumptions=(
            "Equal temperatures are put into the higher class.",
            (
                "The order t_p < t_24 < t_m < t_s is missing in the table of the source. It is put into class 5, "
                "because the decomposition starts before the limit is reached."
            ),
        ),
        limitations=(
            (
                "The table is that of the local standard of Hebei, DB13/T 5617-2022. The national standard GB/T "
                "42300-2022 could not be read; compare with it before an official assessment."
            ),
            "From class 3 on the source asks for more data on the runaway: temperatures, pressures and rates.",
            (
                "In classes 3 and 4 boiling can hold the temperature only if the condenser and the vapour line are "
                "large enough."
            ),
            "A safety assessment needs a specialist, measured data and the rules in force at the place.",
        ),
        sources=(HEBEI,),
        related=(
            "mechanical/U-8001",
            "mechanical/U-8002",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
