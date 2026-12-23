"""mechanical/G-7619 — wind on a bridge superstructure, AASHTO LRFD (2014) 3.8.1 after design example 1 of the FHWA handbook."""

from __future__ import annotations

from math import log

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7619"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_MPH, _KSF, _KLF = 1.609344, 47.88025898, 14.593902937


def _formula(v, ctx):
    height, rough = v["height"], v["friction_length"]
    if height <= rough:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the height must be larger than the friction length. No result is returned.",
            hint="Enter the height of the bridge above low ground or water.",
        )
    reference = 100.0 * _MPH
    speed = v["wind_speed"]
    if height > 30.0 * 0.3048:
        speed = 2.5 * v["friction_velocity"] * v["wind_speed"] / reference * log(height / rough)
    pressure = v["base_pressure"] * (speed / reference) ** 2
    load = pressure * v["exposed_height"] / 1000.0
    least = 0.3 * _KLF
    used = max(load, least)
    if used > load:
        ctx.warn("minimum_load", "The least wind load of 4.38 kN/m (0.3 kip/ft) on girder spans governs.")
    out = {
        "wind_load": used,
        "wind_pressure": pressure,
        "design_wind_speed": speed,
        "calculated_load": load,
        "live_load_wind": 0.1 * _KLF,
    }
    if v["deck_width"] is not None:
        out["vertical_load"] = 0.020 * _KSF * v["deck_width"]
    if v["span"] is not None:
        out["span_force"] = used * v["span"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a bridge superstructure (AASHTO LRFD 2014)",
        version="1.0.0",
        summary="Design wind speed at the height of the bridge, wind pressure on beams and horizontal wind load per metre, with the wind on vehicles and the vertical wind for overturning.",
        keywords=(
            "bridge superstructure wind pressure AASHTO",
            "design wind velocity V_DZ friction length",
            "wind on live load WL 0.1 klf",
            "horizontal wind pressure girder bridge P_D",
            "桥梁 上部结构 风荷载 AASHTO",
            "钢桥 设计风压 P_D 设计风速",
            "桥面 车辆 风荷载 竖向风",
        ),
        inputs=(
            Param("height", "Height of the superstructure above low ground or water.", unit="m", symbol="Z", **_POS),
            Param(
                "exposed_height",
                "Height of the area seen by the wind: barrier, deck and girder.",
                unit="mm",
                symbol="h_exp",
                **_POS,
            ),
            Param(
                "wind_speed",
                "Wind speed at 9.1 m (30 ft) above low ground.",
                unit="km/h",
                symbol="V_30",
                default=160.9344,
                default_reason="Base wind speed of 100 mph.",
                **_POS,
            ),
            Param(
                "friction_velocity",
                "Friction velocity of the terrain.",
                unit="km/h",
                symbol="V_o",
                default=13.1966208,
                default_reason="Open country, 8.20 mph.",
                **_POS,
            ),
            Param(
                "friction_length",
                "Friction length of the terrain.",
                unit="m",
                symbol="Z_o",
                default=0.070104,
                default_reason="Open country, 0.23 ft.",
                **_POS,
            ),
            Param(
                "base_pressure",
                "Base wind pressure at 100 mph.",
                unit="kPa",
                symbol="P_B",
                default=2.394012949,
                default_reason="Beams, 0.050 kip/ft².",
                **_POS,
            ),
            Param(
                "deck_width", "Width of the deck, for the vertical wind.", unit="m", symbol="w", required=False, **_POS
            ),
            Param("span", "Length of bridge whose wind force is wanted.", unit="m", symbol="L", required=False, **_POS),
        ),
        outputs=(
            Output("wind_load", "Horizontal wind load on the superstructure, at least the minimum.", "kN/m", "WS"),
            Output("wind_pressure", "Design wind pressure.", "kPa", "P_D"),
            Output("span_force", "Wind force on the length.", "kN", "F_w"),
            Output("live_load_wind", "Wind on vehicles, 1.83 m (6 ft) above the deck.", "kN/m", "WL"),
            Output("vertical_load", "Vertical wind load for the overturning check.", "kN/m", "WS_v"),
            Output(
                "design_wind_speed", "Design wind speed at the height of the bridge.", "km/h", "V_DZ", intermediate=True
            ),
            Output("calculated_load", "Wind load without the minimum.", "kN/m", "WS_c", intermediate=True),
        ),
        formulas=(
            "Z > 9.14 m: V_DZ = 2.5·V_o·(V_30/V_B)·ln(Z/Z_o), otherwise V_DZ = V_30",
            "V_B = 160.9 km/h (100 mph)",
            "P_D = P_B·(V_DZ/V_B)²",
            "WS = P_D·h_exp ≥ 4.38 kN/m (0.3 kip/ft)",
            "WL = 1.46 kN/m (0.1 kip/ft)",
            "WS_v = 0.958 kPa·w (0.020 kip/ft²)",
        ),
        assumptions=(
            "The wind blows at right angles to the bridge.",
            "The pressure is the same over the exposed height.",
            "The default terrain is open country.",
        ),
        limitations=(
            "Skewed wind and the values of other terrains are not included.",
            "Later editions of AASHTO LRFD use another wind model with 3-second gust speeds.",
            "Load factors are not applied.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("i_girder", "6.3 (pages 21 to 23)", "The example gives 103.0 mph, 0.053 kip/ft² and 0.55 kip/ft."),
        ),
        related=(
            "mechanical/G-7614",
            "mechanical/G-7181",
            "mechanical/G-7613",
        ),
        formula=_formula,
    )
)
