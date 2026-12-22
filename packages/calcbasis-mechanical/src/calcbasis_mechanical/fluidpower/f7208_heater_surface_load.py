"""mechanical/F-7208 — surface load of a heating element in oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive
from .f7207_oil_heater import PMT_HEATER

CALC_ID = "mechanical/F-7208"


def _formula(v, ctx):
    count, bore = v["element_count"], v["element_diameter"]
    per_length = math.pi * bore / 1000.0  # m² for each m
    surface = per_length * v["heated_length"] / 1000.0 * count
    load, limit = v["heater_power"] / 10.0 / surface, v["allowed_load"]
    out = {
        "surface_load": load,
        "surface": surface,
        "use": load / limit,
        "largest_power": 10.0 * limit * surface,
        "needed_length": 100.0 * v["heater_power"] / (limit * per_length * count),
    }
    if load > limit * (1.0 + 1e-9):
        ctx.warn("oil_can_crack", "The surface load is above the limit: the oil can burn on the element.")
    film, oil = v["film_coefficient"], v["oil_temperature"]
    if (film is None) != (oil is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the surface temperature needs both the film coefficient and the oil temperature.",
            hint="Give film_coefficient and oil_temperature together, or leave both out.",
        )
    if film is not None:
        out["surface_temperature"] = oil + 1.0e4 * load / film
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating element in hydraulic oil: surface load and length",
        version="1.0.0",
        summary=(
            "Power per square centimetre of the surface of a heating rod in a hydraulic tank against the limit "
            "that keeps the oil from burning, with the largest power, the heated length needed and the "
            "temperature of the surface."
        ),
        keywords=(
            "heater surface load in a hydraulic tank",
            "surface load heating element oil",
            "tank heater W/cm2 too high hydraulic oil",
            "oil cracking on heater",
            "heater rod length oil",
            "加热器 表面功率密度",
            "电加热管 表面负荷",
            "液压油加热 结焦",
            "加热管长度",
            "油箱电加热器 瓦特密度",
        ),
        inputs=(
            positive("heater_power", "Power of the whole heater.", "kW", "P"),
            positive("element_diameter", "Outside diameter of the heating rod.", "mm", "d"),
            positive(
                "heated_length", "Heated length of one rod under the oil; both legs of a U-shaped one.", "mm", "l"
            ),
            Param(
                "element_count",
                "Number of rods.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one rod",
                hard_min=1.0,
                whole=True,
            ),
            positive(
                "allowed_load",
                "Largest surface load for the oil.",
                "W/cm**2",
                "q_all",
                required=False,
                default=0.7,
                default_reason="limit Power & Motion gives for hydraulic oil",
            ),
            positive(
                "film_coefficient",
                "Heat transfer coefficient from the rod to the oil.",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            Param(
                "oil_temperature",
                "Temperature of the oil around the rod.",
                unit="degC",
                symbol="T_o",
                required=False,
                hard_min=-60.0,
                hard_max=300.0,
            ),
        ),
        outputs=(
            Output("surface_load", "Power over the heated surface.", "W/cm**2", "q"),
            Output("use", "Surface load over the limit.", "1", "x_q"),
            Output("surface", "Heated surface of all rods.", "m**2", "A"),
            Output("largest_power", "Power that brings these rods to the limit.", "kW", "P_max"),
            Output("needed_length", "Heated length of each rod that keeps to the limit.", "mm", "l_n"),
            Output("surface_temperature", "Temperature of the surface of the rods.", "degC", "T_w"),
        ),
        formulas=(
            "A = z·π·d·l",
            "q = P/A, x_q = q/q_all",
            "P_max = q_all·A",
            "l_n = P/(z·π·d·q_all)",
            "T_w = T_o + q/h",
        ),
        assumptions=(("The power is spread evenly over the heated length, and the rods are always covered by oil."),),
        limitations=(
            (
                "The limit holds for mineral oil that hardly moves. With a pump that circulates the oil the maker "
                "may allow more; for other fluids ask the maker."
            ),
            ("The power itself comes from mechanical/F-7207."),
        ),
        sources=(
            PMT_HEATER,
            MECHANICS,
        ),
        related=(
            "mechanical/F-7207",
            "mechanical/F-7105",
        ),
        formula=_formula,
    )
)
