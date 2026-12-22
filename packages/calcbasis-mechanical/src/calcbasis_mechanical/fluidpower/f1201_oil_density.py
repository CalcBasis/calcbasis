"""mechanical/F-1201 — density of oil at another temperature and pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN
from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-1201"

TOOLBOX_DENSITY = Source(
    title="Liquids: densities vs. pressure and temperature change",
    publisher="The Engineering ToolBox",
    license_status="method_cited",
    url="https://engineeringtoolbox.com/fluid-density-temperature-pressure-d_309.html",
    note="Read for the equation with both changes, the modulus of 1.5e9 N/m² for oil and the worked example of water "
    "at 100 bar and 20 °C.",
)
HAWE_EXPANSION = Source(
    title="Fluid lexicon: volume increase on temperature rise",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/volume-increase-on-temperature-rise/",
    note="Read for the expansion coefficient of hydraulic oil, 0.7e-3 per kelvin.",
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
        range_reason="hydraulic oil works between about -40 and 100 °C; check the unit",
        **kwargs,
    )


def _formula(v, ctx):
    thermal = 1.0 + v["expansion_coefficient"] * (v["temperature"] - v["reference_temperature"])
    squeezed = 1.0 - v["pressure"] / (10.0 * v["bulk_modulus"])
    if thermal <= 0.0 or squeezed <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the change is too large for the linear relations. No result is returned.",
            hint="Check the expansion coefficient, the bulk modulus and their units.",
        )
    ratio = thermal * squeezed
    out = {
        "density": v["reference_density"] / ratio,
        "volume_ratio": ratio,
        "thermal_change": thermal - 1.0,
        "pressure_change": squeezed - 1.0,
    }
    if v["reference_volume"] is not None:
        out["volume"] = v["reference_volume"] * ratio
        out["volume_change"] = v["reference_volume"] * (ratio - 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Density and volume of hydraulic oil at another temperature and pressure",
        version="1.0.0",
        summary=(
            "Density of a hydraulic oil at its working temperature and pressure from the density of the data sheet, "
            "usually given at 15 °C, with the thermal expansion coefficient and the bulk modulus. For a given oil "
            "volume also the change of the volume, for example in the tank."
        ),
        keywords=(
            "oil density",
            "density temperature",
            "density pressure",
            "thermal expansion of oil",
            "oil volume change",
            "density at 15 °C",
            "油液密度",
            "密度随温度变化",
            "油液热膨胀",
            "体膨胀系数",
            "液压油密度",
        ),
        inputs=(
            positive("reference_density", "Density of the oil on the data sheet.", "kg/m**3", "ρ_0"),
            _temperature(
                "reference_temperature",
                "Temperature of that density.",
                "T_0",
                required=False,
                default=15.0,
                default_reason="data sheets give the density at 15 °C",
            ),
            _temperature("temperature", "Working temperature of the oil.", "T"),
            pressure(
                "pressure",
                "Working pressure above the pressure of the known density.",
                "p",
                required=False,
                default=0.0,
                default_reason="oil at atmospheric pressure, as in the tank",
            ),
            Param(
                "expansion_coefficient",
                "Thermal expansion coefficient of the volume.",
                unit="1/K",
                symbol="β_T",
                required=False,
                default=0.0007,
                default_reason="hydraulic oil, the value HAWE gives",
                hard_min=0.0,
                soft_max=0.002,
                range_reason="mineral oil lies near 0.0007 per kelvin; check the value",
            ),
            positive(
                "bulk_modulus",
                "Isothermal secant bulk modulus of the oil at this pressure.",
                "MPa",
                "K",
                required=False,
                default=1500.0,
                default_reason="oil, the value the Engineering ToolBox gives; mechanical/F-1202 gives a closer one",
            ),
            positive("reference_volume", "Oil volume in the known state.", "L", "V_0", required=False),
        ),
        outputs=(
            Output("density", "Density at the working temperature and pressure.", "kg/m**3", "ρ"),
            Output("volume_ratio", "Volume over the volume in the known state.", "1", "r_V"),
            Output("volume", "Volume of the oil at the working state.", "L", "V"),
            Output("volume_change", "Change of the volume; positive when it grows.", "L", "ΔV"),
            Output(
                "thermal_change", "Relative change of the volume by the temperature.", "1", "ε_T", intermediate=True
            ),
            Output("pressure_change", "Relative change of the volume by the pressure.", "1", "ε_p", intermediate=True),
        ),
        formulas=(
            "r_V = [1 + β_T·(T − T_0)]·(1 − p/K)",
            "ρ = ρ_0/r_V",
            "V = V_0·r_V",
            "ΔV = V_0·(r_V − 1)",
        ),
        assumptions=("The oil holds no free air.", "The two changes are linear and act one after the other."),
        limitations=(
            "The expansion coefficient changes somewhat with the oil and the temperature.",
            "Oil shut in between valves cannot expand: its pressure rises instead, see mechanical/P-232.",
        ),
        sources=(TOOLBOX_DENSITY, HAWE_EXPANSION),
        related=("mechanical/F-1202", "mechanical/F-1203", "mechanical/F-1103", "mechanical/P-232"),
        formula=_formula,
    )
)
