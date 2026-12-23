"""mechanical/D-4109 — air volume and power of a dryer fan."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    FAN_WORK,
    PRESSURE,
    ROTARY_DRYER,
    air_pressure,
    one_of,
    positive,
    scope_error,
    volume,
)

CALC_ID = "mechanical/D-4109"

AIR_HEAT, VAPOR_HEAT = 1.006, 1.86  # kJ/(kg·K)


def _formula(v, ctx):
    t, w = v["air_temperature"], v["humidity_ratio"]
    pressure = air_pressure(CALC_ID, v, ctx)
    rise = v["pressure_rise"] / 1000.0  # kPa
    if rise > 0.3 * pressure:
        raise scope_error(
            CALC_ID, "a pressure rise above 30 % of the air pressure is work for a compressor.", "Check its unit."
        )
    if rise > 0.05 * pressure:
        ctx.warn(
            "compression",
            "Above about 5 % of the air pressure the air is compressed noticeably; the power is too high.",
        )
    specific = volume(t, w, pressure)
    if one_of(CALC_ID, v, ("dry_air_flow", "volume_flow")) == "dry_air_flow":
        dry = v["dry_air_flow"]
    else:
        dry = v["volume_flow"] / specific
    flow = dry * specific
    ideal = flow / 3600.0 * rise
    shaft = ideal / v["fan_efficiency"]
    return {
        "volume_flow_result": flow,
        "dry_air_flow_result": dry,
        "ideal_power": ideal,
        "shaft_power": shaft,
        "electric_power": shaft / v["drive_efficiency"],
        "temperature_rise": 3600.0 * shaft / (dry * (AIR_HEAT + VAPOR_HEAT * w)),
        "air_density": (1.0 + w) / specific,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dryer fan: air volume, power and warming of the air",
        version="1.0.0",
        summary=(
            "Volume flow that a blower or an exhaust fan of a dryer moves at the temperature and humidity of its "
            "place, with its power and the warming of the air."
        ),
        keywords=(
            "dryer blower",
            "干燥机引风机",
            "exhaust fan power",
            "induced draft fan",
            "forced draft fan",
            "fan power humid air",
            "干燥风机",
            "引风机功率",
            "鼓风机",
            "风机选型",
            "风量换算",
            "排风机",
        ),
        inputs=(
            positive("dry_air_flow", "Flow of dry air. Give this or the volume flow.", "kg/h", "G", required=False),
            positive("volume_flow", "Volume flow at the fan.", "m**3/h", "Q", required=False),
            Param(
                "air_temperature",
                "Temperature of the air at the fan.",
                unit="degC",
                symbol="t",
                hard_min=-50.0,
                hard_max=500.0,
            ),
            Param(
                "humidity_ratio",
                "Water in the air at the fan, kg per kg of dry air.",
                unit="1",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="dry air",
                hard_min=0.0,
                hard_max=10.0,
            ),
            PRESSURE,
            ALTITUDE,
            positive(
                "pressure_rise",
                "Pressure rise that the fan gives, for ducts, dryer, cyclone and heater together.",
                "Pa",
                "Δp",
            ),
            positive("fan_efficiency", "Efficiency of the fan itself.", "1", "η_f", hard_max=1.0),
            positive(
                "drive_efficiency",
                "Efficiency of the motor and the drive together.",
                "1",
                "η_d",
                required=False,
                default=1.0,
                default_reason="power at the shaft",
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("volume_flow_result", "Volume flow at the fan.", "m**3/h", "Q_1"),
            Output("dry_air_flow_result", "Flow of dry air.", "kg/h", "G_1"),
            Output("ideal_power", "Power without losses.", "kW", "P_0"),
            Output("shaft_power", "Power at the shaft of the fan.", "kW", "P_f"),
            Output("electric_power", "Power that the motor draws.", "kW", "P_e"),
            Output("temperature_rise", "Warming of the air in the fan.", "delta_degC", "Δt_f"),
            Output("air_density", "Density of the humid air.", "kg/m**3", "ρ_a"),
        ),
        formulas=(
            "Q_1 = G_1·v, with the volume v = 0.287042·(t + 273.15)·(1 + 1.607858·W)/p per kg of dry air",
            "P_0 = Q_1/3600·Δp/1000",
            "P_f = P_0/η_f, P_e = P_f/η_d",
            "Δt_f = 3600·P_f/[G_1·(1.006 + 1.86·W)]",
            "ρ_a = (1 + W)/v",
        ),
        assumptions=(
            ("The air is hardly compressed, so its volume stays that at the inlet."),
            ("All losses of the fan stay in the air; those of the motor do not."),
        ),
        limitations=(
            (
                "The same dry air takes more volume at the hot, humid outlet than at the inlet, so an exhaust fan "
                "needs more power than the blower."
            ),
            ("Air that leaks in is not counted; add it with mechanical/D-4110."),
        ),
        sources=(
            FAN_WORK,
            ROTARY_DRYER,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4110",
            "mechanical/D-4201",
            "mechanical/V-9406",
        ),
        formula=_formula,
    )
)
