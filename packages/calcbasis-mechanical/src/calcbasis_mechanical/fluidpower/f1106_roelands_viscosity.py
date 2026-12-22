"""mechanical/F-1106 — viscosity over temperature and pressure (Roelands)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-1106"

ROELANDS_THESIS = Source(
    title="Correlational aspects of the viscosity-temperature-pressure relationship of lubricating oils (thesis, 1966)",
    publisher="Delft University of Technology (C. J. A. Roelands)",
    license_status="method_cited",
    section="Chapter III, equation III-6b and its constants",
    url="https://repository.tudelft.nl/file/File_5775cf04-3b1a-4f24-852d-9a9de93bc9b9",
    note="Read for the temperature part: log(log η₀ + 1.200) = −S₀·log(1 + t/135) + log G₀ with η₀ in cP and t in °C. The "
    "pages with the pressure part could not be read there.",
)
ROELANDS_PRESSURE = Source(
    title="Article in Wind Energy Science 7 (2022), page 1021: lubricant viscosity at high pressure",
    publisher="Copernicus Publications",
    license_status="method_cited",
    url="https://wes.copernicus.org/articles/7/1021/2022/wes-7-1021-2022.xml",
    note="Read for the pressure part: η = η₀·10^(−(1.2 + log η₀)·(1 − (1 + p/2000)^Z)). The page does not state the units; "
    "with η in cP the reference 2000 is in kgf/cm² (196.1 MPa).",
)

OFFSET = 1.2
T_POLE = 135.0  # °C
P_REF = 2000.0 * 0.980665  # bar


def _formula(v, ctx):
    if (v["pressure_index"] is None) == (v["pressure_coefficient"] is None):
        both = v["pressure_index"] is not None
        raise CalcError(
            "invalid_value" if both else "missing_input",
            f"{CALC_ID}: give either pressure_index or pressure_coefficient.",
            hint="Both describe the same property of the oil. The coefficient belongs to the first temperature.",
        )
    h1, h2 = (math.log10(v[k]) + OFFSET for k in ("viscosity_1", "viscosity_2"))
    slope = math.log(h1 / h2) / math.log((T_POLE + v["temperature_2"]) / (T_POLE + v["temperature_1"]))
    if slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil would get thicker when it gets warmer. No result is returned.",
            hint="Check that each viscosity belongs to its own temperature.",
        )
    level = h1 * ((T_POLE + v["temperature_1"]) / (T_POLE + v["temperature"])) ** slope
    index = v["pressure_index"]
    if index is None:
        index = v["pressure_coefficient"] * P_REF / (math.log(10.0) * h1)
    lifted = level * (1.0 + v["pressure"] / P_REF) ** index
    if lifted > 100.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the equation gives a viscosity beyond any fluid here. No result is returned.",
            hint="Check the pressure, the temperature and the pressure data of the oil.",
        )
    return {
        "viscosity": 10.0 ** (lifted - OFFSET),
        "viscosity_without_pressure": 10.0 ** (level - OFFSET),
        "pressure_factor": 10.0 ** (lifted - level),
        "slope_index": slope,
        "pressure_index_used": index,
        "pressure_coefficient_there": math.log(10.0) * level * index / P_REF,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Oil viscosity at temperature and pressure (Roelands equation)",
        version="1.0.0",
        summary=(
            "Dynamic viscosity of an oil at any temperature and pressure together, from its viscosity at two "
            "temperatures and one figure for its thickening under pressure, with the two indices of the Roelands "
            "equation."
        ),
        keywords=(
            "Roelands equation",
            "viscosity at temperature and pressure",
            "pressure-viscosity index",
            "slope index of oil",
            "oil viscosity in a loaded contact",
            "粘度 温度 压力",
            "Roelands 公式",
            "粘温粘压方程",
            "粘压指数",
            "高压粘度",
        ),
        inputs=(
            positive("viscosity_1", "Dynamic viscosity at the first temperature and no pressure.", "mPa*s", "η_1"),
            Param("temperature_1", "First temperature.", unit="degC", symbol="t_1", hard_min=-60.0, hard_max=300.0),
            positive("viscosity_2", "Dynamic viscosity at the second temperature and no pressure.", "mPa*s", "η_2"),
            Param("temperature_2", "Second temperature.", unit="degC", symbol="t_2", hard_min=-60.0, hard_max=300.0),
            Param(
                "temperature",
                "Temperature at which the viscosity is wanted.",
                unit="degC",
                symbol="t",
                hard_min=-60.0,
                hard_max=300.0,
            ),
            Param(
                "pressure",
                "Pressure at which the viscosity is wanted.",
                unit="bar",
                symbol="p",
                hard_min=0.0,
                hard_max=20000.0,
            ),
            positive(
                "pressure_index", "Pressure index Z of the Roelands equation.", "1", "Z", required=False, hard_max=2.0
            ),
            positive(
                "pressure_coefficient",
                "Instead of the index: pressure-viscosity coefficient at low pressure and at the first temperature.",
                "1/bar",
                "α_1",
                required=False,
                hard_max=0.01,
            ),
        ),
        checks=(
            Check(
                "two_temperatures",
                "hard",
                "The two temperatures must differ.",
                lambda v: v["temperature_1"] != v["temperature_2"],
                hint="Take the values at 40 and 100 °C.",
            ),
            Check(
                "viscosity_above_limit",
                "hard",
                "Both viscosities must be above 0.1 mPa·s.",
                lambda v: min(v["viscosity_1"], v["viscosity_2"]) > 0.1,
                hint="Check the unit of the viscosity.",
            ),
        ),
        outputs=(
            Output("viscosity", "Dynamic viscosity at the temperature and pressure.", "mPa*s", "η"),
            Output(
                "viscosity_without_pressure", "Dynamic viscosity at that temperature without pressure.", "mPa*s", "η_0"
            ),
            Output("pressure_factor", "Thickening by the pressure.", "1", "k_p"),
            Output("slope_index", "Slope index of the oil.", "1", "S_0"),
            Output("pressure_index_used", "Pressure index of the oil.", "1", "Z_0"),
            Output(
                "pressure_coefficient_there",
                "Pressure-viscosity coefficient at low pressure and at the temperature.",
                "1/bar",
                "α",
            ),
        ),
        formulas=(
            "H = log₁₀(η/mPa·s) + 1.2",
            "S_0 = ln(H_1/H_2)/ln[(135 + t_2)/(135 + t_1)]",
            "H_0 = H_1·[(135 + t_1)/(135 + t)]^S_0",
            "H_p = H_0·(1 + p/p_r)^Z_0, p_r = 2000 kgf/cm² = 1961.33 bar",
            "η_0 = 10^(H_0 − 1.2), η = 10^(H_p − 1.2), k_p = η/η_0",
            "α = ln 10·H_0·Z_0/p_r",
        ),
        assumptions=(
            ("The pressure index is the same at all temperatures."),
            ("The two given viscosities are dynamic ones at atmospheric pressure: kinematic viscosity times density."),
        ),
        limitations=(
            ("The equation was fitted to mineral oils. For other fluids check it against a measured value."),
            ("At several thousand bar, as in rolling contacts, measured viscosities can leave this curve."),
            ("For the usual pressures of a hydraulic system the simpler law of mechanical/F-1105 is enough."),
        ),
        sources=(
            ROELANDS_THESIS,
            ROELANDS_PRESSURE,
        ),
        related=(
            "mechanical/F-1103",
            "mechanical/F-1105",
            "mechanical/F-1201",
        ),
        formula=_formula,
    )
)
