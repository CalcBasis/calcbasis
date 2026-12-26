"""mechanical/Y-8104 — carbon potential from oxygen probe, dew point or CO2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    NPL_HUMIDITY,
    PROBE_PATENT,
    WPI_CARBON,
    dew_point_water,
    need,
    one_of,
    scope_error,
    vapour_pressure_water,
)

CALC_ID = "mechanical/Y-8104"


GAS = 8.314462618
FARADAY = 96485.33212


def _formula(v, ctx):
    hot = v["temperature"] + 273.15
    nernst = 1000.0 * GAS * hot / (4.0 * FARADAY)  # mV
    fahrenheit = 1.8 * v["temperature"] + 32.0
    monoxide = v["carbon_monoxide"] / 100.0
    given = one_of(CALC_ID, v, ("probe_voltage", "carbon_dioxide", "dew_point"))
    burnt = (86.81 - 282400.0 / hot) / GAS
    steam = (55.85 - 247500.0 / hot) / GAS
    if given == "probe_voltage":
        root = 0.5 * (math.log(0.209) - v["probe_voltage"] / nernst)
    elif given == "carbon_dioxide":
        root = math.log(v["carbon_dioxide"] / v["carbon_monoxide"]) + burnt
    else:
        need(CALC_ID, v, ("hydrogen",), "the dew point")
        root = math.log(vapour_pressure_water(v["dew_point"]) / (v["hydrogen"] / 100.0)) + steam
    voltage = nernst * (math.log(0.209) - 2.0 * root)
    level = (
        voltage
        - 876.5
        - 0.1601 * fahrenheit
        + (25.337 + 0.05512 * fahrenheit) * math.log10(v["carbon_monoxide"] / 20.0)
    ) / (0.1249 * fahrenheit - 55.75)
    if level > 1.0:
        raise scope_error(
            CALC_ID, "the reading does not belong to a carburizing gas.", "Check the reading and its unit."
        )
    dioxide = monoxide * math.exp(root - burnt)
    activity = monoxide**2 / dioxide * math.exp(20530.65 / hot - 20.98)
    out = {
        "carbon_potential": 10.0**level,
        "carbon_activity": activity,
        "oxygen_exponent": 2.0 * root / math.log(10.0),
        "probe_reading": voltage,
        "dioxide_reading": 100.0 * dioxide,
    }
    if v["hydrogen"] is not None:
        water = v["hydrogen"] / 100.0 * math.exp(root - steam)
        if water < 0.5:
            out["dew_reading"] = dew_point_water(water)
    if activity > 1.0:
        ctx.warn("soot", "The carbon activity is above 1: the gas can drop soot, and the reading may be false.")
    elif out["carbon_potential"] > 1.4 or out["carbon_potential"] < 0.1:
        ctx.warn("outside_fit", "The carbon potential lies outside the usual 0.1 to 1.4 %: treat it as a rough value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon potential from oxygen probe, dew point or CO2",
        version="1.0.0",
        summary="Carbon potential and carbon activity of a furnace gas from the voltage of an oxygen probe, the carbon dioxide or the dew point, with the readings that the other two instruments should show.",
        keywords=(
            "carbon potential",
            "oxygen probe",
            "dew point",
            "carburizing atmosphere",
            "carbon activity",
            "endothermic gas",
            "碳势",
            "氧探头",
            "露点",
            "渗碳气氛",
            "碳活度",
        ),
        inputs=(
            Param(
                "temperature", "Temperature of the furnace.", unit="degC", symbol="T", hard_max=1100.0, hard_min=750.0
            ),
            Param(
                "carbon_monoxide",
                "Carbon monoxide in the gas.",
                unit="percent",
                symbol="CO",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "hydrogen",
                "Hydrogen in the gas, needed for the dew point.",
                unit="percent",
                symbol="H_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "probe_voltage",
                "Voltage of the oxygen probe against air, in millivolts.",
                unit="mV",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1400.0,
            ),
            Param(
                "carbon_dioxide",
                "Carbon dioxide in the gas.",
                unit="percent",
                symbol="CO_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "dew_point",
                "Dew point of the gas.",
                unit="degC",
                symbol="t_d",
                required=False,
                hard_max=60.0,
                hard_min=-60.0,
            ),
        ),
        outputs=(
            Output("carbon_potential", "Carbon in plain steel that is in balance with the gas.", "percent", "C_p"),
            Output("carbon_activity", "Carbon activity against graphite.", "1", "a_C"),
            Output(
                "oxygen_exponent", "Decimal logarithm of the oxygen pressure in bar.", "1", "lg p", intermediate=True
            ),
            Output("probe_reading", "Voltage of an oxygen probe in this gas.", "mV", "E_p"),
            Output("dioxide_reading", "Carbon dioxide in balance.", "percent", "CO_2e"),
            Output("dew_reading", "Dew point in balance.", "degC", "t_e"),
        ),
        formulas=(
            "p_O2 = 0.209·exp(−4·F·E/(R·T_K))",
            "√p_O2 = (CO_2/CO)·exp((86.81 − 282400/T_K)/R) = (p_H2O/H_2)·exp((55.85 − 247500/T_K)/R)",
            "a_C = CO²/CO_2·exp(20530.65/T_K − 20.98)",
            "E = 876.5 + 0.1601·T_F − (55.75 − 0.1249·T_F)·lg C_p − (25.337 + 0.05512·T_F)·lg(CO/20)",
        ),
        assumptions=(
            "The gas has a pressure of 1 bar and is in balance with the steel and in itself.",
            "The steel is plain carbon steel.",
        ),
        limitations=(
            "Alloyed steel takes up another carbon content: chromium raises it, nickel and silicon lower it.",
            "A furnace gas is rarely in full balance. Correct the result with a foil test.",
        ),
        sources=(
            PROBE_PATENT,
            WPI_CARBON,
            NPL_HUMIDITY,
        ),
        related=(
            "mechanical/Y-8101",
            "mechanical/Y-8102",
            "mechanical/Y-8103",
        ),
        formula=_formula,
    )
)
