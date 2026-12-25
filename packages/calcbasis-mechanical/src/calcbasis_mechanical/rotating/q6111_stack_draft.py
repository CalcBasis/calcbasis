"""mechanical/Q-6111 — stack diameter, height and draft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EPA_DUCTS, IDEAL_GAS, KELVIN, M_AIR, R_GAS, G, one_of, scope_error

CALC_ID = "mechanical/Q-6111"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("exit_velocity", "wind_speed", "exit_diameter"))
    flow = v["gas_flow"] / 3600.0
    if given == "exit_diameter":
        size = v["exit_diameter"] / 1000.0
        speed = flow / (math.pi / 4.0 * size**2)
    else:
        speed = v["exit_velocity"] if given == "exit_velocity" else 1.5 * v["wind_speed"]
        size = math.sqrt(4.0 * flow / (math.pi * speed))
    if speed > 60.0:
        raise scope_error(CALC_ID, "the gas would leave faster than 60 m/s.", "Check flow, diameter and their units.")
    if (v["building_height"] is None) != (v["building_width"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the building needs height and width.", hint="Give both or none.")

    def density(molar_mass, t):
        return v["pressure"] * molar_mass / (R_GAS * (t + KELVIN))

    gas = density(v["gas_molar_mass"], v["gas_temperature"])
    draft = G * v["height"] * (density(M_AIR, v["ambient_temperature"]) - gas)
    head = 0.5 * gas * speed**2
    friction = (v["friction_factor"] or 0.0) * v["height"] / size * head
    left = draft - head - friction
    if draft <= 0.0:
        ctx.warn("no_draft", "The gas is not lighter than the outside air, so the stack does not draw.")
    elif left < 0.0:
        ctx.warn("fan_needed", "The draft does not cover the losses of the stack itself: the fan must supply the rest.")
    out = {
        "exit_diameter_used": 1000.0 * size,
        "exit_velocity_used": speed,
        "draft": draft,
        "exit_loss": head,
        "friction_loss": friction,
        "net_draft": left,
        "gas_density": gas,
    }
    if v["building_height"] is not None:
        out["building_rule_height"] = v["building_height"] + 1.5 * min(v["building_height"], v["building_width"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stack diameter, height and draft",
        version="1.0.0",
        summary="Exit diameter of a stack from the gas flow and the exit velocity, its natural draft from the temperatures and the height, the friction in it, the draft left for the fan, and the height that nearby buildings ask for.",
        keywords=(
            "stack draft",
            "chimney draught",
            "stack diameter",
            "good engineering practice stack height",
            "exit velocity",
            "烟囱抽力",
            "自拔力",
            "烟囱直径",
            "烟囱高度",
            "引风机压头",
        ),
        inputs=(
            Param(
                "gas_flow",
                "Volume flow of the gas at the exit temperature.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_velocity",
                "Velocity at the exit. Without it 1.5 times the wind speed is used.",
                unit="m/s",
                symbol="u_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_speed",
                "Largest usual wind speed at the exit.",
                unit="m/s",
                symbol="u_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_diameter",
                "Diameter of an existing stack, in place of the velocity.",
                unit="mm",
                symbol="D_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the stack above its inlet.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_temperature",
                "Mean temperature of the gas in the stack.",
                unit="degC",
                symbol="t_g",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the outside air.",
                unit="degC",
                symbol="t_a",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_molar_mass",
                "Molar mass of the gas.",
                unit="g/mol",
                symbol="M_g",
                required=False,
                default=28.9647,
                default_reason="air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Atmospheric pressure.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor of the stack, for a round stack of constant diameter.",
                symbol="f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "building_height",
                "Height of the building nearby.",
                unit="m",
                symbol="H_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_width",
                "Projected width of the building nearby.",
                unit="m",
                symbol="W_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("exit_diameter_used", "Diameter at the exit.", "mm", "D_e"),
            Output("exit_velocity_used", "Velocity at the exit.", "m/s", "u_e"),
            Output("draft", "Natural draft of the column of gas.", "Pa", "Δp_n"),
            Output("exit_loss", "Velocity pressure lost at the exit.", "Pa", "Δp_e"),
            Output("friction_loss", "Friction in the stack.", "Pa", "Δp_f"),
            Output(
                "net_draft", "Draft left at the inlet of the stack; the fan must supply it when negative.", "Pa", "Δp_r"
            ),
            Output("gas_density", "Density of the gas in the stack.", "kg/m**3", "ρ_g"),
            Output(
                "building_rule_height",
                "Height above ground that keeps the plume out of the wake of the building.",
                "m",
                "H_g",
            ),
        ),
        formulas=(
            "D_e = √[4·Q/(π·u_e)], u_e = 1.5·u_w",
            "Δp_n = g·H·p_a/R·(M_a/T_a − M_g/T_g)",
            "Δp_r = Δp_n − ρ_g/2·u_e²·(1 + f·H/D_e)",
            "H_g = H_b + 1.5·min(H_b, W_b)",
        ),
        assumptions=(
            "The pressure is that of the site over the whole height, and both gases are ideal.",
            "The stack has a constant diameter for the friction.",
            "The outside air is dry and still.",
        ),
        limitations=(
            "The height for the permit follows from dispersion and local law; the building rule is only that of the United States.",
            "Cooling in the stack is not computed: give the mean temperature.",
            "Strength, wind load and vibration of the stack are not covered.",
        ),
        sources=(
            EPA_DUCTS,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-6006",
            "mechanical/Q-6004",
            "mechanical/Q-6104",
        ),
        formula=_formula,
    )
)
