"""mechanical/Y-3202 — relaxation circuit for spark erosion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EDM, scope_error

CALC_ID = "mechanical/Y-3202"


# maximum of x²/ln(1/(1 − x)): root of 2·(1 − x)·ln(1/(1 − x)) = x
BEST_SHARE = 0.7153318629591615


def _formula(v, ctx):
    supply, start, end = v["supply_voltage"], v["breakdown_voltage"], v["end_voltage"]
    if start >= supply:
        raise scope_error(
            CALC_ID, "the capacitor never reaches the breakdown voltage.", "Raise the supply voltage or close the gap."
        )
    if end >= start:
        raise scope_error(CALC_ID, "the spark ends above the voltage at which it starts.", "Check end_voltage.")
    farad = v["capacitance"] * 1.0e-6
    charge = v["charging_resistance"] * farad * math.log((supply - end) / (supply - start))
    spark = v["gap_resistance"] * farad * math.log(start / end)
    energy = farad * (start**2 - end**2) / 2.0
    if v["gap_resistance"] > 0.1 * v["charging_resistance"]:
        ctx.warn("arcing", "The supply can feed the spark through the charging resistor: it may not go out but arc.")
    return {
        "first_charge_time": 1.0e6 * v["charging_resistance"] * farad * math.log(supply / (supply - start)),
        "charge_time": 1.0e6 * charge,
        "discharge_time": 1.0e6 * spark,
        "spark_energy": 1000.0 * energy,
        "frequency": 1.0 / (charge + spark),
        "mean_power": energy / (charge + spark),
        "peak_current": start / v["gap_resistance"],
        "best_voltage": BEST_SHARE * supply,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Relaxation circuit for spark erosion",
        version="1.0.0",
        summary="Charging and discharging time, spark energy, frequency and mean power of a resistor-capacitor generator, and the breakdown voltage that draws the most power from it.",
        keywords=(
            "RC generator",
            "relaxation circuit",
            "EDM",
            "charging time",
            "spark energy",
            "阻容电源",
            "RC 电源",
            "充电时间",
            "放电时间",
            "电火花",
        ),
        inputs=(
            Param(
                "supply_voltage",
                "Voltage of the supply.",
                unit="V",
                symbol="U_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "breakdown_voltage",
                "Voltage at which the spark starts.",
                unit="V",
                symbol="U_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_voltage",
                "Voltage at which the spark goes out.",
                unit="V",
                symbol="U_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "charging_resistance",
                "Resistance in the charging circuit.",
                unit="ohm",
                symbol="R_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("capacitance", "Capacitance.", unit="uF", symbol="C", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "gap_resistance",
                "Resistance of the discharge circuit with the spark burning.",
                unit="ohm",
                symbol="R_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("first_charge_time", "Time to charge from zero.", "us", "t_1"),
            Output("charge_time", "Time to charge from the end voltage, in steady running.", "us", "t_c"),
            Output("discharge_time", "Time of the spark.", "us", "t_d"),
            Output("spark_energy", "Energy given off in one spark.", "mJ", "E_s"),
            Output("frequency", "Sparks per second.", "Hz", "f_s"),
            Output("mean_power", "Mean power of the sparks.", "W", "P"),
            Output("peak_current", "Largest current of the spark.", "A", "I_p"),
            Output("best_voltage", "Breakdown voltage for the most power when charging from zero.", "V", "U_b"),
        ),
        formulas=(
            "t_1 = R_c·C·ln(U_0/(U_0 − U_c))",
            "t_c = R_c·C·ln((U_0 − U_d)/(U_0 − U_c))",
            "t_d = R_m·C·ln(U_c/U_d)",
            "E_s = C·(U_c² − U_d²)/2",
            "P = E_s/(t_c + t_d), U_b = 0.7153·U_0",
        ),
        assumptions=(
            "The spark behaves like a resistor and the supply does not feed it.",
            "The gap breaks down each time at the same voltage and clears at once.",
        ),
        limitations=(
            "The inductance of the leads limits the peak current and lets the voltage swing below zero.",
            "The breakdown voltage follows from the gap and the dielectric and scatters from spark to spark.",
        ),
        sources=(NPTEL_EDM,),
        related=(
            "mechanical/Y-3201",
            "mechanical/Y-3204",
        ),
        formula=_formula,
    )
)
