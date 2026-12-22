"""mechanical/M-3302 — friction of a journal bearing with a centred shaft (Petroff)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._drive import positive
from ._film import BORE, CLEARANCE, DENSITY, SPEED, WIDTH, rp1255, taylor_check, viscosity

CALC_ID = "mechanical/M-3302"


def _formula(v, ctx):
    radius, width, gap = v["diameter"] / 2e3, v["width"] / 1e3, v["radial_clearance"] / 1e6
    turn, eta = v["speed"] * math.pi / 30.0, v["viscosity"] / 1e3
    shear = eta * turn * radius / gap
    force = shear * 2.0 * math.pi * radius * width
    out = {
        "shear_stress": shear / 1e3,
        "friction_force": force,
        "friction_torque": force * radius,
        "power_loss": force * radius * turn,
    }
    if v["load"] is not None:
        load = v["load"] * 1e3
        pressure = load / (2.0 * radius * width)
        hersey = eta * v["speed"] / 60.0 / pressure
        out["mean_pressure"] = pressure / 1e6
        out["hersey_number"] = hersey
        out["sommerfeld_number"] = hersey * (radius / gap) ** 2
        out["friction_coefficient"] = force / load
        if out["sommerfeld_number"] < 1.0:
            ctx.warn(
                "loaded_bearing",
                "The Sommerfeld number is below 1, so the load moves the shaft clearly off centre and the friction is "
                "higher. Use mechanical/M-3301.",
            )
    taylor_check(ctx, v["density"], turn * radius, gap, eta, radius)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Petroff friction of a lightly loaded journal bearing",
        version="1.0.0",
        summary="Friction torque and power loss of a journal bearing whose shaft runs in the middle of the clearance, with the "
        "friction coefficient, the Hersey number and the Sommerfeld number for a given load.",
        keywords=(
            "petroff equation",
            "petrov equation",
            "bearing friction torque",
            "hersey number",
            "viscous drag of a shaft",
            "佩特罗夫公式",
            "轴承粘性摩擦",
            "赫西数",
        ),
        inputs=(
            BORE,
            WIDTH,
            CLEARANCE,
            SPEED,
            viscosity(),
            positive("load", "Radial load, for the friction coefficient.", "kN", "F", required=False),
            positive("density", "Density of the oil, to check for laminar flow.", DENSITY.unit, "ρ", required=False),
        ),
        outputs=(
            Output("friction_torque", "Friction torque on the shaft.", "N*m", "T_f"),
            Output("power_loss", "Friction power.", "W", "P_f"),
            Output("friction_force", "Friction force at the surface of the shaft.", "N", "F_f"),
            Output("shear_stress", "Shear stress in the oil.", "kPa", "τ"),
            Output("friction_coefficient", "Friction force over load.", "1", "f"),
            Output("mean_pressure", "Load over projected area.", "MPa", "p_m"),
            Output("hersey_number", "Hersey number.", "1", "He"),
            Output("sommerfeld_number", "Sommerfeld number.", "1", "S"),
        ),
        formulas=(
            "r = D/2, ω = π·n/30, τ = μ·ω·r/c",
            "F_f = 2·π·r·B·τ, T_f = F_f·r = 2·π·μ·ω·r³·B/c",
            "P_f = T_f·ω",
            "p_m = F/(B·D), He = μ·N/p_m, N = n/60",
            "S = He·(r/c)², f = F_f/F = 2·π²·S·c/r",
        ),
        assumptions=(
            "The shaft runs in the middle of the clearance and oil fills the whole gap.",
            "Laminar flow and the same viscosity everywhere.",
        ),
        limitations=(
            "The result is the lowest friction of the full film; under load the shaft moves off centre and it rises.",
            "It says nothing about the thickness of the film. Use mechanical/M-3301 for loaded bearings.",
        ),
        sources=(
            rp1255(
                "section 6.1, equations 6-1 to 6-4, and section 7.1.2, equation 7-13",
                "Petrov's equation of the concentric bearing and Taylor's limit for vortices in the gap.",
            ),
        ),
        related=("mechanical/M-3301", "mechanical/M-3303"),
        formula=_formula,
    )
)
