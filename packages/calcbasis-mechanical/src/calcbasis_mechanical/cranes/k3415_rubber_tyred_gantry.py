"""mechanical/K-3415 — rubber tyred gantry crane: corner loads, tyre contact and torque to turn a wheel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3415"


def _mean_distance(a, b):
    """Mean distance of the points of a rectangle from its centre."""
    d = math.hypot(a, b)
    return (d + a * a / (2.0 * b) * math.log((b + d) / a) + b * b / (2.0 * a) * math.log((a + d) / b)) / 6.0


def _formula(v, ctx):
    span, base = v["span"], v["wheel_base"]
    if v["trolley_place"] > span:
        raise CalcError("invalid_value", f"{CALC_ID}: the trolley is outside the span.", hint="Lower trolley_place.")
    frame, moving = v["crane_mass"] * GRAVITY, (v["trolley_mass"] + v["load_mass"]) * GRAVITY
    near = 1.0 - v["trolley_place"] / span
    speedup, wind = v["acceleration"], v["wind_force"] * v["wind_height"]
    corners, loads = [], []
    for share in (near, 1.0 - near):
        load = frame / 2.0 + moving * share
        tilt = (v["crane_mass"] / 2.0 * v["crane_height"] + (moving / GRAVITY) * share * v["trolley_height"]) * speedup
        tilt = (tilt + wind / 2.0) / base
        loads.append(load)
        corners += [load / 2.0 + tilt, load / 2.0 - tilt]
    if min(corners) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a corner lifts off the ground.",
            hint="Lower the acceleration or the wind force.",
        )
    corner = max(corners)
    tyre = corner / v["tyres"]
    print_ = tyre * 1000.0 / v["tyre_pressure"]  # mm²
    length = print_ / v["contact_width"]
    scrub = v["friction"] * tyre * _mean_distance(length / 1000.0, v["contact_width"] / 1000.0)
    roll = v["rolling_resistance"] * tyre * v["pin_distance"]
    torque = v["tyres"] * (scrub + roll)
    out = {
        "side_load": max(loads),
        "corner_load": corner,
        "least_corner": min(corners),
        "tyre_load": tyre,
        "contact_area": print_ / 100.0,
        "contact_length": length,
        "tyre_torque": scrub,
        "corner_torque": torque,
    }
    if v["steering_lever"] is not None:
        out["cylinder_force"] = torque / v["steering_lever"]
    if v["permissible_load"] is not None:
        out["utilization"] = 100.0 * tyre / v["permissible_load"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The load on a tyre is above the permissible load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rubber tyred gantry crane: corners and tyres",
        version="1.0.0",
        summary="Corner loads of a rubber tyred gantry crane from the trolley place, travel acceleration and wind, with the tyre load, the contact area on the ground and the torque to turn the wheels on the spot.",
        keywords=(
            "RTG crane wheel load",
            "rubber tyred gantry tyre contact area",
            "torque to turn RTG wheels 90 degrees",
            "steering cylinder force container gantry crane",
            "轮胎吊 轮压",
            "轮胎式 集装箱 门式起重机 轮胎 载荷",
            "轮胎 原地 转向 力矩",
            "轮胎 接地 面积 场桥",
        ),
        inputs=(
            positive("span", "Distance of the wheels on both sides, across the travel direction.", "m", "S"),
            positive("wheel_base", "Distance of the corners along the travel direction.", "m", "B"),
            positive("crane_mass", "Mass of the crane without trolley, even on all corners.", "t", "m_c"),
            positive("trolley_mass", "Mass of the trolley with spreader.", "t", "m_t"),
            optional_zero("load_mass", "Mass of the load.", "t", "m_Q", "empty spreader"),
            Param(
                "trolley_place",
                "Distance of the trolley from the first side.",
                unit="m",
                symbol="y",
                required=True,
                hard_min=0.0,
            ),
            Param(
                "tyres",
                "Number of tyres at each corner.",
                unit="1",
                symbol="n",
                required=True,
                whole=True,
                hard_min=1,
                hard_max=8,
            ),
            optional_zero(
                "acceleration", "Acceleration or braking of the travel motion.", "m/s**2", "a", "steady travel"
            ),
            optional_zero("crane_height", "Height of the centre of mass of the crane.", "m", "h_c", "steady travel"),
            optional_zero(
                "trolley_height",
                "Height of the trolley. The hanging load pulls there too.",
                "m",
                "h_t",
                "steady travel",
            ),
            optional_zero(
                "wind_force", "Wind force on crane and load along the travel direction.", "kN", "H", "no wind"
            ),
            optional_zero("wind_height", "Height at which this force acts.", "m", "h_w", "no wind"),
            positive("tyre_pressure", "Air pressure in the tyres.", "MPa", "p"),
            positive("contact_width", "Width of the tyre on the ground.", "mm", "b"),
            positive("friction", "Friction between tyre and ground.", None, "μ"),
            optional_zero("rolling_resistance", "Rolling resistance for each unit of load.", None, "f", "left out"),
            optional_zero(
                "pin_distance", "Distance of each tyre from the steering axis.", "m", "c", "tyre right below the axis"
            ),
            positive(
                "steering_lever", "Lever of the steering cylinder about the steering axis.", "m", "r", required=False
            ),
            positive("permissible_load", "Permissible load of one tyre.", "kN", "F_a", required=False),
        ),
        outputs=(
            Output("side_load", "Load on the heavier side.", "kN", "V"),
            Output("corner_load", "Largest corner load.", "kN", "R"),
            Output("least_corner", "Smallest corner load.", "kN", "R_m"),
            Output("tyre_load", "Largest load on one tyre.", "kN", "F"),
            Output("utilization", "Tyre load in percent of the permissible one.", "percent", "η"),
            Output("contact_area", "Area of this tyre on the ground.", "cm**2", "A"),
            Output("contact_length", "Length of this area.", "mm", "s"),
            Output("tyre_torque", "Torque to turn one tyre about its own middle.", "kN*m", "T_1"),
            Output("corner_torque", "Torque to turn the wheels of one corner on the spot.", "kN*m", "T"),
            Output("cylinder_force", "Force of the steering cylinder.", "kN", "F_z"),
        ),
        formulas=(
            "V = m_c·g/2 + (m_t + m_Q)·g·k, k = 1 − y/S or y/S",
            "M = [m_c·h_c/2 + (m_t + m_Q)·k·h_t]·a + H·h_w/2",
            "R = V/2 + M/B, R_m = min(V/2 − M/B), F = R/n",
            "A = F/p, s = A/b",
            "d = √(s² + b²), r_m = [d + s²/(2·b)·ln((b + d)/s) + b²/(2·s)·ln((s + d)/b)]/6",
            "T_1 = μ·F·r_m, T = n·(T_1 + f·F·c), F_z = T/r",
            "η = F/F_a",
        ),
        assumptions=(
            "Each side of the crane carries its loads by itself, as a beam on two corners.",
            "All tyres of a corner carry the same load.",
            "The tyre stands on a rectangle with the air pressure on it. The stiffness of the tyre wall is left out.",
            "When the wheels turn on the spot, each tyre rolls around the steering axis and also turns about its own middle.",
        ),
        limitations=(
            "Uneven ground changes the corner loads of a stiff crane. The page for corner loads on uneven rails shows how much.",
            "A crane that drives while it turns needs less torque. This is the upper value.",
            "Take friction and rolling resistance from tests or from the maker of the tyres.",
            "Stability against overturning and in storm wind needs its own check.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3411",
            "mechanical/K-3307",
            "mechanical/K-6010",
            "mechanical/K-7002",
        ),
        formula=_formula,
    )
)
