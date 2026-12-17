"""mechanical/V-9002 — log mean temperature difference of a counterflow or parallel-flow heat exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9002"

ARRANGEMENTS = ("counterflow", "parallel_flow")


def _temperature(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-273.15, hard_max=2000.0)


HOT_IN = _temperature("hot_inlet_temperature", "Inlet temperature of the hot stream.", "T_h1")
HOT_OUT = _temperature("hot_outlet_temperature", "Outlet temperature of the hot stream.", "T_h2")
COLD_IN = _temperature("cold_inlet_temperature", "Inlet temperature of the cold stream.", "T_c1")
COLD_OUT = _temperature("cold_outlet_temperature", "Outlet temperature of the cold stream.", "T_c2")
TEMPERATURES = (HOT_IN, HOT_OUT, COLD_IN, COLD_OUT)

LMTD_THEORY = Source(
    title="Log mean temperature difference of a two-stream heat exchanger (standard heat transfer theory)",
    license_status="public_domain",
    note="With constant heat capacity rates and a constant overall coefficient, integrating the energy "
    "balance along the exchanger gives Q = U·A·ΔT_lm with ΔT_lm = (ΔT_1 − ΔT_2)/ln(ΔT_1/ΔT_2), where ΔT_1 and "
    "ΔT_2 are the temperature differences between the streams at the two ends. Found in every heat transfer "
    "text, e.g. Incropera and DeWitt, Fundamentals of Heat and Mass Transfer, chapter 11. Checked on "
    "2026-12-17 against the documented examples of the open-source ht library (Incropera example 11.1: "
    "43.2004 K counterflow and 39.7525 K parallel flow for 100/60 °C against 30/40.2 °C).",
    url="https://ht.readthedocs.io/en/release/ht.core.html",
)


def check_streams(v, calc_id: str) -> None:
    """The hot stream must not warm up, the cold stream must not cool down, and hot must enter above cold."""
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    if th2 > th1 or tc2 < tc1:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the hot stream must leave no warmer than it enters and the cold stream no colder.",
            hint="Check that the hot and cold streams, or inlet and outlet, are not exchanged.",
        )
    if th1 <= tc1:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the hot stream enters at {th1:g} °C, not above the cold inlet at {tc1:g} °C.",
            hint="Check that the hot and cold streams are not exchanged.",
        )
    if th1 == th2 and tc1 == tc2:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: neither stream changes temperature. Two isothermal "
            "streams have the constant difference between them. No result is returned.",
            hint="Give the inlet and outlet temperatures of both streams.",
        )


def log_mean(dt1: float, dt2: float) -> float:
    if abs(dt1 - dt2) <= 1e-9 * max(dt1, dt2):
        return 0.5 * (dt1 + dt2)
    return (dt1 - dt2) / math.log(dt1 / dt2)


def counterflow_lmtd(v, calc_id: str) -> tuple[float, float, float]:
    """ΔT at the hot end, ΔT at the cold end and their log mean, for counterflow."""
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    dt1, dt2 = th1 - tc2, th2 - tc1
    if dt1 <= 0.0 or dt2 <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: the terminal temperature differences are "
            f"{dt1:.4g} K and {dt2:.4g} K; a stream cannot be brought past the temperature of the other "
            "stream at the same end. No result is returned.",
            hint="The cold outlet must stay below the hot inlet, and the hot outlet above the cold inlet.",
        )
    return dt1, dt2, log_mean(dt1, dt2)


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    if v["flow_arrangement"] == "counterflow":
        dt1, dt2, lmtd = counterflow_lmtd(v, CALC_ID)
        if tc2 > th2:
            ctx.warn(
                "temperature_cross",
                f"The cold stream leaves at {tc2:g} °C, above the hot outlet at {th2:g} °C. Pure counterflow "
                "allows this; a shell with two or more tube passes does not without a low correction factor "
                "(see mechanical/V-9003).",
            )
    else:
        dt1, dt2 = th1 - tc1, th2 - tc2
        if dt2 <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: in parallel flow the cold outlet ({tc2:g} °C) "
                f"cannot reach the hot outlet ({th2:g} °C). No result is returned.",
                hint="Use counterflow for these temperatures, or check the outlet temperatures.",
            )
        lmtd = log_mean(dt1, dt2)
    return {
        "log_mean_temperature_difference": lmtd,
        "temperature_difference_end_1": dt1,
        "temperature_difference_end_2": dt2,
        "arithmetic_mean_difference": 0.5 * (dt1 + dt2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Log mean temperature difference (counterflow and parallel flow)",
        version="1.0.0",
        summary=(
            "Log mean temperature difference of a two-stream heat exchanger from the four terminal "
            "temperatures, ΔT_lm = (ΔT_1 − ΔT_2)/ln(ΔT_1/ΔT_2), for counterflow or parallel flow. It is the "
            "driving temperature difference in Q = U·A·ΔT_lm."
        ),
        keywords=(
            "LMTD",
            "log mean temperature difference",
            "mean temperature difference",
            "counterflow",
            "parallel flow",
            "cocurrent",
            "heat exchanger temperature difference",
            "对数平均温差",
            "平均温差",
            "逆流",
            "并流",
            "顺流",
            "换热器温差",
        ),
        inputs=(
            *TEMPERATURES,
            Param(
                "flow_arrangement",
                "Direction of the two streams: counterflow (opposite directions) or parallel_flow (same direction).",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
        ),
        outputs=(
            Output("log_mean_temperature_difference", "Log mean temperature difference.", "delta_degC", "ΔT_lm"),
            Output(
                "temperature_difference_end_1",
                "Difference between the streams at the hot stream inlet end.",
                "delta_degC",
                "ΔT_1",
            ),
            Output(
                "temperature_difference_end_2",
                "Difference between the streams at the hot stream outlet end.",
                "delta_degC",
                "ΔT_2",
            ),
            Output(
                "arithmetic_mean_difference",
                "Arithmetic mean of the two terminal differences, for comparison.",
                "delta_degC",
                "ΔT_am",
                intermediate=True,
            ),
        ),
        formulas=(
            "ΔT_lm = (ΔT_1 − ΔT_2)/ln(ΔT_1/ΔT_2)",
            "ΔT_1 = T_h1 − T_c2, ΔT_2 = T_h2 − T_c1   (counterflow)",
            "ΔT_1 = T_h1 − T_c1, ΔT_2 = T_h2 − T_c2   (parallel flow)",
        ),
        assumptions=(
            "Constant specific heats and a constant overall heat transfer coefficient along the exchanger.",
            "No heat loss to the surroundings; one stream may be isothermal (condensing or boiling at "
            "constant temperature), in which case both arrangements give the same value.",
            "When the two terminal differences are equal the log mean equals that difference.",
        ),
        limitations=(
            "Multi-pass and crossflow exchangers need the correction factor F on the counterflow value "
            "(mechanical/V-9003).",
            "Where a stream desuperheats, condenses and subcools in one exchanger, the heat release is not "
            "linear in temperature and the exchanger must be split into zones.",
        ),
        sources=(LMTD_THEORY,),
        related=("mechanical/V-9003", "mechanical/V-9001", "mechanical/V-9006", "mechanical/V-9008"),
        formula=_formula,
    )
)
