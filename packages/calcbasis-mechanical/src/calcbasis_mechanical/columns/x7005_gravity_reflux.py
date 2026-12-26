"""mechanical/X-7005 — reflux by gravity."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-7005"


GRAVITY = own(
    "Static head against losses",
    "Equation of Bernoulli between the level in the drum and the inlet of the column.",
)
G = 9.80665


def _formula(v, ctx):
    rho, d = v["density"], v["pipe_diameter"] / 1000.0
    speed = 4.0 * v["reflux"] / 3600.0 / (rho * math.pi * d**2)
    pipe = (v["friction_factor"] * v["pipe_length"] / d + v["fittings"]) * rho * speed**2 / 2.0
    fixed, device = 1000.0 * v["back_pressure"], 1000.0 * v["device_loss"]
    least = (fixed + pipe + device) / (rho * G)
    out = {
        "velocity": speed,
        "pipe_loss": pipe / 1000.0,
        "least_height": least,
        "height": v["safety"] * least,
    }
    if v["available_height"] is not None:
        head = rho * G * v["available_height"] - fixed
        if head <= 0.0:
            raise scope_error(CALC_ID, "the height does not even make up for the condenser.", "Raise the drum.")
        ratio = math.sqrt(head / (pipe + device))
        out.update(largest_reflux=ratio * v["reflux"], reserve=ratio)
        if ratio < 1.0:
            ctx.warn("too_low", "The height is too small for this reflux: liquid backs up into the condenser.")
    if speed > 1.5:
        ctx.warn("fast", "Above 1.5 m/s a gravity line is hard to vent: choose a wider pipe.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reflux by gravity: height of the drum and pipe size",
        version="1.0.0",
        summary=(
            "Height that a condenser or reflux drum must stand above the reflux inlet so that the liquid runs "
            "back without a pump, and the largest reflux that a given height allows."
        ),
        keywords=(
            "gravity reflux height",
            "reflux drum elevation",
            "reflux without pump",
            "condenser above column",
            "重力回流",
            "回流罐 高度",
            "无泵回流 高差",
            "回流管 管径",
            "塔顶冷凝器 安装高度",
        ),
        inputs=(
            positive("reflux", "Reflux.", "kg/h", "m_R"),
            positive("density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("pipe_diameter", "Inside diameter of the pipe.", "mm", "d"),
            positive("pipe_length", "Length of the pipe.", "m", "l"),
            positive(
                "friction_factor",
                "Friction factor of Darcy.",
                "1",
                "λ",
                default=0.03,
                default_reason="rough estimate for steel pipe",
                hard_max=1.0,
            ),
            Param(
                "fittings",
                "Sum of the loss coefficients of bends, valves, inlet and outlet.",
                symbol="Σζ",
                default=5.0,
                default_reason="a value to start with",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "back_pressure",
                "Pressure in the column at the inlet above that in the drum, mostly the loss of the condenser.",
                unit="kPa",
                symbol="Δp_C",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "device_loss",
                "Loss of the control valve, meter and distributor at this flow.",
                unit="kPa",
                symbol="Δp_V",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            positive(
                "safety",
                "Factor on the height.",
                "1",
                "f_S",
                default=1.25,
                default_reason="a value to start with",
                hard_min=1.0,
            )
            if False
            else Param(
                "safety",
                "Factor on the height.",
                symbol="f_S",
                default=1.25,
                default_reason="a value to start with",
                hard_min=1.0,
                hard_max=10.0,
            ),
            positive("available_height", "Height that is there, for the largest reflux.", "m", "h_a", required=False),
        ),
        outputs=(
            Output("velocity", "Velocity in the pipe.", "m/s", "w"),
            Output("pipe_loss", "Loss of pipe and fittings.", "kPa", "Δp_R"),
            Output("least_height", "Height of the liquid level above the inlet without reserve.", "m", "h_m"),
            Output("height", "Height with the factor.", "m", "h"),
            Output("largest_reflux", "Reflux at which the given height is used up.", "kg/h", "m_m"),
            Output("reserve", "Largest over present reflux.", "1", "r_m"),
        ),
        formulas=(
            "w = 4·m_R/(ρ·π·d²)",
            "Δp_R = (λ·l/d + Σζ)·ρ·w²/2",
            "h_m = (Δp_C + Δp_R + Δp_V)/(ρ·g)",
            "h = f_S·h_m",
            "m_m = m_R·√{(ρ·g·h_a − Δp_C)/(Δp_R + Δp_V)}",
            "r_m = m_m/m_R",
        ),
        assumptions=(
            "The pipe runs full; all losses other than that of the condenser grow with the square of the flow.",
            "The liquid does not boil in the pipe.",
        ),
        limitations=(
            "Boiling liquid needs a sealed loop, so that no vapour goes up through the reflux pipe.",
            "Take the friction factor for the Reynolds number from a pipe calculation when the pipe decides.",
        ),
        sources=(GRAVITY,),
        related=(
            "mechanical/P-101",
            "mechanical/S-2303",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)
