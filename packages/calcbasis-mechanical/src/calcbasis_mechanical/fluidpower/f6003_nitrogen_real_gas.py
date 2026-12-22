"""mechanical/F-6003 — usable volume of an accumulator with nitrogen as a real gas."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._accumulator import HIGH, LOW
from ._common import MECHANICS
from ._nitrogen import AAU_BWR, M_N2, NASA_NITROGEN, R, gas_entropy, gas_volume
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6003"

KELVIN = 273.15
COLDEST = 150.0


def _volume(pressure: float, temperature: float) -> float:
    found = gas_volume(100.0 * pressure, temperature)
    if found is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {pressure:.0f} bar and {temperature - KELVIN:.0f} °C nitrogen is denser than the gas "
            "equation allows. No result is returned.",
            hint="The equation holds up to 2.5 times the critical density, about 780 kg/m³.",
        )
    return found


def _expand(entropy: float, pressure: float, start: float) -> float:
    """Temperature after an expansion without heat exchange to the pressure."""
    low, high = COLDEST, start
    if gas_entropy(_volume(pressure, low), low) > entropy:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the gas would cool below {COLDEST - KELVIN:.0f} °C, where the gas equation is no longer good. "
            "No result is returned.",
            hint="Take a smaller pressure ratio.",
        )
    for _ in range(100):
        middle = (low + high) / 2.0
        if gas_entropy(_volume(pressure, middle), middle) > entropy:
            high = middle
        else:
            low = middle
    return (low + high) / 2.0


def _formula(v, ctx):
    patm, size = v["atmospheric_pressure"], v["accumulator_volume"]
    p0, p1, p2 = (v[k] + patm for k in ("precharge_pressure", "minimum_pressure", "maximum_pressure"))
    if p2 <= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the maximum pressure must be above the minimum pressure.",
            hint="Check that the two pressures were not swapped.",
        )
    cold, warm = v["precharge_temperature"] + KELVIN, v["gas_temperature"] + KELVIN
    fast = v["discharge"] == "fast"
    m0, m2 = _volume(p0, cold), _volume(p2, warm)
    end = _expand(gas_entropy(m2, warm), p1, warm) if fast else warm
    m1 = _volume(p1, end)
    if m1 > m0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at the minimum pressure the gas needs more than the whole accumulator; it is empty before "
            "that pressure is reached. No result is returned.",
            hint="Lower the precharge pressure or raise the minimum pressure.",
        )
    v1, v2 = size * m1 / m0, size * m2 / m0
    ideal2 = size * p0 / p2 * warm / cold
    ideal1 = ideal2 * (p2 / p1) ** (1.0 / 1.4 if fast else 1.0)
    if end < 200.0:
        ctx.warn("very_cold_gas", "The gas gets colder than -73 °C, below the range checked against tables.")
    if ideal1 > size * (1.0 + 1e-9):
        ctx.warn(
            "ideal_gas_misleads", "By the ideal gas law the accumulator would already be empty at the minimum pressure."
        )
    return {
        "usable_volume": v1 - v2,
        "ideal_usable_volume": ideal1 - ideal2,
        "ratio_to_ideal": (v1 - v2) / (ideal1 - ideal2),
        "gas_volume_low": v1,
        "gas_volume_high": v2,
        "end_temperature": end - KELVIN,
        "gas_mass": size * M_N2 / m0 / 1000.0,
        "gas_density_high": M_N2 / m2,
        "compressibility_precharge": 100.0 * p0 * m0 / (R * cold),
        "compressibility_high": 100.0 * p2 * m2 / (R * warm),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator usable volume with nitrogen as a real gas",
        version="1.0.0",
        summary=(
            "Oil volume a gas-charged accumulator gives between two pressures when nitrogen is treated as a real "
            "gas, for a slow or a fast discharge, with the gas mass, the compressibility factors and how far the "
            "ideal gas law is off at high pressure."
        ),
        keywords=(
            "nitrogen real gas accumulator",
            "compressibility factor nitrogen",
            "Benedict-Webb-Rubin accumulator",
            "high pressure accumulator real gas correction",
            "nitrogen not an ideal gas",
            "氮气 实际气体",
            "氮气压缩因子",
            "蓄能器 实际气体修正",
            "氮气不是理想气体",
            "BWR 方程 蓄能器",
        ),
        inputs=(
            positive("accumulator_volume", "Gas volume of the empty accumulator.", "L", "V_0"),
            positive("precharge_pressure", "Gauge pressure of the nitrogen without oil.", "bar", "p_0"),
            Param(
                "precharge_temperature",
                "Temperature of the gas when the precharge was set.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="usual reference of the precharge",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            LOW,
            HIGH,
            Param(
                "gas_temperature",
                "Temperature of the charged gas after it has settled.",
                unit="degC",
                symbol="T_2",
                required=False,
                default=20.0,
                default_reason="same as the precharge",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            Param(
                "discharge",
                "slow: the gas keeps its temperature; fast: it takes up no heat, within some seconds.",
                kind="choice",
                choices=("slow", "fast"),
                required=False,
                default="fast",
                default_reason="on the safe side, it gives less oil",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("usable_volume", "Oil given between the two pressures, real gas.", "L", "ΔV"),
            Output("ideal_usable_volume", "The same by the ideal gas law.", "L", "ΔV_i"),
            Output("ratio_to_ideal", "Real over ideal usable volume.", "1", "C_g"),
            Output("gas_volume_low", "Gas volume at the minimum pressure.", "L", "V_1"),
            Output("gas_volume_high", "Gas volume at the maximum pressure.", "L", "V_2"),
            Output("end_temperature", "Gas temperature at the end of the discharge.", "degC", "T_1"),
            Output("gas_mass", "Mass of the nitrogen.", "kg", "m"),
            Output("gas_density_high", "Density of the nitrogen at the maximum pressure.", "kg/m**3", "ρ_2"),
            Output("compressibility_precharge", "Compressibility factor at the precharge.", "1", "Z_0"),
            Output("compressibility_high", "Compressibility factor at the maximum pressure.", "1", "Z_2"),
        ),
        formulas=(
            "p = R·T/v + (B_0·R·T − A_0 − C_0/T²)/v² + (b·R·T − a)/v³ + a·α/v⁶ + c·(1 + γ/v²)·exp(−γ/v²)/(v³·T²)",
            "v_0 = v(p_0, T_0), v_2 = v(p_2, T_2)",
            "slow: T_1 = T_2; fast: s(v_1, T_1) = s(v_2, T_2)",
            "s = 2.5·R·ln T + R·ln v − (B_0·R + 2·C_0/T³)/v − b·R/(2·v²) + (c/T³)·(2 − 2·e − γ·e/v²)/γ, e = exp(−γ/v²)",
            "v_1 = v(p_1, T_1), V_1 = V_0·v_1/v_0, V_2 = V_0·v_2/v_0",
            "ΔV = V_1 − V_2, C_g = ΔV/ΔV_i",
            "ΔV_i = V_0·(p_0/p_2)·(T_2/T_0)·[(p_2/p_1)^(1/n) − 1], n = 1 slow, 1.4 fast",
            "m = M·V_0/v_0, ρ_2 = M/v_2, Z = p·v/(R·T)",
        ),
        assumptions=(
            ("The accumulator is charged slowly, so that the gas is at the gas temperature when the discharge begins."),
            ("Pressures are absolute in the gas equation; the oil and the shell do not give way."),
        ),
        limitations=(
            (
                "A real discharge lies between slow and fast. The time constant of the gas is some tens of "
                "seconds and is not part of this calculation."
            ),
            ("The constants fit the NASA tables within 1 % in density up to 400 atm between 200 and 400 K."),
        ),
        sources=(
            AAU_BWR,
            NASA_NITROGEN,
            MECHANICS,
        ),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6102",
            "mechanical/F-6005",
        ),
        formula=_formula,
    )
)
