"""mechanical/F-7005 — change of the oil level in a reservoir."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive
from .f1201_oil_density import HAWE_EXPANSION

CALC_ID = "mechanical/F-7005"


def _formula(v, ctx):
    surface = v["tank_length"] * v["tank_width"] / 1e4  # dm², so that L/dm² = dm
    rods = v["cylinder_count"] * math.pi * v["rod_diameter"] ** 2 / 4.0 * v["stroke"] / 1e6  # L
    warm = v["oil_volume"] * v["expansion_coefficient"] * v["temperature_rise"]
    total = rods + warm + v["accumulator_volume"]
    out = {
        "level_swing": 100.0 * total / surface,
        "volume_swing": total,
        "rod_volume": rods,
        "expansion_volume": warm,
        "rod_level_change": 100.0 * rods / surface,
        "expansion_level_change": 100.0 * warm / surface,
    }
    if v["allowed_swing"] is not None:
        out["surface_needed"] = total / (v["allowed_swing"] / 100.0) / 100.0  # m²
        if out["level_swing"] > v["allowed_swing"]:
            ctx.warn("swing_too_large", "The level moves further than allowed; take a tank with a larger surface.")
    if v["extending_time"] is not None:
        out["breathing_flow"] = 60.0 * rods / v["extending_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reservoir: rise and fall of the oil level",
        version="1.0.0",
        summary=(
            "How far the oil level of a hydraulic tank moves when single-rod cylinders extend, accumulators fill "
            "and the oil warms up, with the air that has to stay free above it and the air the breather must let "
            "through."
        ),
        keywords=(
            "reservoir level change",
            "oil level drops when cylinders extend",
            "tank breather flow",
            "thermal expansion reservoir",
            "headspace tank",
            "油箱液位变化",
            "液位波动",
            "油液热膨胀 油箱余量",
            "空气滤清器呼吸量",
            "液位下降 活塞杆",
        ),
        inputs=(
            positive("tank_length", "Inside length of the tank.", "mm", "l"),
            positive("tank_width", "Inside width of the tank.", "mm", "b"),
            positive("rod_diameter", "Diameter of the piston rods.", "mm", "d"),
            Param("stroke", "Stroke of the cylinders.", unit="mm", symbol="s", hard_min=0.0),
            Param(
                "cylinder_count",
                "Equal cylinders that move together.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "accumulator_volume",
                "Oil that accumulators take from the tank and give back.",
                unit="L",
                symbol="V_S",
                required=False,
                default=0.0,
                default_reason="no accumulator",
                hard_min=0.0,
            ),
            Param("oil_volume", "All the oil of the system.", unit="L", symbol="V", hard_min=0.0),
            Param(
                "temperature_rise",
                "Warming of the oil from the coldest standstill to operation.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=0.0,
            ),
            positive(
                "expansion_coefficient",
                "Volume expansion coefficient of the oil.",
                "1/K",
                "β",
                required=False,
                default=0.0007,
                default_reason="hydraulic oil, the value HAWE gives",
            ),
            positive("allowed_swing", "Change of the level the tank allows.", "mm", "Δh_all", required=False),
            positive(
                "extending_time", "Time of the stroke, to get the air through the breather.", "s", "t", required=False
            ),
        ),
        outputs=(
            Output("level_swing", "Change of the level, everything added up.", "mm", "Δh"),
            Output("volume_swing", "Volume of this change: air space needed above the oil.", "L", "ΔV"),
            Output("rod_volume", "Part from the rods.", "L", "V_R"),
            Output("expansion_volume", "Part from the warming.", "L", "V_T"),
            Output("rod_level_change", "Change of the level from the rods.", "mm", "Δh_R"),
            Output("expansion_level_change", "Change of the level from the warming.", "mm", "Δh_T"),
            Output("surface_needed", "Oil surface that keeps to the allowed change.", "m**2", "A_n"),
            Output("breathing_flow", "Air through the breather during the stroke.", "L/min", "Q_B"),
        ),
        formulas=(
            "V_R = z·π·d²/4·s, V_T = β·V·ΔT",
            "ΔV = V_R + V_T + V_S",
            "Δh = ΔV/(l·b), Δh_R = V_R/(l·b), Δh_T = V_T/(l·b)",
            "A_n = ΔV/Δh_all",
            "Q_B = V_R/t",
        ),
        assumptions=(
            ("The tank has straight walls and is open to the air."),
            (
                "Highest level: rods in, accumulators empty, oil warm. Lowest level: rods out, accumulators full, "
                "oil cold."
            ),
        ),
        limitations=(
            ("Oil that runs back from high pipes at standstill adds to the highest level."),
            ("At the lowest level the suction pipe must still be deep enough to draw no air."),
        ),
        sources=(
            MECHANICS,
            HAWE_EXPANSION,
        ),
        related=(
            "mechanical/F-7002",
            "mechanical/F-7003",
            "mechanical/F-3004",
            "mechanical/F-1201",
        ),
        formula=_formula,
    )
)
