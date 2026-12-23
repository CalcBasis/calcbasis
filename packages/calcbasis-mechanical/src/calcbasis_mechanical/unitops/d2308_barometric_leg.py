"""mechanical/D-2308 — height and diameter of a barometric leg."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G, one_of, positive, scope_error

CALC_ID = "mechanical/D-2308"


def _formula(v, ctx):
    vacuum = v["atmospheric_pressure"] - v["absolute_pressure"]
    if vacuum < 0.0:
        raise scope_error(
            CALC_ID, "the pressure in the condenser is above the atmosphere.", "Give both as absolute pressures."
        )
    flow = v["flow"] / 3600.0
    if one_of(CALC_ID, v, ("diameter", "velocity")) == "diameter":
        d = v["diameter"] / 1000.0
        speed = 4.0 * flow / (math.pi * d**2)
    else:
        speed = v["velocity"]
        d = math.sqrt(4.0 * flow / (math.pi * speed))
    head = speed**2 / (2.0 * G)
    static = 1000.0 * vacuum / (v["density"] * G)
    per_metre = v["friction_factor"] * head / d
    if per_metre >= 0.5:
        raise scope_error(CALC_ID, f"friction takes {per_metre:.3g} m per metre of pipe.", "Use a larger diameter.")
    height = (static + (1.0 + v["loss_coefficients"]) * head + v["margin"]) / (1.0 - per_metre)
    if speed > 2.0:
        ctx.warn("fast_leg", "Above about 2 m/s the leg may draw gas down with the water. Compare a wider pipe.")
    return {
        "leg_height": height,
        "static_height": static,
        "pipe_diameter": d * 1000.0,
        "speed": speed,
        "flow_head": height - static - v["margin"],
        "seal_volume": math.pi / 4.0 * d**2 * static,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Height and diameter of a barometric leg",
        version="1.0.0",
        summary=(
            "Height of the pipe that lets water run from a vacuum condenser to a seal pot at atmospheric pressure "
            "without a pump, with friction, and the water that the seal pot must hold to fill the pipe."
        ),
        keywords=(
            "barometric leg",
            "barometric leg height",
            "seal pot",
            "vacuum condenser drain",
            "hot well",
            "tail pipe",
            "大气腿",
            "大气腿高度",
            "水封槽",
            "气压腿",
            "真空冷凝器排水",
        ),
        inputs=(
            positive("absolute_pressure", "Lowest absolute pressure in the condenser.", "kPa", "p"),
            positive(
                "atmospheric_pressure",
                "Highest atmospheric pressure at the site.",
                "kPa",
                "p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            positive(
                "density",
                "Density of the water in the leg.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1000.0,
                default_reason="cold water, about 990 at 45 °C",
            ),
            positive("flow", "Water and condensate in the leg.", "m**3/h", "Q"),
            positive("diameter", "Inner diameter of the leg. Give this or the velocity.", "mm", "d", required=False),
            positive("velocity", "Velocity chosen for the leg.", "m/s", "u", required=False),
            Param(
                "friction_factor",
                "Friction factor of the pipe (Darcy).",
                unit="1",
                symbol="λ",
                required=False,
                default=0.03,
                default_reason="a steel pipe with some rust",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param(
                "loss_coefficients",
                "Sum of the loss coefficients of inlet and bends, without the outlet.",
                unit="1",
                symbol="ζ",
                required=False,
                default=0.5,
                default_reason="one sharp inlet, no bends",
                hard_min=0.0,
            ),
            Param(
                "margin",
                "Extra height so that waves and surges do not reach the condenser.",
                unit="m",
                symbol="h_m",
                required=False,
                default=0.5,
                default_reason="a small reserve; many plants use more",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("leg_height", "Height from the water in the seal pot to the condenser outlet.", "m", "H"),
            Output("static_height", "Height of the water column that the vacuum holds.", "m", "H_s"),
            Output("pipe_diameter", "Inner diameter.", "mm", "d_i"),
            Output("speed", "Velocity in the leg.", "m/s", "u_i"),
            Output("flow_head", "Height used for friction and outlet.", "m", "h_f"),
            Output("seal_volume", "Water that rises into the leg when the vacuum is drawn.", "m**3", "V_s"),
        ),
        formulas=(
            "H_s = 1000·(p_a − p)/(ρ·9.80665)",
            "u_i = 4·Q/(3600·π·(d_i/1000)²)",
            "h_v = u_i²/(2·9.80665)",
            "H = [H_s + (1 + ζ)·h_v + h_m]/(1 − λ·h_v/(d_i/1000))",
            "h_f = H − H_s − h_m",
            "V_s = (π/4)·(d_i/1000)²·H_s",
        ),
        assumptions=(("The leg is straight and as long as it is high, and it runs full of liquid without gas."),),
        limitations=(
            ("Choose the height for the deepest vacuum the pump can draw, not for the working pressure."),
            ("The surface of the seal pot must be large enough for its volume not to run empty at start."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-2307",
            "mechanical/D-2309",
        ),
        formula=_formula,
    )
)
