"""mechanical/F-6002 — adiabatic exponent of nitrogen in an accumulator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._air import KELVIN
from ._nitrogen import AAU_BWR, B0, C0, GAMMA, NASA_NITROGEN, B, C, R, gas_entropy, gas_pressure, gas_volume
from ._oil import ATMOSPHERE

CALC_ID = "mechanical/F-6002"


def _state(volume: float, temperature: float) -> tuple[float, float, float]:
    """Heat capacity at constant volume (kJ/(kmol·K)), ratio c_p/c_v and exponent of p·v^κ = const."""
    u = 1.0 / volume**2
    w = math.exp(-GAMMA * u)
    cube = temperature**3
    cv = 2.5 * R + 6.0 * C0 / (cube * volume) - 3.0 * C / cube * (2.0 - 2.0 * w - GAMMA * u * w) / GAMMA
    by_temperature = (
        R / volume
        + (B0 * R + 2.0 * C0 / cube) * u
        + B * R * u / volume
        - 2.0 * C * u / (volume * cube) * (1.0 + GAMMA * u) * w
    )
    step = 1e-5 * volume
    slope = (gas_pressure(volume + step, temperature) - gas_pressure(volume - step, temperature)) / (2.0 * step)
    ratio = 1.0 - temperature * by_temperature**2 / (slope * cv)
    return cv, ratio, -volume / gas_pressure(volume, temperature) * slope * ratio


def _end_of_isentrope(volume: float, temperature: float, end: float) -> tuple[float, float] | None:
    """Volume and temperature at the end pressure with the entropy of the start."""
    entropy = gas_entropy(volume, temperature)
    low, high = 100.0, 1000.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        v_end = gas_volume(end, middle)
        # too dense for the equation means too cold; otherwise the entropy rises with the temperature
        if v_end is None or gas_entropy(v_end, middle) < entropy:
            low = middle
        else:
            high = middle
    final = 0.5 * (low + high)
    v_end = gas_volume(end, final)
    if v_end is None or abs(gas_entropy(v_end, final) - entropy) > 1e-6 * R:
        return None
    return v_end, final


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    pressure, kelvin = 100.0 * (v["pressure"] + patm), v["gas_temperature"] + KELVIN
    volume = gas_volume(pressure, kelvin)
    if volume is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the gas would be denser than the gas equation allows. No result is returned.",
            hint="Give a lower pressure or a warmer gas.",
        )
    cv, ratio, exponent = _state(volume, kelvin)
    out = {
        "exponent": exponent,
        "heat_capacity_ratio": ratio,
        "heat_capacity_volume": cv,
        "heat_capacity_pressure": cv * ratio,
        "compressibility": pressure * volume / (R * kelvin),
    }
    coldest = kelvin
    if v["end_pressure"] is not None:
        end = 100.0 * (v["end_pressure"] + patm)
        if abs(end / pressure - 1.0) < 1e-6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: both pressures are the same, so there is no change to follow. No result is returned.",
                hint="Give a different end pressure, or leave it out.",
            )
        final = _end_of_isentrope(volume, kelvin, end)
        if final is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the end of this change lies outside the range of the gas equation. No result is returned.",
                hint="Give an end pressure closer to the start.",
            )
        out["mean_exponent"] = math.log(end / pressure) / math.log(volume / final[0])
        out["end_temperature"] = final[1] - KELVIN
        coldest = min(kelvin, final[1])
    if coldest < 200.0:
        ctx.warn("cold_gas", "Below -73 °C the gas equation gives a density up to 7 % too small at high pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Nitrogen in accumulators: adiabatic exponent at pressure and temperature",
        version="1.0.0",
        summary=(
            "Exponent of a fast (adiabatic) change of nitrogen at accumulator pressure, which is well above the "
            "1.4 of the thin gas, and the mean exponent and the end temperature between two pressures, to put "
            "into the simple accumulator formulas."
        ),
        keywords=(
            "adiabatic exponent nitrogen",
            "polytropic exponent accumulator",
            "nitrogen cp cv ratio high pressure",
            "exponent n for nitrogen",
            "isentropic exponent real gas",
            "氮气 绝热指数",
            "多变指数 蓄能器",
            "蓄能器 n 取值",
            "氮气 比热比 高压",
            "绝热指数 压力 温度",
        ),
        inputs=(
            Param(
                "pressure",
                "Gauge pressure of the gas, at the start of the change.",
                unit="bar",
                symbol="p_1",
                hard_min=0.0,
                soft_max=700.0,
                range_reason="common accumulators work below about 700 bar; check the unit",
            ),
            Param(
                "gas_temperature",
                "Temperature of the gas at that pressure.",
                unit="degC",
                symbol="T_1",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-100.0,
                hard_max=200.0,
            ),
            Param(
                "end_pressure",
                "Gauge pressure at the end of the fast change, for the mean exponent.",
                unit="bar",
                symbol="p_2",
                required=False,
                hard_min=0.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("exponent", "Exponent κ of the fast change at this state.", "1", "κ"),
            Output(
                "heat_capacity_ratio",
                "Ratio of the two heat capacities; only for a thin gas the same as κ.",
                "1",
                "γ_c",
            ),
            Output("mean_exponent", "Exponent n that fits the whole change between the two pressures.", "1", "n"),
            Output("end_temperature", "Gas temperature at the end of the fast change.", "degC", "T_2"),
            Output("heat_capacity_volume", "Heat capacity at constant volume.", "J/(mol*K)", "c_v"),
            Output("heat_capacity_pressure", "Heat capacity at constant pressure.", "J/(mol*K)", "c_p"),
            Output("compressibility", "Compressibility factor.", "1", "Z"),
        ),
        formulas=(
            "p(v, T) by the Benedict-Webb-Rubin equation, see mechanical/F-6003",
            "c_v = 5·R/2 + 6·C_0/(T³·v) − 3·c·(2 − 2·w − γ·w/v²)/(γ·T³), w = exp(−γ/v²)",
            "c_p = c_v − T·(∂p/∂T)²/(∂p/∂v)",
            "γ_c = c_p/c_v",
            "κ = −(v/p)·(∂p/∂v)·γ_c",
            "fast change: s(v_2, T_2) = s(v_1, T_1)",
            "n = ln(p_2/p_1)/ln(v_1/v_2)",
        ),
        assumptions=(
            (
                "The heat capacity of the thin gas is 5/2·R at constant volume, right for nitrogen from about "
                "-100 to 200 °C."
            ),
        ),
        limitations=(
            (
                "Against the NASA tables for 300 to 400 K and up to 400 atm the exponent is right within 3 % and "
                "c_v within 4 %."
            ),
            ("A real discharge takes up heat from the shell: over some tens of seconds the exponent falls towards 1."),
            (
                "In the simple formulas the mean exponent fits only between the two pressures it was found for. "
                "mechanical/F-6003 gives the oil volume without an exponent."
            ),
        ),
        sources=(
            AAU_BWR,
            NASA_NITROGEN,
        ),
        related=(
            "mechanical/F-6003",
            "mechanical/F-6101",
            "mechanical/F-6001",
        ),
        formula=_formula,
    )
)
