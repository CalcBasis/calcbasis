"""mechanical/H-2103 — periodic temperature wave in a thick body."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._transient import AHTT_SEMI, SOLID, diffusivity

CALC_ID = "mechanical/H-2103"


def _formula(v, ctx):
    omega = 2.0 * math.pi / v["period"]
    damping_depth = math.sqrt(2.0 * diffusivity(v) / omega)
    phase = v["depth"] / 1000.0 / damping_depth
    damping = math.exp(-min(phase, 700.0))
    mean, swing = v["mean_temperature"], damping * v["amplitude"]
    if mean - v["amplitude"] < -273.15:
        raise scope_error(CALC_ID, "the surface falls below absolute zero.", "Check mean and amplitude.")
    out = {
        "depth_amplitude": swing,
        "damping": damping,
        "delay": phase / omega,
        "highest_temperature": mean + swing,
        "lowest_temperature": mean - swing,
        "damping_depth": 1000.0 * damping_depth,
        "wave_length": 2000.0 * math.pi * damping_depth,
        "flux_amplitude": v["amplitude"] * math.sqrt(omega * v["conductivity"] * v["density"] * v["specific_heat"]),
    }
    if v["time"] is not None:
        out["temperature"] = mean + swing * math.cos(omega * v["time"] - phase)
    if v["amplitude_limit"] is not None:
        ratio = v["amplitude"] / v["amplitude_limit"]
        out["limit_depth"] = 1000.0 * damping_depth * math.log(max(ratio, 1.0))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature wave in a thick body whose surface swings periodically",
        version="1.0.0",
        summary=(
            "How far a daily, yearly or machine-made swing of the surface temperature reaches into a thick wall, "
            "the ground or a cylinder wall: swing and delay at a depth, the temperature at a moment, and the "
            "depth at which the swing falls below a limit."
        ),
        keywords=(
            "periodic temperature wave semi-infinite",
            "thermal wave damping and delay",
            "penetration depth of oscillating temperature",
            "daily temperature swing wall depth",
            "decrement time lag",
            "周期性温度波",
            "温度波衰减延迟",
            "温度波动渗透深度",
            "日温度波动",
            "热波传播",
        ),
        inputs=(
            temperature("mean_temperature", "Mean temperature of the surface, and of the body.", "t_m"),
            positive("amplitude", "Greatest departure of the surface from its mean.", "delta_degC", "Δt_0"),
            positive("period", "Time of one full swing.", "s", "τ_p"),
            *SOLID,
            Param("depth", "Depth below the surface.", unit="mm", symbol="x", hard_min=0.0),
            Param(
                "time", "Time since the surface was at its highest.", unit="s", symbol="τ", required=False, hard_min=0.0
            ),
            positive("amplitude_limit", "Swing that is allowed at some depth.", "delta_degC", "Δt_l", required=False),
        ),
        outputs=(
            Output("depth_amplitude", "Swing at the depth.", "delta_degC", "Δt_x"),
            Output("damping", "Swing at the depth over that at the surface.", "1", "x_d"),
            Output("delay", "Time by which the depth follows the surface.", "s", "τ_x"),
            Output("highest_temperature", "Highest temperature at the depth.", "degC", "t_h"),
            Output("lowest_temperature", "Lowest temperature at the depth.", "degC", "t_n"),
            Output("temperature", "Temperature at the depth and time.", "degC", "t_x"),
            Output("damping_depth", "Depth at which 37 % of the swing is left.", "mm", "d_p"),
            Output("wave_length", "Length of the wave.", "mm", "λ_w"),
            Output("flux_amplitude", "Greatest heat flux through the surface.", "W/m**2", "q_0"),
            Output("limit_depth", "Depth at which the swing falls to the limit.", "mm", "x_l"),
        ),
        formulas=(
            "ω = 2·π/τ_p, α = k/(ρ·c), d_p = √(2·α/ω), λ_w = 2·π·d_p",
            "x_d = exp(−x/d_p), Δt_x = x_d·Δt_0, τ_x = x/(d_p·ω)",
            "t_x = t_m + Δt_x·cos(ω·τ − x/d_p)",
            "q_0 = Δt_0·√(ω·k·ρ·c)",
            "x_l = d_p·ln(Δt_0/Δt_l), t_h = t_m + Δt_x, t_n = t_m − Δt_x",
        ),
        assumptions=(
            "The surface temperature swings like a sine and has done so for a long time.",
            "The body is thick: at least about three times d_p.",
        ),
        limitations=(
            "If the air swings, the surface swings less: put the surface temperature in.",
            "Freezing and thawing damp the wave further.",
        ),
        sources=(AHTT_SEMI,),
        related=(
            "mechanical/H-2104",
            "mechanical/H-2003",
            "mechanical/H-7005",
        ),
        formula=_formula,
    )
)
