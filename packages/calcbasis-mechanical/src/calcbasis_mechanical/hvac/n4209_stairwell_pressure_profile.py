"""mechanical/N-4209 — pressures and height limit of a pressurised stair."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, scope_error
from ._smoke import AIR, COEFFICIENT, PRESSURE, column, series

CALC_ID = "mechanical/N-4209"


def _formula(v, ctx):
    stair, wall, bottom = v["stair_gap_area"], v["wall_gap_area"], v["bottom_pressure"]
    least, most = v["least_pressure"], v["largest_pressure"]
    if most <= least:
        raise scope_error(CALC_ID, "the largest pressure is not above the least one.", "Check the two pressures.")
    gradient = column(v["outdoor_temperature"], v["indoor_temperature"], v["atmospheric_pressure"])
    share = 1.0 / (1.0 + (stair / wall) ** 2)
    top = bottom + gradient * share * v["stair_height"]
    if top < 0.0:
        raise scope_error(
            CALC_ID,
            "the pressure at the top would be negative, so smoke could enter there.",
            "Raise the pressure at the bottom.",
        )
    low, high = math.sqrt(bottom), math.sqrt(top)
    if low + high <= 0.0:
        raise scope_error(CALC_ID, "the stair has no pressure.", "Give a pressure at the bottom.")
    profile = (top + low * high + bottom) / (low + high)  # (top^1.5 - bottom^1.5)/(top - bottom), √Pa
    flow = 2.0 / 3.0 * v["floors"] * v["flow_coefficient"] * stair * math.sqrt(2.0 / v["air_density"]) * profile
    if min(top, bottom) < least * (1.0 - 1e-9):
        ctx.warn("pressure_too_low", "The pressure falls below the least value: raise it at the bottom.")
    if max(top, bottom) > most * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", "The pressure rises above the largest value, so doors are hard to open.")
    out = {
        "supply_flow": 3600.0 * flow,
        "top_pressure": top,
        "mean_pressure": 4.0 / 9.0 * profile**2,
        "gradient": gradient,
        "effective_area": series(stair, wall),
    }
    if abs(v["outdoor_temperature"] - v["indoor_temperature"]) > 1e-6:
        out["height_limit"] = (most - least) / (abs(gradient) * share)
        if v["stair_height"] > out["height_limit"] * (1.0 + 1e-9):
            ctx.warn("too_tall", "The stair is taller than one system can serve: divide it or study it in detail.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressurised stair: pressures over the height, supply air and height limit (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Pressures between a pressurised stair and the building at the bottom and at the top with all doors "
            "closed, the air supply they need, and the greatest height at which one system can keep all doors "
            "between the least and the largest pressure."
        ),
        keywords=(
            "stairwell pressurization",
            "stair height limit",
            "pressurization air supply",
            "stack effect stairwell",
            "simple stairwell system",
            "compartmented stair",
            "楼梯间加压",
            "加压楼梯间高度限制",
            "楼梯间压差分布",
            "热压 加压送风",
            "美国方法 楼梯间加压",
        ),
        inputs=(
            Param(
                "stair_height",
                "Height to the top of the highest floor served.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("floors", "Number of floors served.", symbol="N", hard_min=1.0, hard_max=1000.0, whole=True),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_o", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "indoor_temperature",
                "Temperature in the building.",
                unit="degC",
                symbol="t_i",
                hard_min=-40.0,
                hard_max=60.0,
                default=21.0,
                default_reason="usual room temperature",
            ),
            Param(
                "stair_gap_area",
                "Gaps between stair and building on one floor, doors closed.",
                unit="m**2",
                symbol="A_sb",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_gap_area",
                "Gaps between building and outdoors on one floor, for one stair.",
                unit="m**2",
                symbol="A_bo",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bottom_pressure",
                "Pressure in the stair above that in the building at the bottom.",
                unit="Pa",
                symbol="Δp_b",
                hard_min=0.0,
            ),
            Param(
                "least_pressure",
                "Least pressure at a door.",
                unit="Pa",
                symbol="Δp_min",
                hard_min=0.0,
                default=25.0,
                default_reason="handbook, for rooms without sprinklers",
            ),
            Param(
                "largest_pressure",
                "Largest pressure at a door, from mechanical/N-4204.",
                unit="Pa",
                symbol="Δp_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            COEFFICIENT,
            AIR,
            PRESSURE,
        ),
        outputs=(
            Output("supply_flow", "Air supply of the stair.", "m**3/h", "L"),
            Output("top_pressure", "Pressure in the stair above that in the building at the top.", "Pa", "Δp_t"),
            Output("mean_pressure", "Even pressure with the same air flow.", "Pa", "Δp_m"),
            Output("gradient", "Pressure per height from the temperatures.", "Pa/m", "b"),
            Output("height_limit", "Greatest height for one system.", "m", "H_m"),
            Output("effective_area", "Effective area from the stair to the outdoors on one floor.", "m**2", "A_e"),
        ),
        formulas=(
            "b = (g·p_a/R)·(1/T_o − 1/T_i), R = 287 J/(kg·K), T in K",
            "Δp_t = Δp_b + b·H/[1 + (A_sb/A_bo)²]",
            "L = 3600·(2/3)·N·C·A_sb·√(2/ρ)·(Δp_t^(3/2) − Δp_b^(3/2))/(Δp_t − Δp_b)",
            "Δp_m = (4/9)·[(Δp_t^(3/2) − Δp_b^(3/2))/(Δp_t − Δp_b)]²",
            "H_m = [R/(g·p_a)]·(Δp_max − Δp_min)/|1/T_o − 1/T_i|·[1 + (A_sb/A_bo)²]",
            "A_e = A_sb·A_bo/√(A_sb² + A_bo²)",
        ),
        assumptions=(
            "All doors are closed, all floors are alike and no air passes through the floors.",
            "The stair is taken as warm as the building, which is on the safe side.",
            "Friction in the stair and wind are left out.",
        ),
        limitations=(
            "With doors open the pressure falls and the air speed in the door decides: see mechanical/N-4113.",
            (
                "Step 5 in section 4.5.1 of the handbook leaves out the number of floors; equation 4.11 and the "
                "example have it."
            ),
            "For the Chinese rules use mechanical/N-4201.",
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-4201",
            "mechanical/N-4204",
            "mechanical/N-4205",
            "mechanical/N-4207",
        ),
        formula=_formula,
    )
)
