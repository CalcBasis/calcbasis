"""mechanical/Q-4204 — air lift pump: air flow and efficiency."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import AIR_LIFT, SLUG_DRIFT, G, bisect, circle, scope_error

CALC_ID = "mechanical/Q-4204"


def _formula(v, ctx):
    bore = v["diameter"] / 1000.0
    area = circle(v["diameter"])
    water = v["water_flow"] / 3600.0 / area
    length = v["lift"] + v["submergence"]
    if length < 10.0 * bore:
        raise scope_error(CALC_ID, "the riser is shorter than ten diameters.", "Check diameter, lift and submergence.")
    rho = v["water_density"]
    re = rho * water * bore / (v["viscosity"] / 1000.0)
    rough = v["roughness"] / v["diameter"]
    if rough > 0.05:
        raise scope_error(CALC_ID, "the wall is rougher than 5 % of the bore.", "Check the roughness.")
    drag = (64.0 / re if re < 2300.0 else colebrook(re, rough)) * length / bore
    unit = water**2 / (2.0 * G * length)
    ratio = v["submergence"] / length

    def void(air: float) -> float:
        return air / (1.2 * (air + water) + 0.35 * math.sqrt(G * bore))

    def surplus(air: float) -> float:
        """Head at the foot less weight, friction and acceleration, per length of riser."""
        return ratio - 1.0 + void(air) - unit * (drag + 1.0 + (drag + 2.0) * air / water)

    # the surplus is concave in the air flow: climb to its top, then take the smaller of the two air flows
    low, high = 0.0, 100.0
    for _ in range(200):
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if surplus(a) < surplus(b):
            low = a
        else:
            high = b
    top = 0.5 * (low + high)
    if surplus(top) <= 0.0:
        raise scope_error(
            CALC_ID, "no air flow lifts this much water.", "Take a wider riser, more submergence or less water."
        )
    air = bisect(surplus, 0.0, top)
    foot = rho * G * v["submergence"] / 1000.0
    outlet = v["atmospheric_pressure"]
    mean = 3600.0 * air * area
    free = mean * (outlet + 0.5 * foot) / outlet
    useful = rho * G * v["lift"] * v["water_flow"] / 3600.0
    ideal = 1000.0 * outlet * free / 3600.0 * math.log(1.0 + foot / outlet)
    out = {
        "air_flow": free,
        "air_water_ratio": free / v["water_flow"],
        "mean_air_flow": mean,
        "void_fraction": void(air),
        "submergence_ratio": ratio,
        "water_velocity": water,
        "air_pressure": foot,
        "efficiency": useful / ideal,
    }
    if v["compressor_efficiency"] is not None:
        out["compressor_power"] = ideal / v["compressor_efficiency"] / 1000.0
    if foot > outlet:
        ctx.warn(
            "deep_riser", "The air more than doubles its volume on the way up: the mean values are only a rough guide."
        )
    if air > 0.7 * top:
        ctx.warn("near_limit", "The riser is near the most water it can lift: a wider pipe saves air.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air lift pump: air flow and efficiency",
        version="1.0.0",
        summary="Air that an air lift needs to raise a flow of water in a pipe of given diameter from its submergence and lift, with the share of air in the pipe, the pressure of the air, the power and the efficiency.",
        keywords=(
            "air lift pump",
            "airlift",
            "submergence ratio",
            "well pumping",
            "aeration",
            "gas lift",
            "气力提升泵",
            "气提泵",
            "气举",
            "淹没比",
            "空气量",
        ),
        inputs=(
            Param("water_flow", "Water to raise.", unit="m**3/h", symbol="Q_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter", "Inner diameter of the riser.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "lift",
                "Height from the water level to the outlet.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "submergence",
                "Depth of the air inlet below the water level while pumping.",
                unit="m",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roughness",
                "Roughness of the pipe.",
                unit="mm",
                symbol="ε",
                required=False,
                default=0.05,
                default_reason="smooth steel or plastic pipe",
                hard_min=0.0,
            ),
            Param(
                "water_density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the water.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                default=1.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Pressure at the outlet, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressor_efficiency",
                "Isothermal efficiency of the compressor.",
                symbol="η_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("air_flow", "Air at the pressure of the outlet.", "m**3/h", "Q_a"),
            Output("air_water_ratio", "Free air per volume of water.", "1", "r"),
            Output("mean_air_flow", "Air at the mean pressure in the riser.", "m**3/h", "Q_m"),
            Output("void_fraction", "Mean share of air in the riser.", "1", "α"),
            Output("submergence_ratio", "Submergence over the length of the riser.", "1", "x"),
            Output("water_velocity", "Velocity of the water alone in the riser.", "m/s", "v_w"),
            Output(
                "air_pressure",
                "Pressure of the air at the foot, gauge, without the loss of the air pipe.",
                "kPa",
                "p_g",
            ),
            Output("efficiency", "Lifting power over isothermal power of the air.", "1", "η"),
            Output("compressor_power", "Power of the compressor.", "kW", "P"),
        ),
        formulas=(
            "S/L − (1 − α) = v_w²/(2·g·L)·[(K + 1) + (K + 2)·Q_m/Q_w], L = S + H, K = f·L/D",
            "α = j_a/[1.2·(j_a + v_w) + 0.35·√(g·D)], j_a = 4·Q_m/(π·D²)",
            "Q_a = Q_m·(p_a + p_g/2)/p_a, p_g = ρ·g·S",
            "η = ρ·g·H·Q_w/[p_a·Q_a·ln(1 + p_g/p_a)]",
        ),
        assumptions=(
            "Air rises in slugs through the water, as in pipes of a few centimetres to a few decimetres.",
            "Volume and share of the air are taken at the mean pressure of the riser.",
            "The water below the air inlet and the suction pipe add no loss.",
        ),
        limitations=(
            "Solids in the water, foaming liquids and long horizontal runs are not covered.",
            "The mean volume of the air stands for the whole riser; check a real plant with a test.",
            "In wide pipes bubbles do not join to slugs, and the air slips more.",
        ),
        sources=(
            AIR_LIFT,
            SLUG_DRIFT,
        ),
        related=(
            "mechanical/Q-4205",
            "mechanical/F-9202",
            "mechanical/Q-8303",
        ),
        formula=_formula,
    )
)
