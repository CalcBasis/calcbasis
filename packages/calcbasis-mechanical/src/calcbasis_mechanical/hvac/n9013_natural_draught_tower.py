"""mechanical/N-9013 — draught of a natural draught cooling tower."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ALTITUDE, PRESSURE, air_pressure, humidity_at_wet_bulb, own, saturated_humidity, scope_error

CALC_ID = "mechanical/N-9013"


def _density(t, w, pressure):
    return 1000.0 * pressure * (1.0 + w) / (287.05 * (t + 273.15) * (1.0 + 1.608 * w))


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    inlet, wet = v["inlet_temperature"], v["inlet_wet_bulb"]
    if wet > inlet:
        raise scope_error(
            CALC_ID,
            "the wet bulb temperature of the entering air is above its dry bulb temperature.",
            "Exchange the two readings.",
        )
    humidity_in = humidity_at_wet_bulb(inlet, wet, pressure)
    outlet = v["outlet_temperature"]
    humidity_out = v["outlet_saturation"] * saturated_humidity(outlet, pressure)
    density_in = _density(inlet, humidity_in, pressure)
    density_out = _density(outlet, humidity_out, pressure)
    if density_out >= density_in:
        raise scope_error(
            CALC_ID,
            "the air that leaves is not lighter than the air that enters, so the tower makes no draught.",
            "The air that leaves a tower is warmer and wetter than the air that enters it.",
        )
    draught = (density_in - density_out) * 9.80665 * v["shell_height"]
    mean = 0.5 * (density_in + density_out)
    velocity = math.sqrt(2.0 * draught / (v["loss_coefficient"] * mean))
    volume_flow = v["throat_area"] * velocity
    mass_flow = volume_flow * density_in / (1.0 + humidity_in)
    out = {
        "draught": draught,
        "air_velocity": velocity,
        "volume_flow": volume_flow,
        "mass_flow": mass_flow,
        "inlet_density": density_in,
        "outlet_density": density_out,
        "resistance": v["loss_coefficient"] * mean * velocity**2 / 2.0,
    }
    water = v["water_flow"]
    if water is not None:
        out["water_air_ratio"] = water / mass_flow
    if velocity > 5.0:
        ctx.warn(
            "fast_air",
            "The balance gives an air velocity above 5 m/s through the fill, which is more than these towers "
            "usually run at. Check the loss coefficient and the area it is referred to.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Natural draught cooling tower: the draught the warm moist air makes against the resistance of the tower"
        ),
        version="1.0.0",
        summary=(
            "Air a natural draught cooling tower draws through itself, from the balance of the two things that "
            "set it: the warm moist air inside the shell is lighter than the air outside, which over the height "
            "of the shell makes a draught, and the louvres, the fill, the drift eliminators and the shell itself "
            "resist the flow in proportion to the square of the velocity. Where the two are equal is the flow the "
            "tower runs at."
        ),
        keywords=(
            "natural draught cooling tower",
            "draught of a cooling tower shell",
            "hyperbolic tower air flow",
            "resistance of a tower fill",
            "moist air density difference",
            "自然通风冷却塔",
            "抽力",
            "双曲线冷却塔",
            "塔内阻力",
            "湿空气密度差",
        ),
        inputs=(
            Param(
                "shell_height",
                "Height from the middle of the fill to the top of the shell, which is what makes the draught.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=250.0,
            ),
            Param(
                "throat_area",
                "Area the velocity and the resistance are referred to, usually the area of the fill the air passes through.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50000.0,
            ),
            Param(
                "loss_coefficient",
                "Sum of the loss coefficients of the louvres, the fill, the eliminators and the outlet, referred to that area.",
                unit="1",
                symbol="ξ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "inlet_temperature",
                "Dry bulb temperature of the air that enters at the bottom.",
                unit="degC",
                symbol="t_1",
                hard_min=-40.0,
                hard_max=55.0,
            ),
            Param(
                "inlet_wet_bulb",
                "Wet bulb temperature of that air, which sets how much water it already carries.",
                unit="degC",
                symbol="t_wb1",
                hard_min=-40.0,
                hard_max=50.0,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the air that leaves the top, which the thermal calculation of the fill gives.",
                unit="degC",
                symbol="t_2",
                hard_min=-10.0,
                hard_max=70.0,
            ),
            Param(
                "outlet_saturation",
                "How saturated the air that leaves is, as a share. Air leaving a tower is close to saturated.",
                unit="1",
                symbol="φ_2",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="saturated, which is what the air leaving a tower is taken to be",
            ),
            Param(
                "water_flow",
                "Water the tower circulates, to report the water to air ratio. Leave it out not to report it.",
                unit="kg/s",
                symbol="m_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("draught", "Pressure the difference of density makes over the height of the shell.", "Pa", "Δp"),
            Output("air_velocity", "Velocity of the air through the area the resistance is referred to.", "m/s", "v"),
            Output("volume_flow", "Air the tower draws, by volume at the inlet.", "m**3/s", "V"),
            Output("mass_flow", "Dry air the tower draws.", "kg/s", "m_a"),
            Output("inlet_density", "Density of the moist air that enters.", "kg/m**3", "ρ_1"),
            Output("outlet_density", "Density of the moist air that leaves.", "kg/m**3", "ρ_2"),
            Output("water_air_ratio", "Water over dry air, where the water flow was given.", "1", "λ"),
            Output("resistance", "Resistance of the tower at that velocity, which equals the draught.", "Pa", "Δp_r"),
        ),
        formulas=(
            "ρ = (1 + w)·p/(R·T·(1 + 1.608·w))",
            "Δp = (ρ_1 − ρ_2)·g·H",
            "Δp = ξ·ρ_m·v²/2, with ρ_m the mean of the two densities",
            "v = √(2·Δp/(ξ·ρ_m)), V = A·v, m_a = V·ρ_1/(1 + w_1)",
        ),
        assumptions=(
            (
                "The air inside the shell is at one mean state between the fill and the top, which the two densities "
                "stand for."
            ),
            (
                "The resistance of everything the air passes is held in one coefficient referred to one area, which "
                "is how these towers are measured."
            ),
            "The wind outside is left out, so this is the draught on a still day.",
            (
                "The air that leaves is at the temperature and the saturation that are given, which the thermal "
                "calculation of the fill has to settle."
            ),
        ),
        limitations=(
            (
                "This is a draught balance of our own, not the method of a standard. The loss coefficients have to "
                "come from a test of that fill and that shell."
            ),
            (
                "The thermal calculation and the draught are coupled: the air the tower draws sets how much the water "
                "cools, which sets the outlet air. Working the two out together takes a sweep over this calculation "
                "and mechanical/N-9005."
            ),
            (
                "A tower works on the wind as well as on its own draught, and a strong cross wind can cut the flow. "
                "That is not in this."
            ),
            (
                "The height that counts is from the middle of the fill to the top of the shell. Taking the whole "
                "height of the tower gives a draught that is too large."
            ),
            (
                "The air that leaves a tower carries drops as well as vapour, which make it heavier than saturated "
                "air alone and the draught a little smaller."
            ),
        ),
        sources=(
            own(
                "Draught balance of a natural draught cooling tower",
                "The density difference of moist air over the height of the shell set against the resistance of the tower at the square of the velocity.",
            ),
        ),
        related=(
            "mechanical/N-9003",
            "mechanical/N-9005",
            "mechanical/N-9009",
            "mechanical/N-9010",
        ),
        formula=_formula,
    )
)
