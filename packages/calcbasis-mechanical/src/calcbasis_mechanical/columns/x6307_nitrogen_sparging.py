"""mechanical/X-6307 — oxygen out of a liquid with nitrogen."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, bisect, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-6307"


SPARGING = own(
    "Oxygen balance of a sparged liquid",
    "Balance of a mixed tank over time, of one stage and of a cascade in counterflow (Kremser).",
)


def _formula(v, ctx):
    first, last, beta = v["inlet_oxygen"], v["wanted_oxygen"], v["solubility"]
    warm = v["temperature"] + ZERO
    if warm <= 0.0:
        raise scope_error(CALC_ID, "the temperature is at absolute zero.", "Check the temperature.")
    floor = beta * v["gas_oxygen"] * v["pressure"] * 1000.0 * 31.998 / (R_GAS * warm)
    if not last < first:
        raise value_error(CALC_ID, "the wanted content must be below the start.", "Exchange the contents.")
    if last <= floor * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"this gas only reaches {floor:.4g} mg/L.", "Use purer nitrogen.")
    volume, approach, n = beta * v["liquid"], v["saturation"], v["stages"]
    rest = (last - floor) / (first - floor)

    def left(log):
        return 1.0 / (n + 1.0) if abs(log) < 1e-9 else math.expm1(log) / math.expm1(min((n + 1.0) * log, 700.0))

    low, high = math.log(1.0 - rest) if rest < 0.5 else -50.0, 1.0
    while left(high) > rest:
        high *= 2.0
        if high > 600.0:
            raise scope_error(CALC_ID, "the content is too low for so few stages.", "Take more stages.")
    factor = math.exp(bisect(lambda log: rest - left(log), min(low, -1e-6) * 1.0001 - 1e-9, high))
    tank = volume / approach * math.log(1.0 / rest)
    return {
        "equilibrium_oxygen": floor,
        "tank_gas": tank,
        "single_gas": volume / approach * (first - last) / (last - floor),
        "counterflow_gas": factor * volume,
        "tank_volumes": tank / v["liquid"] * ZERO / warm * v["pressure"] / 101.325,
        "least_gas": volume * (1.0 - rest),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nitrogen sparging: gas to strip oxygen from a liquid",
        version="1.0.0",
        summary=(
            "Nitrogen that brings dissolved oxygen in a liquid down to a wanted content, in a tank, in one mixed "
            "stage and in several stages in counterflow."
        ),
        keywords=(
            "nitrogen sparging oxygen removal",
            "inert gas stripping dissolved oxygen",
            "deoxygenation nitrogen demand",
            "sparge gas volume tank",
            "氮气脱氧",
            "氮气置换 溶解氧",
            "鼓氮 除氧",
            "脱氧 氮气用量",
            "惰性气 汽提 氧",
        ),
        inputs=(
            positive("liquid", "Liquid in the tank, or liquid per hour in a continuous stage.", "m**3", "V_L"),
            positive("inlet_oxygen", "Dissolved oxygen at the start.", "mg/L", "c_1"),
            positive("wanted_oxygen", "Dissolved oxygen wanted.", "mg/L", "c_2"),
            positive(
                "solubility", "Oxygen in the liquid over oxygen in the gas at equilibrium, both per volume.", "1", "β"
            ),
            Param(
                "gas_oxygen",
                "Volume fraction of oxygen in the nitrogen.",
                symbol="y_0",
                default=0.0,
                default_reason="pure nitrogen",
                hard_min=0.0,
                hard_max=0.1,
            ),
            temperature(
                "temperature", "Temperature of the liquid.", "t", default=20.0, default_reason="room temperature"
            ),
            positive(
                "pressure",
                "Absolute pressure in the gas.",
                "kPa",
                "P",
                default=101.325,
                default_reason="one atmosphere",
            ),
            Param(
                "saturation",
                "Approach of the leaving gas to equilibrium.",
                symbol="E",
                default=1.0,
                default_reason="fine bubbles in a deep tank",
                hard_min=0.01,
                hard_max=1.0,
            ),
            positive(
                "stages",
                "Ideal stages in counterflow.",
                "1",
                "N",
                default=3.0,
                default_reason="for comparison",
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("equilibrium_oxygen", "Lowest content this gas can reach.", "mg/L", "c_e"),
            Output("tank_gas", "Gas for a tank, at temperature and pressure.", "m**3", "G_T"),
            Output("single_gas", "Gas for one mixed stage.", "m**3", "G_1"),
            Output("counterflow_gas", "Gas for the stages in counterflow.", "m**3", "G_N"),
            Output("tank_volumes", "Gas for a tank over liquid, at 0 °C and 101.325 kPa.", "1", "g_T"),
            Output("least_gas", "Gas in counterflow with endless stages.", "m**3", "G_m"),
        ),
        formulas=(
            "c_e = β·y_0·P·31.998/(R·T)",
            "G_T = β·V_L/E·ln[(c_1 − c_e)/(c_2 − c_e)]",
            "G_1 = β·V_L/E·(c_1 − c_2)/(c_2 − c_e)",
            "(c_2 − c_e)/(c_1 − c_e) = (S − 1)/[S^(N + 1) − 1], G_N = S·β·V_L",
            "G_m = β·V_L·(c_1 − c_2)/(c_1 − c_e)",
            "g_T = G_T/V_L·(273.15/T)·(P/101.325)",
        ),
        assumptions=(
            "The liquid in a tank or a stage is mixed; the gas volume hardly changes on its way.",
            "The head of the liquid is left out: take the mean pressure in the tank for deep tanks.",
        ),
        limitations=(
            "Large bubbles leave far from equilibrium; the approach has to be measured.",
            "Volatile parts of the liquid leave with the gas as well: mechanical/X-7003 shows how much.",
            "An open surface takes up oxygen again.",
        ),
        sources=(SPARGING,),
        related=(
            "mechanical/X-1502",
            "mechanical/X-6306",
            "mechanical/X-7003",
        ),
        formula=_formula,
    )
)
