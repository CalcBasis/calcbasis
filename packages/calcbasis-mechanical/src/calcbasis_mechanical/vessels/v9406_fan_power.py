"""mechanical/V-9406 — air cooler fan power, air temperature rise and the fan laws."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9406"

FAN = Source(
    title="Fan power and fan affinity laws (fluid mechanics; fan engineering handbooks), as used for air-cooled "
    "heat exchangers (API Standard 661)",
    license_status="public_domain_theory",
    note="Air power is volume flow times the pressure rise; shaft power divides it by the fan efficiency and "
    "motor input by the drive and motor efficiency as well. The air warms by Q/(ṁ·c_p). For one fan in one "
    "system, flow varies with speed, pressure with speed squared and power with speed cubed, and pressure and "
    "power in proportion to density. Textbook relations restated from memory; API 661 was not read and its "
    "rules for the design air temperature and fan sizing are not included.",
)


def _formula(v, ctx):
    flow, rise = v["air_volume_flow"], v["pressure_rise"]
    air_power = flow * rise / 1000.0  # kW
    shaft = air_power / v["fan_efficiency"]
    out = {
        "shaft_power": shaft,
        "motor_input_power": shaft / v["drive_efficiency"],
        "air_power": air_power,
        "air_mass_flow": flow * v["air_density"],
    }
    duty, inlet = v["heat_duty"], v["inlet_air_temperature"]
    if duty is not None:
        delta = duty * 1000.0 / (flow * v["air_density"] * v["air_specific_heat"])
        out["air_temperature_rise"] = delta
        if inlet is not None:
            out["outlet_air_temperature"] = inlet + delta
    elif inlet is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the outlet air temperature needs the heat duty.",
            hint="Give heat_duty with inlet_air_temperature.",
        )
    speed = v["speed_ratio"]
    density = v["density_ratio"]
    if speed is not None or density is not None:
        n = 1.0 if speed is None else speed
        r = 1.0 if density is None else density
        out["scaled_volume_flow"] = flow * n
        out["scaled_pressure_rise"] = rise * n * n * r
        out["scaled_shaft_power"] = shaft * n**3 * r
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


def _efficiency(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1", symbol=symbol, hard_min=0.05, hard_max=1.0)


register(
    Calculation(
        id=CALC_ID,
        name="Air cooler fan power, air temperature rise and fan laws",
        version="1.0.0",
        summary=(
            "Air power, fan shaft power and motor input power from the air flow and pressure rise, the "
            "temperature rise of the air for a heat duty, and the effect of a change of fan speed or air "
            "density by the fan laws."
        ),
        keywords=(
            "fan power",
            "air cooler fan",
            "fan laws",
            "affinity laws",
            "air temperature rise",
            "shaft power",
            "风机轴功率",
            "空冷器风机",
            "风机定律",
            "空气温升",
        ),
        inputs=(
            _positive("air_volume_flow", "Air volume flow at the fan.", "m**3/s", "Q_v"),
            _positive("pressure_rise", "Fan pressure rise (total pressure for total efficiency).", "Pa", "Δp"),
            _efficiency("fan_efficiency", "Fan efficiency on the same pressure basis. No default.", "η_f"),
            _efficiency("drive_efficiency", "Combined efficiency of drive and motor. No default.", "η_d"),
            _positive("air_density", "Air density at the fan.", "kg/m**3", "ρ"),
            Param(
                "air_specific_heat",
                "Specific heat of air.",
                unit="J/(kg*K)",
                symbol="c_p",
                default=1006.0,
                default_reason="dry air near ambient temperature",
                hard_min=900.0,
                hard_max=1200.0,
            ),
            _positive("heat_duty", "Heat taken up by the air (optional).", "kW", "Q", required=False),
            Param(
                "inlet_air_temperature",
                "Air temperature at the inlet (optional).",
                unit="degC",
                symbol="T_1",
                required=False,
                hard_min=-60.0,
                hard_max=80.0,
            ),
            Param(
                "speed_ratio",
                "New fan speed over the present speed (optional).",
                unit="1",
                symbol="n",
                required=False,
                hard_min=0.1,
                hard_max=2.0,
            ),
            Param(
                "density_ratio",
                "New air density over the present density (optional).",
                unit="1",
                symbol="r_ρ",
                required=False,
                hard_min=0.5,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("shaft_power", "Power at the fan shaft.", "kW", "P_s"),
            Output("motor_input_power", "Electrical power drawn.", "kW", "P_m"),
            Output("air_temperature_rise", "Temperature rise of the air.", "delta_degC", "ΔT_a"),
            Output("outlet_air_temperature", "Air temperature leaving the bundle.", "degC", "T_2"),
            Output("scaled_volume_flow", "Volume flow at the new speed.", "m**3/s", "Q_v2"),
            Output("scaled_pressure_rise", "Pressure rise at the new speed and density.", "Pa", "Δp_2"),
            Output("scaled_shaft_power", "Shaft power at the new speed and density.", "kW", "P_s2"),
            Output("air_power", "Power given to the air.", "kW", "P_a", intermediate=True),
            Output("air_mass_flow", "Air mass flow.", "kg/s", "ṁ_a", intermediate=True),
        ),
        formulas=(
            "P_a = Q_v·Δp, P_s = P_a/η_f, P_m = P_s/η_d",
            "ΔT_a = Q/(ρ·Q_v·c_p), T_2 = T_1 + ΔT_a",
            "Q_v2 = Q_v·n, Δp_2 = Δp·n²·r_ρ, P_s2 = P_s·n³·r_ρ",
        ),
        assumptions=(
            "Incompressible flow through the fan (pressure rise small beside atmospheric pressure).",
            "Fan laws: same fan and system, efficiency unchanged.",
        ),
        limitations=(
            "The pressure rise must include the bundle, plenum, fan ring and any louvres or steam coil.",
            "Selection of the design air temperature and of the fan itself is not covered.",
        ),
        sources=(FAN,),
        related=("mechanical/V-9401", "mechanical/V-9404", "mechanical/V-9403"),
        formula=_formula,
    )
)
