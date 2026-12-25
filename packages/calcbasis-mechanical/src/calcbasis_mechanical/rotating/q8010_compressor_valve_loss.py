"""mechanical/Q-8010 — pressure loss of compressor valves."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, VALVE_WORK, scope_error

CALC_ID = "mechanical/Q-8010"


def _formula(v, ctx):
    piston, passage = v["piston_area"] / 1e4, v["equivalent_area"] / 1e4
    stroke, turns = v["stroke"] / 1000.0, v["speed"] / 60.0
    energy = 1000.0 * v["compressibility"] * R_GAS * (v["temperature"] + KELVIN) / v["molar_mass"]  # J/kg
    density, sound = 1000.0 * v["pressure"] / energy, math.sqrt(v["heat_capacity_ratio"] * energy)
    speed = 2.0 * stroke * turns
    gas = speed * piston / passage
    start = 2.0 * v["open_share"] - 1.0  # cosine of the crank angle at which the valve opens
    peak = 0.5 * math.pi * gas * (1.0 if start >= 0.0 else math.sqrt(1.0 - start * start))
    if peak >= sound:
        raise scope_error(CALC_ID, "the gas would reach the speed of sound in the valve.", "Take larger valves.")
    # mean of sin² over the volume; (2 - C)·(1 + C)/3 is the polynomial over 1 + C
    mean = (2.0 - start) * (1.0 + start) / 3.0
    loss = 0.5 * density * (0.5 * math.pi * gas) ** 2 * mean / 1000.0
    if peak > 0.3 * sound:
        ctx.warn("fast_gas", "Above Mach 0.3 at the peak the gas expands in the valve: the real loss is larger.")
    if loss > 0.1 * v["pressure"]:
        ctx.warn("large_loss", "The valves take more than a tenth of the pressure.")
    return {
        "mean_piston_speed": speed,
        "mean_gas_velocity": gas,
        "valve_mach": gas / sound,
        "largest_gas_velocity": peak,
        "mean_pressure_loss": loss,
        "relative_loss": loss / v["pressure"],
        "power_loss": loss * v["open_share"] * piston * stroke * turns,
        "density": density,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss of compressor valves",
        version="1.0.0",
        summary="Velocity and Mach number of the gas in the suction or discharge valves of a piston compressor from their equivalent area, the mean pressure loss over the stroke and the power that it takes.",
        keywords=(
            "compressor valve loss",
            "valve Mach number",
            "equivalent valve area",
            "reciprocating compressor valve",
            "气阀压力损失",
            "阀隙速度",
            "阀隙马赫数",
            "气阀当量面积",
        ),
        inputs=(
            Param(
                "piston_area",
                "Area of the piston on the side of these valves.",
                unit="cm**2",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "equivalent_area",
                "Equivalent flow area of all valves of that side for one direction: area of the ideal nozzle with the same flow.",
                unit="cm**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Absolute pressure of the gas at the valve.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the gas at the valve.",
                unit="degC",
                symbol="t",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compressibility",
                "Compressibility factor of the gas.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "open_share",
                "Share of the stroke during which the valve is open, at its end.",
                symbol="y",
                required=False,
                default=1.0,
                default_reason="whole stroke",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("mean_piston_speed", "Mean speed of the piston.", "m/s", "c_m"),
            Output(
                "mean_gas_velocity", "Mean velocity in the equivalent area, with the mean piston speed.", "m/s", "w_m"
            ),
            Output("valve_mach", "Mach number of that velocity.", "1", "M_v"),
            Output("largest_gas_velocity", "Largest velocity while the valve is open.", "m/s", "w_max"),
            Output("mean_pressure_loss", "Pressure loss, mean over the volume that flows.", "kPa", "Δp"),
            Output("relative_loss", "That loss over the pressure at the valve.", "1", "ζ_p"),
            Output("power_loss", "Power that the valves take.", "kW", "P_v"),
            Output("density", "Density of the gas at the valve.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "c_m = 2·s·N, w_m = c_m·A_p/A_e, M_v = w_m/a",
            "w(φ) = (π/2)·w_m·sin φ, cos φ_0 = 1 − 2·(1 − y)",
            "Δp = (ρ/2)·∫w² dV/∫dV = (ρ/2)·(π·w_m/2)²·(2/3 + C − C³/3)/(1 + C), C = cos φ_0",
            "P_v = Δp·y·A_p·s·N",
        ),
        assumptions=(
            "The piston moves as a sine and the valve is fully open during its share of the stroke.",
            "The gas flows through the equivalent area without change of density and its velocity is lost behind it.",
        ),
        limitations=(
            "Flutter, late closing and the spring of the valve are not covered.",
            "The passages and nozzles of the cylinder add their own loss.",
        ),
        sources=(
            VALVE_WORK,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-8002",
            "mechanical/Q-8004",
            "mechanical/Q-8009",
        ),
        formula=_formula,
    )
)
