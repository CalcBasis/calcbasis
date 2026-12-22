"""mechanical/F-6111 — time to empty and to charge an accumulator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._accumulator import HIGH, LOW, PRECHARGE, check_precharge, yield_ratio
from ._common import pressure
from ._oil import ATMOSPHERE, EXPONENT, positive
from ._throttle import rated_drop, rated_flow

CALC_ID = "mechanical/F-6111"

EMPTYING = Source(
    title="CalcBasis derivation: accumulator that empties through a valve",
    license_status="own_derivation",
    note="The gas follows a polytropic change and the valve lets the oil out with the square root of the pressure drop. The "
    "time is the integral of the oil volume over the flow.",
)
STEPS = 200


def _formula(v, ctx):
    patm, n = v["atmospheric_pressure"], v["polytropic_exponent"]
    low, high, back = v["minimum_pressure"], v["maximum_pressure"], v["back_pressure"]
    volume = v["gas_volume"] * yield_ratio(CALC_ID, v, n)
    if back >= low:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the accumulator cannot push the oil against {back:.4g} bar down to {low:.4g} bar. No result is "
            "returned.",
            hint="The pressure behind the valve must be below the lowest accumulator pressure.",
        )
    check_precharge(v, ctx)
    gas0 = v["gas_volume"] * (v["precharge_pressure"] + patm) ** (1.0 / n)

    def slope(root: float) -> float:
        # oil per pressure times 2·root, with root = sqrt(p - back): smooth also near the back pressure
        absolute = back + root * root + patm
        return 2.0 * gas0 / (n * absolute ** (1.0 / n + 1.0))

    a, z = math.sqrt(low - back), math.sqrt(high - back)
    width = (z - a) / STEPS
    total = sum((1.0 if i in (0, STEPS) else 4.0 if i % 2 else 2.0) * slope(a + i * width) for i in range(STEPS + 1))
    unit = v["rated_flow"] / math.sqrt(v["rated_pressure_drop"])  # L/min per sqrt(bar)
    seconds = 60.0 * total * width / 3.0 / unit
    out = {
        "discharge_time": seconds,
        "oil_volume": volume,
        "first_flow": unit * z,
        "last_flow": unit * a,
        "mean_flow": 60.0 * volume / seconds,
    }
    if v["wanted_time"] is not None:
        out["needed_rated_flow"] = v["rated_flow"] * seconds / v["wanted_time"]
    if v["pump_flow"] is not None:
        out["charging_time"] = 60.0 * volume / v["pump_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator discharge time through a valve, and charging time",
        version="1.0.0",
        summary=(
            "Time in which a gas-charged accumulator gives its oil through a valve or orifice, with the flow at "
            "the start and at the end, the valve size a wanted time needs, and the time a pump takes to charge "
            "the accumulator again."
        ),
        keywords=(
            "accumulator discharge time",
            "accumulator emptying",
            "accumulator charging time",
            "flow from accumulator",
            "accumulator valve size",
            "蓄能器放液时间",
            "蓄能器充液时间",
            "蓄能器排油流量",
            "放油时间",
            "蓄能器出口阀",
        ),
        inputs=(
            positive("gas_volume", "Gas volume of the accumulator without oil, its size.", "L", "V_0"),
            PRECHARGE,
            LOW,
            HIGH,
            rated_flow("Rated flow of the valve, with lines and accumulator port, at the pressure drop below."),
            rated_drop("Pressure drop at the rated flow."),
            pressure(
                "back_pressure",
                "Steady pressure behind the valve.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="oil flows to a place without pressure",
            ),
            EXPONENT,
            positive("pump_flow", "Pump flow that charges the accumulator.", "L/min", "Q_P", required=False),
            positive("wanted_time", "Discharge time wanted, to get the size of the valve.", "s", "t_w", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("discharge_time", "Time from the highest to the lowest pressure.", "s", "t"),
            Output("oil_volume", "Oil given out.", "L", "ΔV"),
            Output("first_flow", "Flow at the start.", "L/min", "Q_2"),
            Output("last_flow", "Flow at the end.", "L/min", "Q_1"),
            Output("mean_flow", "Mean flow.", "L/min", "Q_m"),
            Output("needed_rated_flow", "Rated flow of a valve for the wanted time.", "L/min", "Q_Nw"),
            Output("charging_time", "Time of the pump for the same oil.", "s", "t_L"),
        ),
        formulas=(
            "V(p) = V_0·[(p_0 + p_atm)/(p + p_atm)]^(1/n)",
            "ΔV = V(p_1) − V(p_2)",
            "Q(p) = Q_N·√[(p − p_b)/Δp_N], Q_1 = Q(p_1), Q_2 = Q(p_2)",
            "t = ∫ V(p)/[n·(p + p_atm)·Q(p)] dp from p_1 to p_2",
            "Q_m = ΔV/t, t_L = ΔV/Q_P",
            "Q_Nw = Q_N·t/t_w",
        ),
        assumptions=(
            ("One exponent for the whole discharge, and turbulent flow through the valve."),
            ("The pressure behind the valve stays the same."),
        ),
        limitations=(
            ("Accumulators have a highest flow of their own: compare the first flow with the data sheet."),
            ("A cylinder behind the valve changes the back pressure with its load and speed."),
        ),
        sources=(EMPTYING,),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6103",
            "mechanical/F-6112",
            "mechanical/F-4002",
        ),
        formula=_formula,
    )
)
