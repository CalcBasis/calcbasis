"""mechanical/K-1401 — wind pressure on cranes in service and wind force on the hook load (ISO 4302)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AIR, OLD_ISO, iso4302, positive

CALC_ID = "mechanical/K-1401"
TYPES = {"light_wind": (14.0, 125.0, 0.015), "normal": (20.0, 250.0, 0.03), "high_wind": (28.5, 500.0, 0.06)}


def _formula(v, ctx):
    speed, pressure, share = TYPES[v["crane_type"]]
    if v["wind_speed"] is not None:
        speed = v["wind_speed"]
        pressure = AIR * speed**2
    result = {"wind_speed_used": speed, "wind_pressure": pressure}
    mass, area = v["load_mass"], v["load_area"]
    if mass is not None:
        least = share * mass * 10.0
        result["least_force"] = least
    if area is not None:
        real = area * pressure * v["load_coefficient"] / 1000.0
        result["area_force"] = real
        if mass is not None:
            result["load_force"] = max(least, real)
            result["swing_angle"] = math.degrees(math.atan2(max(least, real), mass * 9.80665))
            if real > least * (1.0 + 1e-9):
                ctx.warn("large_load_area", "The load catches more wind than the least force of ISO 4302.")
            result["speed_limit"] = math.sqrt(1000.0 * least / (AIR * area * v["load_coefficient"]))
    elif mass is not None:
        result["load_force"] = least
        result["swing_angle"] = math.degrees(math.atan2(least, mass * 9.80665))
    if area is not None and mass is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: load_area needs load_mass.", hint="Give the mass of the hook load as well."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind on a crane in service and on the hook load",
        version="1.0.0",
        summary="Design wind speed and pressure for a crane in service, the wind force on the hook load, and the wind speed at which a large load catches more wind than the design allows, by ISO 4302.",
        keywords=(
            "crane in-service wind pressure",
            "wind force on hook load",
            "maximum wind speed crane large load",
            "ISO 4302",
            "crane wind speed 20 m/s",
            "起重机工作状态风压",
            "吊重风力",
            "允许工作风速",
        ),
        inputs=(
            Param(
                "crane_type",
                "light_wind: easily secured, works in light wind only. normal: usual crane in the open. high_wind: must go on in strong wind, such as an unloader.",
                kind="choice",
                choices=tuple(TYPES),
                default="normal",
                default_reason="usual crane installed in the open",
            ),
            positive(
                "wind_speed",
                "Other design wind speed, instead of the value for the crane type.",
                "m/s",
                "v_d",
                required=False,
                hard_max=100.0,
            ),
            positive("load_mass", "Mass of the hook load.", "t", "m", required=False),
            positive("load_area", "Area of the load that faces the wind.", "m**2", "A", required=False),
            positive(
                "load_coefficient",
                "Force coefficient of the load.",
                None,
                "C_f",
                required=False,
                default=1.2,
                default_reason="common value for a compact box-shaped load; use up to 2 for a flat panel",
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("wind_pressure", "Wind pressure.", "Pa", "p"),
            Output("wind_speed_used", "Wind speed for these results.", "m/s", "v_s"),
            Output("load_force", "Wind force on the load for the design.", "kN", "f"),
            Output("least_force", "Least wind force on the load by ISO 4302.", "kN", "f_min"),
            Output("area_force", "Wind force from the area of the load.", "kN", "f_A"),
            Output("swing_angle", "Angle of the ropes in a steady wind.", "deg", "θ"),
            Output("speed_limit", "Wind speed at which the area gives the least force.", "m/s", "v_max"),
        ),
        formulas=(
            "p = 125, 250 or 500 Pa at 14, 20 or 28.5 m/s; for another speed p = 0.613·v_s²",
            "f_min = 0.015, 0.03 or 0.06·m·g with g = 10 m/s²",
            "f_A = A·p·C_f, f = max(f_min, f_A)",
            "θ = arctan(f/(m·9.80665))",
            "v_max = √(f_min/(0.613·A·C_f))",
        ),
        assumptions=(
            "The wind is steady and level. ISO 4302 includes an allowance for gusts in its pressures.",
            "With another wind speed the least force keeps the share of the chosen crane type.",
        ),
        limitations=(
            OLD_ISO,
            "The wind speed limit counts the load only. The crane itself, its maker and the site can ask for a lower limit.",
            "Wind out of service follows the wind map of your country. Enter that speed to get its pressure.",
        ),
        sources=(
            iso4302("clauses 2 and 3.1, table 1", "Pressure, design wind speeds and least force on the hook load."),
        ),
        related=("mechanical/K-1402", "mechanical/K-1404", "mechanical/K-7101"),
        formula=_formula,
    )
)
