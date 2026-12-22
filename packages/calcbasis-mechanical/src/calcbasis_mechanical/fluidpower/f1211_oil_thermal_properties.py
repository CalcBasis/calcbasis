"""mechanical/F-1211 — specific heat and thermal conductivity of oil."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

NBS_97 = Source(
    title="Thermal Properties of Petroleum Products (Miscellaneous Publication No. 97, 1929)",
    publisher="National Bureau of Standards",
    license_status="public_domain",
    year=1929,
    section="Sections VI and VII, equations 4 and 5",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/MP/nbsmiscellaneouspub97.pdf",
    note="Read for the two equations, their accuracy (5 % for the specific heat, about 10 % for the conductivity), the "
    "range of the oils and the worked figures of an oil of 30° API. The scan drops the density term of the equations; "
    "it was taken from a page that repeats them and confirmed with the worked figures.",
)
WATER_60F = 999.0
"""Density of water at 60 °F, kg/m³, the base of the specific gravity."""

CALC_ID = "mechanical/F-1211"


def _formula(v, ctx):
    gravity = v["density_15"] / WATER_60F
    start, end = v["temperature"], v["end_temperature"]
    fahrenheit = 1.8 * start + 32.0

    def heat(t_f: float) -> float:
        return 4186.8 * (0.388 + 0.00045 * t_f) / gravity**0.5

    conductivity = 0.144228 * 0.813 * (1.0 - 0.0003 * (fahrenheit - 32.0)) / gravity
    if conductivity <= 0.0:
        ctx.warn("outside_range", "The temperature is far outside the range of the equations.")
    out = {
        "specific_heat": heat(fahrenheit),
        "thermal_conductivity": conductivity,
        "volumetric_heat": v["density_15"] * heat(fahrenheit) / 1.0e6,
        "specific_gravity": gravity,
    }
    if v["dynamic_viscosity"] is not None:
        out["prandtl_number"] = 0.001 * v["dynamic_viscosity"] * heat(fahrenheit) / conductivity
    if end is not None:
        mean = heat((fahrenheit + 1.8 * end + 32.0) / 2.0)
        out["mean_specific_heat"] = mean
        out["heat_per_litre"] = v["density_15"] * mean * (end - start) / 1.0e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific heat and thermal conductivity of mineral oil",
        version="1.0.0",
        summary=(
            "Specific heat, heat capacity per litre and thermal conductivity of a mineral oil from its density "
            "and temperature, by the equations of the National Bureau of Standards, with the heat to warm the oil "
            "between two temperatures and the Prandtl number."
        ),
        keywords=(
            "specific heat of hydraulic oil",
            "thermal conductivity of oil",
            "heat capacity of mineral oil",
            "Prandtl number oil",
            "specific heat of oil at temperature",
            "液压油 比热容",
            "油的导热系数",
            "矿物油 比热",
            "油品热物性",
            "普朗特数 油",
        ),
        inputs=(
            positive(
                "density_15",
                "Density of the oil at 15 °C, from the data sheet.",
                "kg/m**3",
                "ρ_15",
                soft_min=750.0,
                soft_max=960.0,
                range_reason="the oils behind the equations had a specific gravity of 0.75 to 0.96",
            ),
            Param(
                "temperature",
                "Temperature of the oil.",
                unit="degC",
                symbol="t",
                hard_min=-100.0,
                hard_max=600.0,
                soft_min=0.0,
                soft_max=204.0,
                range_reason="measured from 0 to about 200 °C (32 to 400 °F)",
            ),
            Param(
                "end_temperature",
                "Second temperature, for the mean value and the heat between the two.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=-100.0,
                hard_max=600.0,
            ),
            positive(
                "dynamic_viscosity",
                "Dynamic viscosity at the temperature, for the Prandtl number.",
                "mPa*s",
                "μ",
                required=False,
            ),
        ),
        outputs=(
            Output("specific_heat", "Specific heat at the temperature.", "J/(kg*K)", "c"),
            Output("thermal_conductivity", "Thermal conductivity at the temperature.", "W/(m*K)", "λ"),
            Output("volumetric_heat", "Heat to warm a litre, measured at 15 °C, by one kelvin.", "kJ/(L*K)", "c_V"),
            Output("specific_gravity", "Density over that of water at 15.6 °C (60 °F).", "1", "s"),
            Output("mean_specific_heat", "Mean specific heat between the two temperatures.", "J/(kg*K)", "c_m"),
            Output("heat_per_litre", "Heat to bring a litre from the first to the second temperature.", "kJ/L", "q"),
            Output("prandtl_number", "Prandtl number.", "1", "Pr"),
        ),
        formulas=(
            "s = ρ_15/999 kg/m³, t_F = 1.8·t + 32",
            "c = 4186.8 J/(kg·K)·(0.388 + 0.00045·t_F)/√s",
            "λ = 0.144228 W/(m·K)·0.813·[1 − 0.0003·(t_F − 32)]/s",
            "c_V = ρ_15·c, Pr = μ·c/λ",
            "c_m = c((t + t_2)/2)",
            "q = ρ_15·c_m·(t_2 − t)",
        ),
        assumptions=(
            ("The oil is a petroleum product without water in it."),
            (
                "The specific heat grows in a straight line with the temperature, so its mean lies at the mean "
                "temperature."
            ),
        ),
        limitations=(
            (
                "The equations hold within about 5 % for the specific heat and 10 % for the conductivity; a data "
                "sheet comes first."
            ),
            ("They do not hold for water glycol, esters or silicone fluids."),
        ),
        sources=(NBS_97,),
        related=(
            "mechanical/F-7105",
            "mechanical/F-7207",
            "mechanical/F-1201",
        ),
        formula=_formula,
    )
)
