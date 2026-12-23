"""mechanical/S-2104 — horizontal separator with two barrels."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    DOUBLE_BARREL,
    DRAG_CORRELATION,
    FLAGAN,
    GAS_DENSITY,
    GAS_FLOW,
    GAS_VISCOSITY,
    LIQUID_DENSITY,
    MECHANICS,
    TWO_BARRELS,
    liquid_heavier,
    positive,
    share,
    terminal_velocity,
)

CALC_ID = "mechanical/S-2104"


def _formula(v, ctx):
    rl, rg = v["liquid_density"], v["gas_density"]
    liquid_heavier(CALC_ID, rl, rg)
    gas, liquid = v["gas_flow"] / 3600.0, v["liquid_flow"] / 3600.0
    fall, _ = terminal_velocity(v["droplet_diameter"] * 1e-6, rl - rg, rg, v["gas_viscosity"] / 1000.0, CALC_ID)
    least = math.sqrt(4.0 * gas / (math.pi * v["length_ratio"] * fall))
    upper = least if v["upper_diameter"] is None else v["upper_diameter"] / 1000.0
    needed = 4.0 * gas / (math.pi * upper * fall)
    length = needed if v["length"] is None else v["length"]
    speed = 4.0 * gas / (math.pi * upper**2)
    hold = 60.0 * v["retention_time"]
    small = math.sqrt(4.0 * liquid * hold / (math.pi * v["filled_share"] * length))
    lower = small if v["lower_diameter"] is None else v["lower_diameter"] / 1000.0
    stay = v["filled_share"] * math.pi * lower**2 / 4.0 * length / liquid
    if needed > length * (1.0 + 1e-9):
        ctx.warn("droplets_escape", "Droplets of this size reach the gas outlet before they fall to the bottom.")
    if stay < hold * (1.0 - 1e-9):
        ctx.warn("short_time", "The lower barrel holds the liquid for less than the retention time.")
    if lower > upper * (1.0 + 1e-9):
        ctx.warn("much_liquid", "The liquid barrel is the wider one; two barrels suit gas with little liquid.")
    return {
        "upper_barrel": 1000.0 * upper,
        "length_needed": needed,
        "barrel_length": length,
        "lower_barrel_needed": 1000.0 * small,
        "lower_barrel": 1000.0 * lower,
        "liquid_time": stay / 60.0,
        "gas_velocity": speed,
        "k_value": speed * math.sqrt(rg / (rl - rg)),
        "settling_velocity": fall,
        "time_ratio": length / needed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal separator with two barrels",
        version="1.0.0",
        summary=(
            "Size of a double-barrel separator: an upper barrel only for the gas, in which droplets settle over "
            "the full diameter, and a lower barrel that holds the liquid. For gas with little liquid."
        ),
        keywords=(
            "double barrel separator",
            "two barrel separator",
            "dual barrel horizontal separator",
            "liquid pot separator",
            "separator with liquid barrel",
            "双筒体分离器",
            "双筒卧式分离器",
            "带集液筒的卧式分离器",
            "集液包 两相分离器",
            "上筒体 下筒体",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            GAS_VISCOSITY,
            LIQUID_DENSITY,
            positive("liquid_flow", "Flow of the liquid.", "m**3/h", "Q_l"),
            positive("droplet_diameter", "Droplets that have to settle in the upper barrel.", "um", "d"),
            positive(
                "retention_time", "Time the liquid stays in the lower barrel, see mechanical/S-1101.", "min", "t_r"
            ),
            share(
                "filled_share",
                "Share of the lower barrel filled with liquid.",
                "x_f",
                required=False,
                default=0.5,
                default_reason="half full",
            ),
            positive(
                "length_ratio",
                "Length over diameter wanted for the upper barrel.",
                "1",
                "x_L",
                required=False,
                default=4.0,
                default_reason="middle of the usual 3 to 5",
            ),
            positive("upper_diameter", "Inside diameter of an upper barrel you have.", "mm", "D_g", required=False),
            positive(
                "length",
                "Settling length you have, between inlet and gas outlet. Both barrels are taken as this long.",
                "m",
                "L_g",
                required=False,
            ),
            positive("lower_diameter", "Inside diameter of a lower barrel you have.", "mm", "D_k", required=False),
        ),
        outputs=(
            Output("upper_barrel", "Inside diameter of the upper barrel, given or needed.", "mm", "D_u"),
            Output("length_needed", "Length over which the droplets just settle.", "m", "L_n"),
            Output("barrel_length", "Settling length used, given or needed.", "m", "L"),
            Output(
                "lower_barrel_needed", "Least inside diameter of the lower barrel for the retention time.", "mm", "D_m"
            ),
            Output("lower_barrel", "Inside diameter of the lower barrel, given or needed.", "mm", "D_l"),
            Output("liquid_time", "Time the liquid stays in the lower barrel.", "min", "t_l"),
            Output("gas_velocity", "Gas velocity in the upper barrel.", "m/s", "v_g"),
            Output("k_value", "Gas velocity as K value, to compare with mechanical/S-1003.", "m/s", "K"),
            Output("settling_velocity", "Falling velocity of the droplet.", "m/s", "w"),
            Output("time_ratio", "Length over the length needed; above 1 the droplets settle.", "1", "S_t"),
        ),
        formulas=(
            "w = √[4·g·d·(ρ_l − ρ_g)/(3·C_D·ρ_g)], C_D as in mechanical/S-1001",
            "D_u = √[4·Q_g/(π·x_L·w)], or D_g",
            "v_g = 4·Q_g/(π·D_u²), K = v_g·√[ρ_g/(ρ_l − ρ_g)]",
            "L_n = v_g·D_u/w = 4·Q_g/(π·D_u·w), S_t = L/L_n",
            "D_m = √[4·Q_l·t_r/(π·x_f·L)]",
            "t_l = x_f·π·D_l²·L/(4·Q_l)",
        ),
        assumptions=(
            ("The gas fills the whole upper barrel, because the liquid drains into the lower one at once."),
            ("Droplets start at the top of the upper barrel and move with the gas while they fall."),
        ),
        limitations=(
            ("The pipes between the barrels, the gas that they return and the heads are not sized."),
            (
                "A half-full single barrel of the same diameter needs the same settling length, but its gas is "
                "twice as fast and passes over open liquid. The gain of the second barrel is the calm liquid, not "
                "a shorter vessel."
            ),
            ("A mesh pad or vanes catch smaller droplets; compare the K value with mechanical/S-1003."),
        ),
        sources=(
            DOUBLE_BARREL,
            TWO_BARRELS,
            MECHANICS,
            DRAG_CORRELATION,
            FLAGAN,
        ),
        related=(
            "mechanical/S-2101",
            "mechanical/S-1101",
            "mechanical/S-1003",
            "mechanical/S-1206",
        ),
        formula=_formula,
    )
)
