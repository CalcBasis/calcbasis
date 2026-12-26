"""mechanical/N-1205 — air change rate from the decay of a tracer gas."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-1205"


def _formula(v, ctx):
    rows, floor = v["readings"], v["background"]
    if any(r["concentration"] <= floor for r in rows):
        raise scope_error(
            CALC_ID,
            "a reading is not above the background.",
            "Leave out the readings at the end that reach the background.",
        )
    x = [r["time"] for r in rows]
    y = [math.log(r["concentration"] - floor) for r in rows]
    count, xm, ym = len(rows), math.fsum(x) / len(rows), math.fsum(y) / len(rows)
    sxx = math.fsum((a - xm) ** 2 for a in x)
    if sxx < 1e-12:
        raise scope_error(CALC_ID, "all readings are from the same time.", "Give readings at different times.")
    rate = -math.fsum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True)) / sxx
    if rate <= 1e-9:
        raise scope_error(
            CALC_ID, "the concentration does not fall.", "The source must have stopped before the first reading."
        )
    rest = math.fsum((b - ym + rate * (a - xm)) ** 2 for a, b in zip(x, y, strict=True))
    whole = math.fsum((b - ym) ** 2 for b in y)
    start = ym + rate * xm
    if start > 600.0:
        raise scope_error(CALC_ID, "the line cannot be drawn back to time 0.", "Count the time from the first reading.")
    out = {
        "air_changes": rate,
        "determination": max(0.0, 1.0 - rest / whole),
        "start_concentration": math.exp(start),
        "time_constant": 1.0 / rate,
    }
    if count > 2:
        out["standard_error"] = math.sqrt(rest / (count - 2) / sxx)
        if out["determination"] < 0.98:
            ctx.warn("scatter", "The readings do not lie well on a line. Check mixing, sources and wind.")
    else:
        ctx.warn("two_readings", "Two readings give no check. Take at least five.")
    if v["volume"] is not None:
        out["air_flow"] = rate * v["volume"]
    if v["removal"] is not None:
        if v["removal"] >= 1.0:
            raise scope_error(CALC_ID, "the last trace is never removed.", "Give a removal below 1, such as 0.99.")
        out["removal_time"] = -math.log(1.0 - v["removal"]) / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air change rate from the decay of a tracer gas, and time to clear a room",
        version="1.0.0",
        summary=(
            "Air changes per hour of a room from measured concentrations of a tracer gas or of carbon dioxide "
            "after the source stops, by regression of the logarithm, with its uncertainty, the flow of outdoor "
            "air and the time that removes a wanted share."
        ),
        keywords=(
            "tracer gas decay",
            "air change rate measurement",
            "CO2 decay test",
            "concentration decay method",
            "clearance time ventilation",
            "ACH from CO2",
            "示踪气体衰减法",
            "换气次数测试",
            "CO2衰减法",
            "实测新风量",
            "通风排除时间",
        ),
        inputs=(
            Param(
                "readings",
                "Readings after the source has stopped.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("time", "Time of the reading.", unit="h", symbol="τ_j", hard_min=0.0),
                    Param(
                        "concentration",
                        "Concentration at this time, in any unit, the same for all readings and the background.",
                        symbol="c_j",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "background",
                "Concentration of the gas in the outdoor air, in the same unit.",
                symbol="c_b",
                hard_min=0.0,
                default=0.0,
                default_reason="the outdoor air has none of the gas",
            ),
            Param(
                "volume",
                "Air volume of the room.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "removal",
                "Share of a pollutant to be removed, for the time that this takes.",
                symbol="η_x",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
            Output("standard_error", "Standard error of the air changes, from three readings on.", "1/h", "s_n"),
            Output("determination", "Coefficient of determination of the straight line.", "1", "R_2"),
            Output("start_concentration", "Concentration above the background at time 0, from the line.", "1", "c_0"),
            Output("air_flow", "Outdoor air that enters.", "m**3/h", "V_o"),
            Output("time_constant", "Time in which the air is changed once.", "h", "τ_c"),
            Output("removal_time", "Time that removes the wanted share.", "h", "τ_x"),
        ),
        formulas=(
            "y_j = ln(c_j − c_b)",
            "n_a = −Σ (τ_j − τ_m)·(y_j − y_m)/Σ (τ_j − τ_m)²",
            "c_0 = exp(y_m + n_a·τ_m)",
            "R_2 = 1 − Σ (y_j − y_m + n_a·(τ_j − τ_m))²/Σ (y_j − y_m)²",
            "s_n = {Σ (y_j − y_m + n_a·(τ_j − τ_m))²/[(J − 2)·Σ (τ_j − τ_m)²]}^0.5",
            "V_o = n_a·V_r",
            "τ_c = 1/n_a",
            "τ_x = −ln(1 − η_x)/n_a",
        ),
        assumptions=(
            ("The air in the room is well mixed, the air change is steady, and nothing gives off or takes up the gas."),
            "The air that comes in has the background concentration.",
        ),
        limitations=(
            "Nobody may be in the room when carbon dioxide is the tracer.",
            "Air from other rooms counts as outdoor air only if it holds no tracer.",
            "The standard error covers the scatter of the readings, not poor mixing or a wrong background.",
            "In a poorly mixed room it takes longer to remove a pollutant than the result says.",
        ),
        sources=(
            own(
                "Mass balance of a well mixed room",
                "V·dc/dt = −V_o·(c − c_b), so the logarithm of the excess falls on a straight line; the slope comes from least squares.",
            ),
        ),
        related=(
            "mechanical/N-1203",
            "mechanical/N-1204",
            "mechanical/N-3401",
        ),
        formula=_formula,
    )
)
