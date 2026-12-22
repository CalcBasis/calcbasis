"""mechanical/F-6005 — precharge pressure of an accumulator at another temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6005"
KELVIN = 273.15

TASNER = Source(
    title="Strategic integration of hydraulic accumulators: best practices, 46th International Conference Fluid Power",
    publisher="University of Maribor Press (T. Tašner)",
    license_status="method_cited",
    year=2025,
    section="Equation 2",
    url="https://doi.org/10.18690/um.fs.7.2025.5",
    note="Read for the conversion of a precharge pressure to the filling temperature with the ratio of the absolute "
    "temperatures. Here the ratio is applied to the absolute pressure.",
)
HAWE_PRECHARGE = Source(
    title="Fluid lexicon: accumulator pressure on temperature change",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/accumulator-pressure-on-temperature-change/",
    note="Read for the dependence on the ratio of the temperatures; the page gives no numbers.",
)


def _temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description,
        unit="degC",
        symbol=symbol,
        hard_min=-KELVIN,
        hard_min_exclusive=True,
        soft_min=-40.0,
        soft_max=120.0,
        range_reason="usual limits of the seals and bladders; check the unit",
        **kwargs,
    )


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    ratio = (v["target_temperature"] + KELVIN) / (v["known_temperature"] + KELVIN)
    known = v["precharge_pressure"]
    wanted = (known + patm) * ratio - patm
    if wanted <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the gas pressure would fall below the atmosphere. No result is returned.",
            hint="Check the precharge pressure and the temperatures.",
        )
    return {
        "corrected_precharge": wanted,
        "pressure_change": wanted - known,
        "temperature_factor": ratio,
        "change_per_10_K": 10.0 * (known + patm) / (v["known_temperature"] + KELVIN),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator precharge pressure at another temperature",
        version="1.0.0",
        summary=(
            "Nitrogen precharge of a hydraulic accumulator at a second temperature, from the ratio of the absolute "
            "temperatures at constant volume. Use it to find the filling pressure at 20 °C for a precharge wanted at "
            "the working temperature, or what a precharge becomes when the oil is hot or cold."
        ),
        keywords=(
            "accumulator precharge",
            "precharge pressure",
            "nitrogen",
            "temperature correction",
            "filling pressure",
            "gas pressure",
            "bladder accumulator",
            "蓄能器预充压力",
            "充氮压力",
            "温度修正",
            "氮气",
            "皮囊",
        ),
        inputs=(
            positive("precharge_pressure", "Precharge gauge pressure at the known temperature.", "bar", "p_0"),
            _temperature("known_temperature", "Gas temperature that belongs to this pressure.", "T_0"),
            _temperature("target_temperature", "Gas temperature for which the pressure is wanted.", "T_1"),
            ATMOSPHERE,
        ),
        outputs=(
            Output("corrected_precharge", "Precharge gauge pressure at the second temperature.", "bar", "p_0T"),
            Output("pressure_change", "Change of the pressure.", "bar", "Δp"),
            Output("temperature_factor", "Ratio of the absolute temperatures.", "1", "k_T"),
            Output("change_per_10_K", "Change of the pressure for every 10 °C.", "bar", "Δp_10"),
        ),
        formulas=(
            "k_T = (T_1 + 273.15)/(T_0 + 273.15)",
            "p_0T = (p_0 + p_atm)·k_T − p_atm",
            "Δp = p_0T − p_0",
            "Δp_10 = 10 K·(p_0 + p_atm)/(T_0 + 273.15)",
        ),
        assumptions=("Ideal gas in a constant volume: the accumulator holds no oil.",),
        limitations=(
            "Above about 200 bar nitrogen departs from the ideal gas; use the maker's program there.",
            "Wait until the gas has the temperature of the shell before reading the pressure.",
        ),
        sources=(TASNER, HAWE_PRECHARGE, MECHANICS),
        related=("mechanical/F-6101", "mechanical/F-6102"),
        formula=_formula,
    )
)
