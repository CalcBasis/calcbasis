"""mechanical/F-9309 — heat load of a compressed air aftercooler."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, M_WATER, NPL_HUMIDITY, gauge, vapour_pressure_water
from ._oil import ATMOSPHERE, positive

COOLER_BALANCE = Source(
    title="CalcBasis derivation: heat balance of moist air, with the heat of condensation from the vapour pressure curve",
    license_status="own_derivation",
    note="The heat of condensation follows from the slope of the vapour pressure formula by the equation of Clausius and "
    "Clapeyron for an ideal vapour.",
)
US_ATMOSPHERE = Source(
    title="U.S. Standard Atmosphere, 1976",
    publisher="NOAA, NASA and U.S. Air Force",
    license_status="public_domain",
    year=1976,
    url="https://ntrs.nasa.gov/citations/19770009539",
    note="Read for the ratio of the heat capacities of air, 1.40 exactly, which gives a heat capacity of 7/2·R.",
)

CALC_ID = "mechanical/F-9309"


def _condensation_heat(temperature: float) -> float:
    """Heat of condensation of water in kJ/kg from the slope of the vapour pressure formula."""
    kelvin = temperature + KELVIN
    return GAS_CONSTANT * kelvin**2 / M_WATER * 17.62 * 243.12 / (243.12 + temperature) ** 2 / 1000.0


def _formula(v, ctx):
    patm, pressure = v["atmospheric_pressure"], v["pressure"] + v["atmospheric_pressure"]
    intake, hot, cold = v["intake_temperature"], v["inlet_temperature"], v["outlet_temperature"]
    e_in = v["relative_humidity"] * vapour_pressure_water(intake)
    e_out = vapour_pressure_water(cold)
    if e_in >= patm or e_out >= pressure:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vapour pressure is above the pressure of the air. No result is returned.",
            hint="Check the temperatures and the pressures.",
        )
    if cold >= hot:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the air does not get colder in the cooler. No result is returned.",
            hint="inlet_temperature is that of the hot air from the compressor.",
        )
    # mol of dry air per second; bar to Pa
    moles = v["intake_flow"] / 60.0 * 1e5 * (patm - e_in) / (GAS_CONSTANT * (intake + KELVIN))
    before = e_in / (patm - e_in)
    after = min(e_out / (pressure - e_out), before)
    water = moles * (before - after) * M_WATER  # kg/s
    air = moles * M_AIR
    dry = 3.5 * GAS_CONSTANT * moles * (hot - cold) / 1000.0
    vapour = 4.0 * GAS_CONSTANT * moles * before * (hot - cold) / 1000.0
    wet = water * _condensation_heat(cold)
    heat = dry + vapour + wet
    out = {
        "heat_load": heat,
        "dry_air_heat": dry,
        "vapour_heat": vapour,
        "condensation_heat": wet,
        "condensate": 3600.0 * water,
        "air_mass_flow": air,
    }
    if v["water_temperature_rise"] is not None:
        out["cooling_water_flow"] = 6.0e4 * heat / (4.18 * v["water_temperature_rise"] * 1000.0)
    if v["coolant_temperature"] is not None:
        out["approach"] = cold - v["coolant_temperature"]
        if out["approach"] <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the air cannot leave colder than the coolant comes in. No result is returned.",
                hint="Give a higher outlet temperature or a colder coolant.",
            )
    if water <= 0.0:
        ctx.warn("no_condensate", "The air stays above its dew point, so no water falls out in this cooler.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aftercooler of a compressor: heat load and cooling water",
        version="1.0.0",
        summary=(
            "Heat an aftercooler takes out of the compressed air of a compressor, split into the cooling of the "
            "air and the condensing of its water, with the condensate and the flow of cooling water."
        ),
        keywords=(
            "aftercooler heat load",
            "compressor discharge air cooling",
            "aftercooler cooling water flow",
            "heat of condensation compressed air",
            "compressor aftercooler sizing",
            "后冷却器 热负荷",
            "压缩空气 冷却器 换热量",
            "后冷却器 冷却水量",
            "空压机 冷却器 选型",
            "冷凝潜热 压缩空气",
        ),
        inputs=(
            positive("intake_flow", "Air drawn in, as volume at intake conditions (free air).", "m**3/min", "Q"),
            Param(
                "intake_temperature",
                "Temperature of the intake air.",
                unit="degC",
                symbol="T_0",
                hard_min=-45.0,
                hard_max=100.0,
                soft_max=60.0,
                range_reason="the vapour pressure formula is within 0.6 % from -45 to 60 °C",
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the intake air. Between 0 and 1, or in percent with the unit %.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            gauge("pressure", "Pressure of the air in the cooler.", "p"),
            Param(
                "inlet_temperature",
                "Temperature of the hot air from the compressor.",
                unit="degC",
                symbol="T_1",
                hard_min=-45.0,
                hard_max=400.0,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the air behind the cooler.",
                unit="degC",
                symbol="T_2",
                hard_min=-45.0,
                hard_max=100.0,
                soft_max=60.0,
                range_reason="the vapour pressure formula is within 0.6 % from -45 to 60 °C",
            ),
            Param(
                "coolant_temperature",
                "Temperature of the water or air that cools, at its inlet.",
                unit="degC",
                symbol="T_c",
                required=False,
                hard_min=-60.0,
                hard_max=100.0,
            ),
            positive(
                "water_temperature_rise",
                "Rise of the cooling water temperature you allow.",
                "delta_degC",
                "ΔT_w",
                required=False,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("heat_load", "Heat the cooler takes away.", "kW", "P"),
            Output("dry_air_heat", "Part from the cooling of the dry air.", "kW", "P_a"),
            Output("vapour_heat", "Part from the cooling of the water vapour.", "kW", "P_v"),
            Output("condensation_heat", "Part from the condensing of water.", "kW", "P_c"),
            Output("condensate", "Water that falls out per hour (1 kg is 1 L).", "kg/h", "W"),
            Output("air_mass_flow", "Mass flow of the dry air.", "kg/s", "m_a"),
            Output("cooling_water_flow", "Flow of cooling water.", "L/min", "Q_w"),
            Output("approach", "Air outlet temperature above the coolant.", "delta_degC", "ΔT_c"),
        ),
        formulas=(
            "n_a = Q·(p_atm − φ·e_s(T_0))/(R·T_0), m_a = n_a·M_a",
            "x_1 = φ·e_s(T_0)/(p_atm − φ·e_s(T_0)), x_2 = e_s(T_2)/(p + p_atm − e_s(T_2)), at most x_1",
            "P_a = 7/2·R·n_a·(T_1 − T_2), P_v = 4·R·n_a·x_1·(T_1 − T_2)",
            "W = n_a·M_w·(x_1 − x_2)",
            "r = R·T_2²/M_w·17.62·243.12/(243.12 + t_2)²",
            "P_c = W·r, P = P_a + P_v + P_c",
            "Q_w = P/(ρ_w·c_w·ΔT_w), ρ_w·c_w = 4180 kJ/(m³·K)",
        ),
        assumptions=(
            (
                "The air leaves saturated and all water that condenses does so at the outlet temperature; air and "
                "vapour are ideal gases with the heat capacities 7/2·R and 4·R."
            ),
        ),
        limitations=(
            (
                "The heat of the oil in an oil-injected screw compressor goes into its oil cooler and is not part "
                "of this load."
            ),
            ("At high pressure the heat capacity of air is above that of the ideal gas, by about 1 to 2 % at 10 bar."),
        ),
        sources=(
            COOLER_BALANCE,
            US_ATMOSPHERE,
            NPL_HUMIDITY,
        ),
        related=(
            "mechanical/F-9004",
            "mechanical/F-9306",
            "mechanical/F-9302",
        ),
        formula=_formula,
    )
)
