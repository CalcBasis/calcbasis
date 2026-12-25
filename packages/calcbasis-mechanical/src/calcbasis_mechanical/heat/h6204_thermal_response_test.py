"""mechanical/H-6204 — thermal response test of a borehole or probe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6204"


LINE = own(
    "Line source in an endless medium",
    "Derived from the exponential integral of the line source with its logarithm for long times.",
)
EULER = 0.5772156649


def _fit(points):
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    spread = sum((x - mx) ** 2 for x, _ in points)
    if spread < 1e-9:
        raise scope_error(CALC_ID, "the readings used have the same time.", "Give readings over a longer time.")
    slope = sum((x - mx) * (y - my) for x, y in points) / spread
    rest = sum((y - my - slope * (x - mx)) ** 2 for x, y in points)
    return slope, my - slope * mx, math.sqrt(rest / (n - 2)), spread


def _formula(v, ctx):
    readings = sorted((row["time"] * 3600.0, row["reading"]) for row in v["readings"])
    per_length = v["power"] / v["depth"]
    capacity, radius = v["heat_capacity"] * 1e6, v["radius"] / 1000.0
    first = v["start_time"] * 3600.0 if v["start_time"] is not None else readings[0][0]
    for _ in range(50):
        points = [(math.log(t), y) for t, y in readings if t >= first * (1.0 - 1e-9)]
        if len(points) < 3:
            raise scope_error(CALC_ID, "fewer than three readings are late enough.", "The test was too short.")
        slope, base, scatter, spread = _fit(points)
        if slope <= 0.0:
            raise scope_error(CALC_ID, "the temperature does not rise.", "Check the readings.")
        k = per_length / (4.0 * math.pi * slope)
        earliest = 5.0 * radius**2 * capacity / k
        if v["start_time"] is not None or earliest <= first * (1.0 + 1e-9):
            break
        first = earliest
    if v["start_time"] is not None and earliest > first:
        ctx.warn("early_readings", "Readings before 5·r²/a are used: the logarithm does not hold for them yet.")
    diffusivity = k / capacity
    line = (math.log(4.0 * diffusivity / radius**2) - EULER) / (4.0 * math.pi * k)
    resistance = (base - v["ground_temperature"]) / per_length - line
    if resistance < 0.0:
        ctx.warn("negative_resistance", "The borehole resistance is negative: check radius, capacity and ground.")
    return {
        "conductivity": k,
        "borehole_resistance": resistance,
        "slope": slope,
        "used_from": next(t for t, _ in readings if t >= first * (1.0 - 1e-9)) / 3600.0,
        "used_readings": len(points),
        "scatter": scatter,
        "conductivity_error": k * scatter / math.sqrt(spread) / slope,
        "diffusivity": diffusivity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ground conductivity from a thermal response test (line source)",
        version="1.0.0",
        summary=(
            "Conductivity of the ground and resistance of the borehole from the mean fluid temperature measured "
            "while a borehole heat exchanger, or a heated needle, gets a constant power."
        ),
        keywords=(
            "thermal response test",
            "TRT ground conductivity",
            "line source method",
            "needle probe thermal conductivity",
            "borehole thermal resistance test",
            "热响应试验",
            "岩土导热系数测试",
            "线热源法",
            "地埋管换热测试",
            "钻孔热阻",
        ),
        inputs=(
            Param(
                "readings",
                "Readings after the power was switched on.",
                kind="table",
                fields=(
                    positive("time", "Time since the start.", "h", "τ_j"),
                    temperature("reading", "Mean temperature of the fluid or probe.", "t_j"),
                ),
                min_rows=3,
                max_rows=200,
            ),
            positive("power", "Heating power.", "W", "Q"),
            positive("depth", "Length of the borehole or probe that gives off heat.", "m", "H"),
            positive("radius", "Radius of the borehole or probe.", "mm", "r"),
            temperature("ground_temperature", "Undisturbed temperature of the ground.", "t_0"),
            positive("heat_capacity", "Heat capacity of the ground per volume.", "MJ/(m**3*K)", "C"),
            positive("start_time", "First time to be used; left out, 5·r²/a.", "h", "τ_1", required=False),
        ),
        outputs=(
            Output("conductivity", "Thermal conductivity of the ground.", "W/(m*K)", "k"),
            Output("borehole_resistance", "Resistance from fluid to borehole wall.", "m*K/W", "R_b"),
            Output("slope", "Slope of the temperature over ln τ.", "delta_degC", "m"),
            Output("used_from", "First time used.", "h", "τ_u"),
            Output("used_readings", "Number of readings used.", "1", "n"),
            Output("scatter", "Standard deviation of the readings from the line.", "delta_degC", "s_t"),
            Output("conductivity_error", "Standard error of the conductivity from the scatter.", "W/(m*K)", "s_k"),
            Output("diffusivity", "Thermal diffusivity of the ground.", "m**2/s", "a"),
        ),
        formulas=(
            "t_j = m·ln τ_j + n_0: least squares over the readings with τ_j ≥ τ_1",
            "k = Q/(4·π·H·m), a = k/C, τ_1 = 5·r²/a, repeated until the readings used no longer change",
            "R_b = H/Q·(n_0 − t_0) − (ln(4·a/r²) − 0.5772)/(4·π·k), n_0 for τ in s",
            "s_t = √(Σ(t_j − m·ln τ_j − n_0)²/(n − 2)), s_k = k·s_m/m, s_m = s_t/√(Σ(ln τ_j − mean)²)",
        ),
        assumptions=(
            "The borehole is a long line that gives off heat evenly into uniform ground without flowing water.",
            ("The power is constant; after 5·r²/a the logarithm differs by less than 2.5 % from the exact integral."),
        ),
        limitations=(
            ("Scatter of the readings is not the whole error: changes of power, weather and ground water matter more."),
            "The heat capacity is an estimate and enters the borehole resistance only through a logarithm.",
            "Rules for tests ask for their own least duration.",
        ),
        sources=(LINE,),
        related=(
            "mechanical/H-2101",
            "mechanical/H-1010",
            "mechanical/H-2104",
        ),
        formula=_formula,
    )
)
