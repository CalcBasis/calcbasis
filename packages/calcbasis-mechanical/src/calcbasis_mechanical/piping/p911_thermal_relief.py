"""mechanical/P-911 — thermal (hydraulic expansion) relief rate of a blocked-in liquid."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-911"

EXPANSION = Source(
    title="Volume expansion rate of a liquid heated at constant pressure, q = α_v·Φ/(ρ·c_p)",
    license_status="public_domain",
    note="Energy balance on the trapped liquid: dT/dt = Φ/(m·c_p) and dV/dt = α_v·V·dT/dt. API 521 gives the "
    "same relation for hydraulic expansion in US units, gpm = α_v·H/(500·G·c) with H in Btu/h; the factor 500 is "
    "the mass of a US gallon of water times 60 min/h. The API form is quoted from memory and the standard was "
    "not read.",
)


def _formula(v, ctx):
    q = v["cubic_expansion_coefficient"] * v["heat_input"] * 1e3 / (v["density"] * v["specific_heat"] * 1e3)
    out = {
        "relief_rate": q * 3.6e6,
        "heating_rate_per_volume": v["heat_input"] * 1e3 / (v["density"] * v["specific_heat"] * 1e3) * 3600.0,
    }
    if v["liquid_volume"] is not None:
        out["temperature_rise_rate"] = out["heating_rate_per_volume"] / v["liquid_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal relief rate of a blocked-in liquid",
        version="1.0.0",
        summary=(
            "Volume rate at which a liquid-full, blocked-in pipe or vessel must be relieved when it is heated, "
            "for example by the sun, heat tracing or the hot side of an exchanger: q = α_v·Φ/(ρ·c_p). The "
            "result is the relieving rate for a thermal relief valve."
        ),
        keywords=(
            "thermal relief",
            "hydraulic expansion",
            "blocked-in liquid",
            "thermal expansion relief valve",
            "solar heating of pipeline",
            "热膨胀泄放",
            "液体热膨胀",
            "封闭管段",
        ),
        inputs=(
            Param(
                "cubic_expansion_coefficient",
                "Cubic (volumetric) expansion coefficient of the liquid at its temperature: about 0.0002 1/K "
                "for water at 20 °C and 0.0007 at 100 °C, 0.0009 to 0.0014 for light hydrocarbons. No default.",
                unit="1/K",
                symbol="α_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=0.01,
                range_reason="liquids lie below about 0.003 1/K except near the critical point; check the unit.",
            ),
            Param(
                "heat_input",
                "Heat flowing into the trapped liquid: the maximum exchanger duty, the tracing output, or solar "
                "flux times exposed area.",
                unit="kW",
                symbol="Φ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=2000.0,
                range_reason="most liquids lie between 300 and 2000 kg/m³; check the unit.",
            ),
            Param(
                "specific_heat",
                "Specific heat capacity of the liquid: 4.18 kJ/(kg·K) for water, about 2 for hydrocarbons.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=6.0,
                range_reason="liquids lie below about 5 kJ/(kg·K); check the unit.",
            ),
            Param(
                "liquid_volume",
                "Trapped liquid volume. Optional: with it the rate of temperature rise is returned.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("relief_rate", "Volume rate to be relieved.", "l/h", "q"),
            Output("temperature_rise_rate", "Rate of temperature rise of the trapped liquid.", "K/h"),
            Output(
                "heating_rate_per_volume",
                "Temperature rise rate times volume, Φ/(ρ·c_p).",
                "m**3*K/h",
                intermediate=True,
            ),
        ),
        formulas=("q = α_v·Φ/(ρ·c_p)", "dT/dt = Φ/(ρ·c_p·V)"),
        assumptions=(
            "The system is completely full of liquid with no vapour space, and all the heat goes into the liquid.",
            "The expansion of the pipe or vessel itself and the compressibility of the liquid are neglected, "
            "which is conservative.",
        ),
        limitations=(
            "The relief rate is usually very small, so thermal relief valves are normally a standard small "
            "size; calculate only for long lines, large volumes or high heat input.",
            "Does not cover liquids that would boil at the relieving pressure.",
            "Use the property values at the temperature that gives the largest α_v/(ρ·c_p).",
        ),
        sources=(EXPANSION,),
        related=("mechanical/P-903", "mechanical/P-905"),
        formula=_formula,
    )
)
