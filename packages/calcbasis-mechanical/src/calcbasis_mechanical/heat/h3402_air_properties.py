"""mechanical/H-3402 — properties of dry air for heat transfer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._convection import US_ATMOSPHERE, air, need_range

CALC_ID = "mechanical/H-3402"


def _formula(v, ctx):
    need_range(CALC_ID, "the temperature in °C", v["temperature"], -100.0, 150.0)
    if v["pressure"] is not None and v["altitude"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: give pressure or altitude, not both.", hint="Leave one out.")
    p = v["pressure"] if v["pressure"] is not None else 101.325
    if v["altitude"] is not None:
        need_range(CALC_ID, "the altitude in m", v["altitude"], -500.0, 11000.0)
        p *= (1.0 - 0.0065 * v["altitude"] / 288.15) ** 5.25588
    need_range(CALC_ID, "the pressure in kPa", p, 10.0, 1000.0)
    kelvin = v["temperature"] + 273.15
    gas = air(kelvin, p * 1000.0)
    return {
        "air_pressure": p,
        "density": gas["density"],
        "dynamic_viscosity": gas["viscosity"] * 1000.0,
        "kinematic_viscosity": gas["kinematic"] * 1e6,
        "conductivity": gas["conductivity"],
        "specific_heat": gas["specific_heat"],
        "prandtl": gas["prandtl"],
        "diffusivity": gas["conductivity"] / (gas["density"] * gas["specific_heat"]) * 1e6,
        "expansion": 1.0 / kelvin,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Properties of air for heat transfer: conductivity, viscosity and Prandtl number",
        version="1.0.0",
        summary=(
            "Density, viscosity, thermal conductivity, specific heat, Prandtl number, thermal diffusivity and "
            "expansion of dry air at a temperature and pressure or altitude, ready as input for convection "
            "calculations."
        ),
        keywords=(
            "thermal conductivity of air",
            "air viscosity temperature",
            "Prandtl number of air",
            "kinematic viscosity of air",
            "air properties at film temperature",
            "空气导热系数",
            "空气粘度",
            "空气普朗特数",
            "空气物性",
            "空气运动粘度",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the air, for a surface the mean of surface and air.",
                unit="degC",
                symbol="t",
            ),
            positive("pressure", "Absolute pressure.", "kPa", "p", required=False),
            Param(
                "altitude",
                "Geopotential altitude in the standard atmosphere, in place of the pressure.",
                unit="m",
                symbol="H_a",
                required=False,
            ),
        ),
        outputs=(
            Output("air_pressure", "Pressure used.", "kPa", "p_a"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("dynamic_viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
            Output("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            Output("specific_heat", "Specific heat at constant pressure.", "J/(kg*K)", "c"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("diffusivity", "Thermal diffusivity.", "mm**2/s", "α"),
            Output("expansion", "Thermal expansion coefficient.", "1/K", "β"),
        ),
        formulas=(
            "T = t + 273.15, p_a = p, or 101.325·(1 − 0.0065·H_a/288.15)^5.25588, or 101.325 kPa",
            "ρ = p_a/(287.053·T), c = 3.5·287.053",
            "μ = 1.458·10⁻⁶·T^1.5/(T + 110.4)",
            "k = 2.64638·10⁻³·T^1.5/(T + 245.4·10^(−12/T))",
            "ν = μ/ρ, Pr = μ·c/k, α = k/(ρ·c), β = 1/T",
        ),
        assumptions=("Dry air as an ideal gas with the specific heat of the standard atmosphere.",),
        limitations=(
            (
                "From −100 to 150 °C and 10 to 1000 kPa. The real specific heat is 0.4 % higher at 77 °C and 1.6 % "
                "higher at 177 °C."
            ),
            "The pressure of the weather differs from the standard atmosphere by a few per cent.",
            ("Humid air: the density falls slightly; use a calculation for humid air for drying and air conditioning."),
        ),
        sources=(US_ATMOSPHERE,),
        related=(
            "mechanical/V-9016",
            "mechanical/H-3001",
            "mechanical/H-3003",
            "mechanical/H-3201",
        ),
        formula=_formula,
    )
)
