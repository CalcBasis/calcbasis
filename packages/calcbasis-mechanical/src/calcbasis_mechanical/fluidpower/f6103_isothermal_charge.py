"""mechanical/F-6103 — accumulator that is charged slowly and emptied fast."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._accumulator import HIGH, LOW, PRECHARGE, check_precharge, yield_ratio
from ._air import KELVIN
from ._common import exactly_one
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6103"

TWO_STEPS = Source(
    title="CalcBasis derivation: isothermal charging, polytropic discharge",
    license_status="own_derivation",
    note="The gas is at room temperature when the accumulator is full; the fast discharge starts from there.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("usable_volume", "accumulator_volume"), "The oil needed gives the size, the size gives the oil."
    )
    patm, n = v["atmospheric_pressure"], v["discharge_exponent"]
    slow = yield_ratio(CALC_ID, v, 1.0)  # also checks the order of the pressures
    check_precharge(v, ctx)
    p0, p1, p2 = (v[k] + patm for k in ("precharge_pressure", "minimum_pressure", "maximum_pressure"))
    full = p0 / p2
    share = full * ((p2 / p1) ** (1.0 / n) - 1.0)
    volume = v["usable_volume"] / share if given == "usable_volume" else v["accumulator_volume"]
    oil = share * volume
    start = volume * full  # gas volume when full, L
    if n - 1.0 < 1e-9:
        work = p2 * start * math.log(p2 / p1)
    else:
        work = p2 * start * (1.0 - (p1 / p2) ** ((n - 1.0) / n)) / (n - 1.0)
    out = {
        "accumulator_size": volume,
        "oil_delivered": oil,
        "energy": (work - patm * oil) / 10.0,  # bar·L = 100 J
        "end_temperature": (v["gas_temperature"] + KELVIN) * (p1 / p2) ** ((n - 1.0) / n) - KELVIN,
        "slow_oil": slow * volume,
        "fast_share": share / slow,
    }
    if v["discharge_time"] is not None:
        out["mean_flow"] = 60.0 * oil / v["discharge_time"]
        out["mean_power"] = out["energy"] / v["discharge_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator for emergency supply: slow charge, fast discharge, energy",
        version="1.0.0",
        summary=(
            "Size or usable oil of an accumulator that a small pump fills slowly and that is emptied fast, as for "
            "an emergency function, with the energy it gives, the mean power and how cold the gas gets."
        ),
        keywords=(
            "emergency accumulator",
            "isothermal charge adiabatic discharge",
            "accumulator energy",
            "stored energy accumulator",
            "emergency power supply hydraulic",
            "fast discharge",
            "应急能源",
            "应急蓄能器",
            "慢充快放",
            "蓄能器储存能量",
            "等温充液绝热放液",
        ),
        inputs=(
            PRECHARGE,
            LOW,
            HIGH,
            positive("usable_volume", "Oil needed, to get the size.", "L", "V_n", required=False),
            positive(
                "accumulator_volume", "Gas volume of a given accumulator, to get the oil.", "L", "V_g", required=False
            ),
            Param(
                "discharge_exponent",
                "Exponent of the gas while it empties: 1.4 for a discharge in seconds.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="fast discharge of nitrogen as an ideal gas",
                hard_min=1.0,
                hard_max=2.0,
                soft_max=1.7,
                range_reason="worked examples at high pressure go up to 1.6",
            ),
            Param(
                "gas_temperature",
                "Temperature of the gas when the accumulator has been full for a while.",
                unit="degC",
                symbol="T_2",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            positive(
                "discharge_time", "Time in which the oil is used, to get flow and power.", "s", "t", required=False
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("accumulator_size", "Gas volume of the accumulator.", "L", "V_0"),
            Output("oil_delivered", "Oil given out between the two pressures.", "L", "ΔV"),
            Output("energy", "Energy the oil carries out.", "kJ", "E"),
            Output("mean_flow", "Mean flow over the discharge time.", "L/min", "Q_m"),
            Output("mean_power", "Mean power over the discharge time.", "kW", "P_m"),
            Output("end_temperature", "Temperature of the gas at the end of the discharge.", "degC", "T_1"),
            Output("slow_oil", "Oil that would come out in a slow discharge.", "L", "ΔV_T"),
            Output("fast_share", "Oil of the fast over that of the slow discharge.", "1", "x_f"),
        ),
        formulas=(
            "x = (p_0 + p_atm)/(p_2 + p_atm)·{[(p_2 + p_atm)/(p_1 + p_atm)]^(1/n) − 1}",
            "V_0 = V_n/x, ΔV = x·V_0",
            "V_2 = V_0·(p_0 + p_atm)/(p_2 + p_atm)",
            "E = (p_2 + p_atm)·V_2·{1 − [(p_1 + p_atm)/(p_2 + p_atm)]^((n − 1)/n)}/(n − 1) − p_atm·ΔV",
            "T_1 = T_2·[(p_1 + p_atm)/(p_2 + p_atm)]^((n − 1)/n)",
            "ΔV_T = V_0·[(p_0 + p_atm)/(p_1 + p_atm) − (p_0 + p_atm)/(p_2 + p_atm)], x_f = ΔV/ΔV_T",
            "Q_m = ΔV/t, P_m = E/t",
        ),
        assumptions=(
            ("The accumulator is charged slowly, or has stood full until the gas is back at room temperature."),
            ("Nitrogen as an ideal gas."),
        ),
        limitations=(
            ("Above about 200 bar nitrogen is less springy than an ideal gas: add some volume or ask the maker."),
            ("The oil left in the accumulator below the minimum pressure is not counted."),
        ),
        sources=(TWO_STEPS,),
        related=(
            "mechanical/F-6102",
            "mechanical/F-6101",
            "mechanical/F-6112",
            "mechanical/F-6004",
        ),
        formula=_formula,
    )
)
