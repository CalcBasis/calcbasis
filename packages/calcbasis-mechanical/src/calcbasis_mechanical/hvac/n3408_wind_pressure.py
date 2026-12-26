"""mechanical/N-3408 — wind pressure on a wall."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_CONTAM, air_density, missing

CALC_ID = "mechanical/N-3408"


TERRAIN = {"urban": (0.35, 0.40), "suburban": (0.60, 0.28), "airport": (1.00, 0.15)}


def _formula(v, ctx):
    if v["terrain"] == "custom":
        if v["coefficient"] is None or v["wind_exponent"] is None:
            raise missing(
                CALC_ID,
                "a custom terrain needs the coefficient and the exponent.",
                "Give both, or pick one of the three terrains.",
            )
        factor, exponent = v["coefficient"], v["wind_exponent"]
    else:
        factor, exponent = TERRAIN[v["terrain"]]
    density = air_density(v["air_temperature"], v["pressure"])
    site = factor * v["met_wind_speed"]
    wall = site * (v["height"] / v["met_height"]) ** exponent
    modifier = factor**2 * (v["height"] / v["met_height"]) ** (2.0 * exponent)
    dynamic = 0.5 * density * wall**2
    out = {
        "wind_pressure": dynamic * v["pressure_coefficient"],
        "speed_modifier": modifier,
        "wall_speed": wall,
        "site_speed": site,
        "dynamic_pressure": dynamic,
        "station_pressure": 0.5 * density * v["met_wind_speed"] ** 2,
        "density": density,
        "stagnation_pressure": dynamic,
    }
    if v["wind_azimuth"] is not None and v["wall_azimuth"] is not None:
        angle = (v["wind_azimuth"] - v["wall_azimuth"]) % 360.0
        out["relative_angle"] = angle
        if 60.0 < angle < 300.0 and v["pressure_coefficient"] > 0.0:
            ctx.warn(
                "not_windward",
                "The wind does not blow at this wall, yet the coefficient is positive. Read the profile at this angle.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on a wall: terrain, height and pressure coefficient",
        version="1.0.0",
        summary=(
            "Wind pressure on a face of a building from the speed at a weather station: the speed brought to the "
            "height of the wall with the coefficients of the terrain, the dynamic pressure and the pressure with "
            "the coefficient of the wall, with the wind direction relative to that wall."
        ),
        keywords=(
            "wind pressure on a building",
            "wind pressure coefficient",
            "terrain coefficient",
            "wind speed profile",
            "dynamic pressure of wind",
            "relative wind direction",
            "风压",
            "风压系数",
            "地形修正",
            "风速梯度",
            "迎风面风压",
            "相对风向",
        ),
        inputs=(
            Param(
                "met_wind_speed",
                "Wind speed measured at the weather station.",
                unit="m/s",
                symbol="V_met",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "met_height",
                "Height the wind speed is measured at.",
                unit="m",
                symbol="H_met",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=10.0,
                default_reason="the usual height of a weather station",
            ),
            Param(
                "terrain",
                "Terrain around the building, for the coefficient A_o and the exponent a. custom: give both yourself.",
                kind="choice",
                choices=("urban", "suburban", "airport", "custom"),
                default="suburban",
                default_reason="the usual surroundings of a building",
            ),
            Param(
                "coefficient",
                "Terrain coefficient A_o, when the terrain is custom.",
                unit="1",
                symbol="A_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                required=False,
            ),
            Param(
                "wind_exponent",
                "Terrain exponent a, when the terrain is custom.",
                unit="1",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "height",
                "Height of the wall, usually the height of the building.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "pressure_coefficient",
                "Wind pressure coefficient of this wall at this wind direction, f(θ) of the wind pressure profile: about +0.6 on the windward side, −0.3 on the leeward side and on the sides, −0.5 to −0.7 on a flat roof.",
                symbol="C_p",
                hard_min=-2.0,
                hard_max=1.0,
                default=0.6,
                default_reason="a windward wall",
            ),
            Param(
                "wind_azimuth",
                "Direction the wind comes from, clockwise from north.",
                unit="deg",
                symbol="θ_w",
                hard_min=0.0,
                hard_max=360.0,
                required=False,
            ),
            Param(
                "wall_azimuth",
                "Direction the wall faces, clockwise from north.",
                unit="deg",
                symbol="θ_s",
                hard_min=0.0,
                hard_max=360.0,
                required=False,
            ),
            Param(
                "air_temperature",
                "Temperature of the air outdoors, for its density.",
                unit="degC",
                symbol="t_o",
                hard_min=-60.0,
                hard_max=60.0,
                default=20.0,
                default_reason="mild weather",
            ),
            Param(
                "pressure",
                "Barometric pressure at the site.",
                unit="kPa",
                symbol="p_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
                default=101.325,
                default_reason="sea level",
            ),
        ),
        outputs=(
            Output("wind_pressure", "Wind pressure on the wall.", "Pa", "P_w"),
            Output(
                "speed_modifier",
                (
                    "Wind speed modifier: the square of the speed at the wall over the square of the speed at the "
                    "station."
                ),
                "1",
                "C_h",
            ),
            Output("wall_speed", "Wind speed at the height of the wall.", "m/s", "V_H"),
            Output(
                "site_speed", "Wind speed at the height of the station, over the terrain of the building.", "m/s", "V_o"
            ),
            Output("dynamic_pressure", "Dynamic pressure of the wind at the wall.", "Pa", "p_d"),
            Output("station_pressure", "Dynamic pressure at the speed of the station, for comparison.", "Pa", "p_m"),
            Output(
                "relative_angle", "Angle of the wind to the normal of the wall. 0 is straight at the wall.", "deg", "θ"
            ),
            Output("density", "Density of the air outdoors.", "kg/m**3", "ρ"),
            Output("stagnation_pressure", "Pressure on the wall if the coefficient were 1.", "Pa", "P_1"),
        ),
        formulas=(
            "V_o = A_o·V_met, V_H = V_o·(H/H_met)^a",
            "C_h = V_H²/V_met² = A_o²·(H/H_met)^(2·a)",
            "P_w = ½·ρ·V_met²·C_h·f(θ) = ½·ρ·V_H²·C_p",
            "θ = θ_w − θ_s",
        ),
        assumptions=(
            "The wind speed follows a power law of the height over the whole terrain.",
            (
                "The wind pressure coefficient already holds for the direction of the wind: it is the value of the "
                "profile at the relative angle."
            ),
            "The air outdoors behaves as an ideal gas at the barometric pressure.",
        ),
        limitations=(
            (
                "The coefficients of the terrain stand for a whole kind of surroundings. A single tall building "
                "nearby, or an open gap, changes the speed at the wall far more than the choice between two of the "
                "three terrains."
            ),
            (
                "The pressure coefficient is an input. It comes from wind tunnel data or from the tables of the "
                "handbook, and it is the largest uncertainty of the result."
            ),
            (
                "The pressure is a mean over the wall. Corners and edges see larger suctions, which matter for the "
                "structure but not for the air that leaks through."
            ),
            (
                "For the wind load on the structure use the load calculations, not this one: the factors of a load "
                "code are not the same."
            ),
        ),
        sources=(NIST_CONTAM,),
        related=(
            "mechanical/N-3404",
            "mechanical/N-3403",
            "mechanical/N-3001",
            "mechanical/N-3004",
        ),
        formula=_formula,
    )
)
