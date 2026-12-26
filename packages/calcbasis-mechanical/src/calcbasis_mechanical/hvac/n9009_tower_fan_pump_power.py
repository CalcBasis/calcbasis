"""mechanical/N-9009 — fan and pump power of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EGG_TOWER_SIZING

CALC_ID = "mechanical/N-9009"


def _formula(v, ctx):
    temperature = v["air_temperature"] + 273.15
    pressure = v["pressure"] * 1000.0
    dry = 287.055 * temperature / pressure
    vapour = 461.52 * temperature / pressure
    specific = dry + v["humidity"] * vapour
    flow = v["air_flow"] * specific
    fan = v["fan_power_per_volume"] * flow / 1000.0
    head = v["fill_height"] + v["extra_head"]
    pump = v["water_flow"] * 9.80665 * head / v["pump_efficiency"] / 1000.0
    return {
        "air_volume": flow * 3600.0,
        "fan_power": fan,
        "pump_head": head,
        "pump_power": pump,
        "total_power": fan + pump,
        "moist_density": (1.0 + v["humidity"]) / specific,
        "specific_power": (fan + pump) / v["water_flow"],
        "water_volume": v["water_flow"] / 1000.0 * 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fan and pump power of a cooling tower from the air volume and the fill height",
        version="1.0.0",
        summary=(
            "Power of the fan of a cooling tower from the volume of moist air it moves, with one horsepower for "
            "each 8000 actual cubic feet per minute, and power of the circulating pump from the water flow and a "
            "head that follows the fill height, with the total."
        ),
        keywords=(
            "cooling tower fan power",
            "tower pump power",
            "moist air volume flow",
            "pump head of a cooling tower",
            "total power of a tower",
            "冷却塔风机功率",
            "水泵功率",
            "湿空气体积流量",
            "水泵扬程",
            "冷却塔总功率",
        ),
        inputs=(
            Param(
                "air_flow",
                "Mass flow of dry air through the fan.",
                unit="kg/s",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_temperature",
                "Temperature of the air at the fan: the air that leaves for an induced draught tower, the air that enters for a forced draught one.",
                unit="degC",
                symbol="t",
                hard_min=-20.0,
                hard_max=90.0,
            ),
            Param(
                "humidity",
                "Humidity ratio of that air, in kg of water per kg of dry air.",
                unit="1",
                symbol="H_t",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "water_flow",
                "Mass flow of water through the tower.",
                unit="kg/s",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fill_height",
                "Height of the fill, for the head of the pump.",
                unit="m",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "extra_head",
                "Head on top of the fill height, for the distribution, the nozzles and the pipes in the tower. The report finds 10 ft, which is 3.048 m, a good estimate.",
                unit="m",
                symbol="ΔH",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                default=3.048,
                default_reason="the 10 ft the report recommends",
            ),
            Param(
                "pump_efficiency",
                "Efficiency of pump, motor and drive together.",
                symbol="η",
                hard_min=0.1,
                hard_max=1.0,
                default=0.7,
                default_reason="a usual circulating pump with its motor",
            ),
            Param(
                "fan_power_per_volume",
                "Power the fan takes for each m³/s of moist air. 197.5 W is one horsepower for each 8000 actual cubic feet per minute.",
                unit="W/(m**3/s)",
                symbol="p_F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                default=197.5,
                default_reason="one horsepower for each 8000 acfm",
            ),
            Param(
                "pressure",
                "Barometric pressure at the tower, for the volume of the moist air.",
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
            Output("air_volume", "Volume flow of the moist air at the fan.", "m**3/h", "F"),
            Output("fan_power", "Power of the fan.", "kW", "P_F"),
            Output("pump_head", "Head of the pump.", "m", "H_p"),
            Output("pump_power", "Power of the pump.", "kW", "P_p"),
            Output("total_power", "Fan and pump together.", "kW", "P"),
            Output("moist_density", "Density of the moist air at the fan.", "kg/m**3", "ρ_mix"),
            Output("specific_power", "Total power for each kg/s of water.", "kW/(kg/s)", "p_L"),
            Output("water_volume", "Volume flow of the water.", "m**3/h", "V_L"),
        ),
        formulas=(
            "F = G·(v_a + H_t·v_w), v_a = R_a·T/p_b, v_w = R_v·T/p_b",
            "P_F = p_F·F",
            "H_p = Z + ΔH",
            "P_p = L·g·H_p/η",
            "P = P_F + P_p",
        ),
        assumptions=(
            (
                "The volume of the moist air follows the ideal gas law, each part of the mixture at the barometric "
                "pressure, as the report derives it."
            ),
            (
                "The fan takes a power proportional to the volume it moves, which is what the rule of one horsepower "
                "for each 8000 acfm says."
            ),
            (
                "The pump lifts the water to the top of the fill and loses the rest of the head in the distribution "
                "and the nozzles."
            ),
        ),
        limitations=(
            (
                "The two rules are estimates for a whole tower, not a selection. A fan and a pump are chosen from "
                "their curves against the real resistance."
            ),
            (
                "The printed constants of the report, 42.6439 and 26.6525, answer to a pressure of about 108.9 kPa, "
                "not to 101.325 kPa, so its volumes are about 7 % smaller than the ideal gas law at sea level gives. "
                "This calculation uses the barometric pressure you give."
            ),
            (
                "The power of the pump is the power to lift the water inside the tower. The resistance of the pipes "
                "to the plant and of the condensers is not in it."
            ),
            "For a fan chosen from its curve and its efficiency use the fan calculations of the Q group.",
        ),
        sources=(EGG_TOWER_SIZING,),
        related=(
            "mechanical/N-9008",
            "mechanical/N-9006",
            "mechanical/N-9001",
            "mechanical/N-9101",
        ),
        formula=_formula,
    )
)
