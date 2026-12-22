"""mechanical/F-1103 — viscosity of an oil at another temperature (Walther equation)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import KELVIN
from ._oil import positive

CALC_ID = "mechanical/F-1103"
OFFSET = 0.7

D341 = Source(
    title="ASTM D341-20: Viscosity-temperature equations and charts for liquid petroleum or hydrocarbon products "
    "(official preview)",
    publisher="ASTM International",
    license_status="method_cited",
    year=2020,
    section="Equations 1 to 3",
    url="https://cdn.standards.iteh.ai/samples/106293/c908ac8d64bd42de8f4506089905458f/ASTM-D341-20.pdf",
    note="The free preview was read for the equation log log Z = A - B·log T and for Z = ν + 0.7 + exp(-1.47 - 1.84·ν "
    "- 0.51·ν²). The last term is below 0.001 mm²/s from 2 mm²/s upwards and is left out here.",
)
SENSEMORE = Source(
    title="Viscosity temperature calculator",
    publisher="Sensemore",
    license_status="method_cited",
    url="https://sensemore.io/tools/viscosity-temperature-calculator/",
    note="Read for the printed example: an ISO VG 68 oil with 68 mm²/s at 40 °C and 8.6 mm²/s at 100 °C.",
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
        soft_max=150.0,
        range_reason="range of the usual viscosity-temperature chart of ASTM D341; check the unit",
        **kwargs,
    )


def _viscosity(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description,
        unit="mm**2/s",
        symbol=symbol,
        hard_min=0.3,
        hard_min_exclusive=True,
        soft_min=2.0,
        range_reason="below about 2 mm²/s the equation needs a further term that is left out here",
        **kwargs,
    )


def _loglog(viscosity: float) -> float:
    return math.log10(math.log10(viscosity + OFFSET))


def _formula(v, ctx):
    if v["temperature"] is None and v["target_viscosity"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give a temperature, a target viscosity, or both.",
            hint="temperature returns the viscosity there; target_viscosity returns the temperature that belongs to it.",
        )
    x1, x2 = (math.log10(v[k] + KELVIN) for k in ("temperature_1", "temperature_2"))
    w1, w2 = _loglog(v["viscosity_1"]), _loglog(v["viscosity_2"])
    slope = (w1 - w2) / (x2 - x1)
    if slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil would get thicker when it gets warmer. No result is returned.",
            hint="Check that each viscosity belongs to its own temperature.",
        )
    constant = w1 + slope * x1
    out = {"slope": slope, "constant": constant}
    if v["temperature"] is not None:
        nu = 10.0 ** (10.0 ** (constant - slope * math.log10(v["temperature"] + KELVIN))) - OFFSET
        out["viscosity"] = nu
        if nu < 2.0:
            ctx.warn(
                "very_low_viscosity",
                f"At {nu:.3g} mm²/s the equation needs a further term that is left out here; use the result as a "
                "rough value.",
            )
        if v["density"] is not None:
            out["dynamic_viscosity"] = nu * v["density"] / 1000.0
    if v["target_viscosity"] is not None:
        out["temperature_at_target"] = 10.0 ** ((constant - _loglog(v["target_viscosity"])) / slope) - KELVIN
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil viscosity at another temperature (Walther, ASTM D341)",
        version="1.0.0",
        summary=(
            "Kinematic viscosity of a hydraulic or lubricating oil at any temperature from two known points, usually "
            "the values at 40 °C and 100 °C of the data sheet, with the double logarithmic equation of ASTM D341. "
            "Also the temperature at which the oil reaches a given viscosity."
        ),
        keywords=(
            "oil viscosity",
            "viscosity temperature",
            "Walther equation",
            "ASTM D341",
            "kinematic viscosity",
            "ISO VG 46",
            "cold start viscosity",
            "油粘度",
            "粘温特性",
            "运动粘度",
            "粘度与温度",
            "液压油",
        ),
        inputs=(
            _viscosity("viscosity_1", "Kinematic viscosity at the first temperature (often 40 °C).", "ν_1"),
            _temperature("temperature_1", "First temperature.", "T_1"),
            _viscosity("viscosity_2", "Kinematic viscosity at the second temperature (often 100 °C).", "ν_2"),
            _temperature("temperature_2", "Second temperature.", "T_2"),
            _temperature("temperature", "Temperature for which the viscosity is wanted.", "T", required=False),
            _viscosity("target_viscosity", "Viscosity for which the temperature is wanted.", "ν_t", required=False),
            positive(
                "density",
                "Density of the oil at the wanted temperature, for the dynamic viscosity.",
                "kg/m**3",
                "ρ",
                required=False,
            ),
        ),
        checks=(
            Check(
                "two_temperatures",
                "hard",
                "The two known points must have different temperatures.",
                lambda v: abs(v["temperature_1"] - v["temperature_2"]) > 1e-6,
                hint="Take the values at 40 °C and 100 °C from the data sheet.",
            ),
        ),
        outputs=(
            Output("viscosity", "Kinematic viscosity at the wanted temperature.", "mm**2/s", "ν"),
            Output("temperature_at_target", "Temperature at which the oil has the target viscosity.", "degC", "T_t"),
            Output("dynamic_viscosity", "Dynamic viscosity at the wanted temperature.", "mPa*s", "μ"),
            Output("slope", "Slope of the straight line in the chart.", "1", "B"),
            Output("constant", "Constant of the straight line.", "1", "A"),
        ),
        formulas=(
            "B = [lg lg(ν_1 + 0.7) − lg lg(ν_2 + 0.7)]/(lg T_2 − lg T_1), T in kelvin",
            "A = lg lg(ν_1 + 0.7) + B·lg T_1",
            "ν = 10^(10^(A − B·lg T)) − 0.7",
            "T_t = 10^([A − lg lg(ν_t + 0.7)]/B)",
            "μ = ν·ρ",
        ),
        assumptions=("Atmospheric pressure: the viscosity rises with the pressure, which is not counted.",),
        limitations=(
            "For liquid petroleum products. Near the pour point an oil gets stiffer than the straight line says.",
            "The further the wanted temperature lies outside the two known points, the less exact the result.",
        ),
        sources=(D341, SENSEMORE),
        related=("mechanical/F-1403", "mechanical/F-1406", "mechanical/F-7105"),
        formula=_formula,
    )
)
