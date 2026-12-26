"""mechanical/N-2113 — sol-air temperature and hourly load of a workshop."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50019_LOAD

CALC_ID = "mechanical/N-2113"


def _formula(v, ctx):
    gain = v["absorptivity"] / v["outer_film"]
    hourly = v["outdoor_hourly"] + gain * v["solar_hourly"]
    indoor = v["indoor_temperature"]
    adjacent = v["daily_mean"] + v["internal_rise"]
    out = {"sol_air_hourly": hourly, "adjacent_temperature": adjacent}
    mean = None
    if v["solar_daily"] is not None:
        mean = v["daily_mean"] + gain * v["solar_daily"]
        out["sol_air_daily_mean"] = mean
    element = v["element"]
    if element == "wall_or_roof_hourly":
        driving = v["lagged_sol_air"] if v["lagged_sol_air"] is not None else hourly
        if v["lagged_sol_air"] is None:
            ctx.warn(
                "no_time_lag",
                "No sol-air temperature of the lagged hour was given, so the one of this hour is used and the "
                "storage of the construction is left out.",
            )
    elif element == "wall_or_roof_mean":
        if mean is None:
            raise CalcError(
                "out_of_scope",
                "The daily mean of the solar radiation is needed for a wall or roof worked out as a daily mean.",
                hint="Give solar_daily, or choose the hourly element instead.",
            )
        driving = mean
    elif element == "window":
        driving = v["outdoor_hourly"]
    else:
        driving = adjacent
    out["driving_temperature"] = driving
    out["temperature_difference"] = driving - indoor
    if v["transmittance"] is not None and v["area"] is not None:
        out["cooling_load"] = v["transmittance"] * v["area"] * (driving - indoor)
        out["load_per_area"] = v["transmittance"] * (driving - indoor)
        if driving < indoor:
            ctx.warn(
                "heat_flows_outwards",
                "The outer side is colder than the room in this hour, so the load comes out negative and the "
                "part really loses heat.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Sol-air temperature and hourly cooling load of the envelope of an industrial building (GB 50019 "
            "clauses 8.2.5 to 8.2.9)"
        ),
        version="1.0.0",
        summary=(
            "Sol-air temperature and hourly cooling load of the envelope of an industrial building, after clauses "
            "8.2.5 to 8.2.9 of GB 50019: the sun on the outer surface is turned into a temperature that stands "
            "for air and radiation together, hourly for a light construction and as a daily mean for a heavy one, "
            "and the load follows from the transmittance, the area and the difference to the room."
        ),
        keywords=(
            "sol air temperature",
            "comprehensive outdoor temperature",
            "hourly cooling load of a wall",
            "industrial building cooling load",
            "adjacent room temperature",
            "室外综合温度",
            "逐时冷负荷",
            "围护结构冷负荷",
            "工业厂房空调负荷",
            "邻室温度",
        ),
        inputs=(
            Param(
                "outdoor_hourly",
                "Outdoor air temperature of the hour, from the design day of clause 4.2.10.",
                unit="degC",
                symbol="t_sh",
                hard_min=-20.0,
                hard_max=60.0,
            ),
            Param(
                "daily_mean",
                "Outdoor design daily mean temperature of summer air conditioning.",
                unit="degC",
                symbol="t_wp",
                hard_min=-10.0,
                hard_max=45.0,
            ),
            Param(
                "absorptivity",
                "Absorption coefficient of the outer surface for solar radiation. Light paint is near 0.3, ordinary masonry near 0.7 and a dark roof near 0.9.",
                unit="1",
                symbol="ρ",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "solar_hourly",
                "Total solar radiation on the surface in that hour.",
                unit="W/m**2",
                symbol="J",
                hard_min=0.0,
                hard_max=1500.0,
            ),
            Param(
                "solar_daily",
                "Daily mean of the solar radiation on the surface, for the sol-air temperature as a daily mean. Leave it out not to work that mean out.",
                unit="W/m**2",
                symbol="J_p",
                hard_min=0.0,
                hard_max=1500.0,
                required=False,
            ),
            Param(
                "outer_film",
                "Heat transfer coefficient of the outer surface. Take it from the thermal design code for the surface and the wind of the place.",
                unit="W/(m**2*K)",
                symbol="α_w",
                hard_min=2.0,
                hard_max=100.0,
            ),
            Param(
                "internal_rise",
                "Rise of clause 8.2.5 that the mean temperature of a room next door is above the outdoor daily mean: 0 to 2 K where that room gives off little heat, 3 K under 23 W per m³ and 5 K from 23 to 116 W per m³.",
                unit="K",
                symbol="Δt_1s",
                hard_min=0.0,
                hard_max=15.0,
                default=3.0,
                default_reason="a room that gives off less than 23 W per m³",
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the room that is air conditioned.",
                unit="degC",
                symbol="t_n",
                hard_min=5.0,
                hard_max=40.0,
                default=26.0,
                default_reason="a usual summer design temperature",
            ),
            Param(
                "element",
                "Part of the envelope the load is wanted for. A wall or roof of a light construction follows clause 8.2.6 with the sol-air temperature of the hour, one of a heavy construction follows clause 8.2.7 with the daily mean, a window follows clause 8.2.8 with the air temperature and an inner wall follows clause 8.2.9 with the room next door.",
                kind="choice",
                choices=["wall_or_roof_hourly", "wall_or_roof_mean", "window", "internal_wall"],
                default="wall_or_roof_hourly",
                default_reason="a wall or a roof worked out hour by hour",
            ),
            Param(
                "transmittance",
                "Heat transfer coefficient of that part of the envelope. Leave it and the area out to get the temperatures alone.",
                unit="W/(m**2*K)",
                symbol="K",
                hard_min=0.0,
                hard_max=20.0,
                required=False,
            ),
            Param(
                "area",
                "Area of that part of the envelope.",
                unit="m**2",
                symbol="F",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "lagged_sol_air",
                "Sol-air temperature of the hour that lies earlier by the time lag of the construction, which clause 8.2.6 asks for. Left out, the sol-air temperature of this hour is used.",
                unit="degC",
                symbol="t_w1",
                hard_min=-20.0,
                hard_max=110.0,
                required=False,
            ),
        ),
        outputs=(
            Output("sol_air_hourly", "Sol-air temperature of the hour.", "degC", "t_zs"),
            Output("sol_air_daily_mean", "Sol-air temperature as a daily mean.", "degC", "t_zp"),
            Output("adjacent_temperature", "Mean temperature of the room next door.", "degC", "t_1s"),
            Output(
                "driving_temperature",
                "Temperature on the outer side that drives the load of the chosen part.",
                "degC",
                "t_o",
            ),
            Output("temperature_difference", "Difference that drives the load.", "K", "Δt"),
            Output("cooling_load", "Cooling load of that part of the envelope.", "W", "CL"),
            Output("load_per_area", "Cooling load for each m² of it.", "W/m**2", "q"),
        ),
        formulas=(
            "t_zs = t_sh + ρ·J/α_w",
            "t_zp = t_wp + ρ·J_p/α_w",
            "t_1s = t_wp + Δt_1s",
            "CL = K·F·(t_o − t_n)",
        ),
        assumptions=(
            (
                "The sol-air temperature stands for the air and the solar radiation on the surface together, which is "
                "what clauses 8.2.5 to 8.2.7 do."
            ),
            (
                "The long wave radiation to the sky is left out, which is what the clause does for a wall. A flat "
                "roof really loses a few degrees that way."
            ),
            "The room next door is taken at the mean the clause gives, not worked out from its own balance.",
        ),
        limitations=(
            (
                "This gives the load of one part of the envelope in one hour. The whole load of the room needs every "
                "part and every hour, and the storage of the construction, which clause 8.2.6 holds in the time lag "
                "it asks for."
            ),
            (
                "The time lag of the construction is not worked out here. Take the sol-air temperature of the earlier "
                "hour from the hourly series and hand it in."
            ),
            (
                "Clause 8.2.8 covers the conduction through a window. The solar gain through its glass is a separate "
                "item, for which mechanical/N-2110 or mechanical/N-2104 can be used."
            ),
            (
                "The hourly outdoor temperature of the design day comes from clause 4.2.10, which mechanical/N-1001 "
                "works out."
            ),
        ),
        sources=(GB_50019_LOAD,),
        related=(
            "mechanical/N-1001",
            "mechanical/N-2101",
            "mechanical/N-2110",
            "mechanical/N-2104",
        ),
        formula=_formula,
    )
)
