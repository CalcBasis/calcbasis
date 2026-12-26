"""mechanical/N-3405 — two way flow through a large opening."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NIST_CONTAM

CALC_ID = "mechanical/N-3405"


def _formula(v, ctx):
    pressure = v["pressure"] * 1000.0
    warm = pressure / (287.055 * (v["warm_temperature"] + 273.15))
    cool = pressure / (287.055 * (v["cold_temperature"] + 273.15))
    difference = cool - warm
    height, width = v["height"], v["width"]
    if v["warm_temperature"] < v["cold_temperature"]:
        raise CalcError(
            "out_of_scope",
            "mechanical/N-3405: the warm room is cooler than the cool one. Swap the two temperatures.",
            hint="warm_temperature has to be the higher one.",
        )
    if abs(difference) < 1e-9 and abs(v["pressure_difference"]) < 1e-12:
        raise CalcError(
            "out_of_scope",
            "mechanical/N-3405: the rooms are at the same temperature and no pressure acts, so there is no flow to work out.",
            hint="Give a temperature difference or a pressure difference.",
        )
    half = 0.5 * height
    neutral = (
        v["pressure_difference"] / (9.80665 * difference)
        if abs(difference) > 1e-9
        else math.copysign(1e3, v["pressure_difference"])
    )
    factor = 2.0 / 3.0 * width * v["discharge"] * math.sqrt(2.0 * 9.80665 * abs(difference))
    above = abs(half - neutral) ** 1.5
    below = abs(half + neutral) ** 1.5
    if abs(neutral) < half:
        out_warm = factor * math.sqrt(warm) * above
        out_cool = factor * math.sqrt(cool) * below
        two_way = 1.0
    elif neutral >= half:
        out_warm = factor * math.sqrt(warm) * abs(above - below)
        out_cool = 0.0
        two_way = 0.0
    else:
        out_warm = 0.0
        out_cool = factor * math.sqrt(cool) * abs(above - below)
        two_way = 0.0
    if two_way == 0.0:
        ctx.warn("one_way", "The pressure difference is large enough that the air goes one way only.")
    warm_volume = out_warm / warm * 3600.0
    cool_volume = out_cool / cool * 3600.0
    exchange = min(out_warm, out_cool)
    return {
        "neutral_height": neutral,
        "two_way": two_way,
        "warm_to_cold": warm_volume,
        "cold_to_warm": cool_volume,
        "exchange_flow": exchange / warm * 3600.0,
        "net_flow": (out_warm - out_cool) / warm * 3600.0,
        "mass_warm_to_cold": out_warm,
        "mass_cold_to_warm": out_cool,
        "heat_flow": exchange * 1006.0 * (v["warm_temperature"] - v["cold_temperature"]),
        "density_difference": difference,
        "velocity": out_warm / warm / (0.5 * width * height)
        if out_warm > 0.0
        else out_cool / cool / (0.5 * width * height),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two way flow through a large opening: a door between two rooms",
        version="1.0.0",
        summary=(
            "Air that goes each way through a tall opening such as a doorway when the rooms differ in "
            "temperature, with the neutral height, the flow above and below it and the exchange flow, after the "
            "single opening model of CONTAM."
        ),
        keywords=(
            "two way flow doorway",
            "large opening airflow",
            "exchange flow through a door",
            "neutral height of an opening",
            "gravity flow through a doorway",
            "buoyancy driven door flow",
            "大开口双向流",
            "门洞换气",
            "中和面",
            "热压对流换气",
            "开口双向流量",
        ),
        inputs=(
            Param(
                "width",
                "Width of the opening.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "height",
                "Height of the opening.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "warm_temperature",
                "Temperature of the warmer room.",
                unit="degC",
                symbol="t_j",
                hard_min=-40.0,
                hard_max=200.0,
            ),
            Param(
                "cold_temperature",
                "Temperature of the cooler room.",
                unit="degC",
                symbol="t_i",
                hard_min=-60.0,
                hard_max=200.0,
            ),
            Param(
                "pressure_difference",
                "Pressure of the warm room over the cool one at the middle of the opening, from fans or from the wind. Positive drives air from the warm room into the cool one.",
                unit="Pa",
                symbol="ΔP_0",
                hard_min=-500.0,
                hard_max=500.0,
                default=0.0,
                default_reason="no fan and no wind",
            ),
            Param(
                "discharge",
                "Discharge coefficient of the opening.",
                symbol="C_d",
                hard_min=0.1,
                hard_max=1.0,
                soft_min=0.5,
                soft_max=0.78,
                range_reason="0.6 to 0.75 for a plain doorway",
                default=0.65,
                default_reason="a plain doorway",
            ),
            Param(
                "pressure",
                "Barometric pressure at the site, for the densities of the air.",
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
            Output(
                "neutral_height",
                (
                    "Height of the neutral plane over the middle of the opening. Between −H/2 and +H/2 the air goes both "
                    "ways."
                ),
                "m",
                "Y",
            ),
            Output("two_way", "1 when the air goes both ways, 0 when it all goes one way.", "1", "k"),
            Output(
                "warm_to_cold",
                "Air that goes from the warm room to the cool one, as a volume in the warm room.",
                "m**3/h",
                "L_jc",
            ),
            Output(
                "cold_to_warm",
                "Air that goes from the cool room to the warm one, as a volume in the cool room.",
                "m**3/h",
                "L_cj",
            ),
            Output(
                "exchange_flow",
                (
                    "Air that is exchanged: the smaller of the two, which is the whole flow when neither fan nor wind "
                    "acts."
                ),
                "m**3/h",
                "L_x",
            ),
            Output("net_flow", "Net air out of the warm room.", "m**3/h", "L_n"),
            Output("mass_warm_to_cold", "Mass flow from the warm room to the cool one.", "kg/s", "F_jc"),
            Output("mass_cold_to_warm", "Mass flow from the cool room to the warm one.", "kg/s", "F_cj"),
            Output("heat_flow", "Heat the exchange carries out of the warm room, sensible only.", "W", "Q"),
            Output("density_difference", "Density of the cool air less the density of the warm air.", "kg/m**3", "Δρ"),
            Output("velocity", "Mean velocity of the exchange over half of the opening.", "m/s", "v"),
        ),
        formulas=(
            "ρ = p_b/(R·T), Δρ = ρ_i − ρ_j",
            "Y = ΔP_0/(g·Δρ)",
            "G = (2/3)·W·C_d·√(2·g·|Δρ|)",
            "f_a = |H/2 − Y|^1.5, f_b = |H/2 + Y|^1.5",
            "two way: F_a = G·√ρ·f_a one way and F_b = G·√ρ·f_b the other",
            "one way: F = G·√ρ·|f_a − f_b|",
            "no fan and no wind: F = (C_d/3)·W·√(ρ·Δρ·g·H³)",
        ),
        assumptions=(
            (
                "The air in each room is at one temperature over the height of the opening, so the pressure changes "
                "linearly with height on each side."
            ),
            (
                "The flow follows the orifice equation at each height, with one discharge coefficient over the whole "
                "opening."
            ),
            "The density that is carried is the density of the room the air comes from.",
        ),
        limitations=(
            (
                "The model holds for a still opening. A swinging door, a draught through the room or a jet from a "
                "diffuser changes the flow."
            ),
            "It becomes less accurate as the neutral plane moves away from the middle of the opening.",
            (
                "Only the sensible heat of the exchange is reported. For the moisture, work it out from the humidity "
                "of the two rooms."
            ),
            (
                "The vertical temperature profile of each room is taken as uniform; where a room is strongly "
                "stratified, the exchange is larger than this."
            ),
        ),
        sources=(NIST_CONTAM,),
        related=(
            "mechanical/N-3404",
            "mechanical/N-3001",
            "mechanical/N-1205",
            "mechanical/H-3108",
        ),
        formula=_formula,
    )
)
