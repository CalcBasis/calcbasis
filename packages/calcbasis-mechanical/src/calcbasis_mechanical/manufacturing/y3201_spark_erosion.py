"""mechanical/Y-3201 — spark erosion: pulse energy, removal rate and crater depth."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EDM, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-3201"


PULSE = ("gap_voltage", "current", "on_time", "off_time")
CIRCUIT = ("capacitance", "supply_voltage", "breakdown_voltage", "charging_resistance")


def _formula(v, ctx):
    pulse = v["generator"] == "pulse"
    need(CALC_ID, v, PULSE if pulse else CIRCUIT, f"a {v['generator']} generator")
    reject_unused(CALC_ID, v, CIRCUIT if pulse else PULSE, f"a {v['generator']} generator")
    out = {}
    if pulse:
        energy = v["gap_voltage"] * v["current"] * v["on_time"] * 1.0e-6
        cycle = v["on_time"] + v["off_time"]
        out["duty"] = v["on_time"] / cycle
    else:
        share = v["breakdown_voltage"] / v["supply_voltage"]
        if share >= 1.0:
            raise scope_error(
                CALC_ID, "the capacitor never reaches the breakdown voltage.", "It must be below the supply voltage."
            )
        energy = v["capacitance"] * v["breakdown_voltage"] ** 2 / 2.0 * 1.0e-6
        cycle = -v["charging_resistance"] * v["capacitance"] * math.log1p(-share)
    power = v["spark_share"] * energy / cycle * 1.0e6
    out |= {"pulse_energy": energy, "cycle_time": cycle, "frequency": 1.0e6 / cycle, "mean_power": power}
    if v["removal_per_energy"] is not None:
        crater = v["removal_per_energy"] * energy
        out["crater_volume"] = crater
        out["crater_depth"] = 1000.0 * (3.0 * crater / (2.0 * math.pi)) ** (1.0 / 3.0)
        out["removal_rate"] = 60.0 * v["removal_per_energy"] * power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spark erosion: pulse energy, removal rate and crater depth",
        version="1.0.0",
        summary="Energy of a spark from a pulse generator or a relaxation circuit, pulse frequency, mean power, removal rate and depth of the craters, from the metal removed per joule.",
        keywords=(
            "EDM",
            "spark erosion",
            "electrical discharge machining",
            "pulse energy",
            "电火花加工",
            "脉冲能量",
            "放电加工",
            "去除率",
        ),
        inputs=(
            Param(
                "generator",
                "pulse: electronic generator with set times. relaxation: resistor and capacitor.",
                kind="choice",
                choices=("pulse", "relaxation"),
            ),
            Param(
                "gap_voltage",
                "Voltage across the gap during the spark (pulse).",
                unit="V",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current",
                "Current during the spark (pulse).",
                unit="A",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "on_time",
                "Duration of the spark (pulse).",
                unit="µs",
                symbol="t_on",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "off_time", "Pause between two sparks (pulse).", unit="µs", symbol="t_off", required=False, hard_min=0.0
            ),
            Param(
                "capacitance",
                "Capacitance (relaxation).",
                unit="µF",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply_voltage",
                "Voltage of the supply (relaxation).",
                unit="V",
                symbol="U_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "breakdown_voltage",
                "Voltage of the capacitor when the spark starts (relaxation).",
                unit="V",
                symbol="U_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "charging_resistance",
                "Resistance in the charging circuit (relaxation).",
                unit="ohm",
                symbol="R_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_per_energy",
                "Volume of metal removed per joule, from a test on the same material.",
                unit="mm**3/J",
                symbol="g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spark_share",
                "Share of the pulses that give a proper spark.",
                symbol="λ",
                required=False,
                default=1.0,
                default_reason="every pulse",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("pulse_energy", "Energy of one spark.", "J", "W"),
            Output("cycle_time", "Time from spark to spark.", "µs", "t_c"),
            Output("frequency", "Pulses per second.", "Hz", "f"),
            Output("duty", "Share of the cycle in which current flows (pulse).", "1", "τ"),
            Output("mean_power", "Mean power of the sparks.", "W", "P"),
            Output("crater_volume", "Volume of one crater.", "mm**3", "V_c"),
            Output(
                "crater_depth", "Depth of a crater shaped as a half sphere; a measure of the roughness.", "µm", "h_c"
            ),
            Output("removal_rate", "Volume removed per minute.", "mm**3/min", "Q"),
        ),
        formulas=(
            "W = U·I·t_on (pulse), C·U_c²/2 (relaxation)",
            "t_c = t_on + t_off (pulse), −R_c·C·ln(1 − U_c/U_0) (relaxation)",
            "f = 1/t_c, P = λ·W·f",
            "V_c = g·W, h_c = (3·V_c/(2·π))^(1/3)",
            "Q = g·P",
        ),
        assumptions=(
            "The metal removed is proportional to the energy of the spark.",
            "The time of the discharge is short against the charging time of a relaxation circuit and is left out.",
        ),
        limitations=(
            "In practice the removal per joule changes with current and pulse time, so take it from a test at similar settings.",
            "Craters overlap; the roughness Ra is well below the depth of a crater.",
            "Wear of the electrode and the side gap are not included.",
        ),
        sources=(NPTEL_EDM,),
        related=(
            "mechanical/Y-3205",
            "mechanical/Y-1003",
        ),
        formula=_formula,
    )
)
