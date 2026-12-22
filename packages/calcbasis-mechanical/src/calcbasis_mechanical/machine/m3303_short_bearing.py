"""mechanical/M-3303 — journal bearing with the short-bearing theory (Ocvirk)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._drive import positive
from ._film import (
    BORE,
    CLEARANCE,
    DENSITY,
    HEAT_BALANCE,
    SPECIFIC_HEAT,
    SPEED,
    WIDTH,
    journal_eccentricity,
    oil_heat,
    rp1255,
    taylor_check,
    viscosity,
)

CALC_ID = "mechanical/M-3303"


def _load(e: float) -> float:
    """Load over μ·ω·r·B³/(4·c²), equation 10-57."""
    return e * math.sqrt(16.0 * e * e + math.pi**2 * (1.0 - e * e)) / (1.0 - e * e) ** 2


def _formula(v, ctx):
    radius, width, gap = v["diameter"] / 2e3, v["width"] / 1e3, v["radial_clearance"] / 1e6
    turn, eta, load = v["speed"] * math.pi / 30.0, v["viscosity"] / 1e3, v["load"] * 1e3
    heat = oil_heat(CALC_ID, v)
    ratio = v["width"] / v["diameter"]
    e = journal_eccentricity(CALC_ID, load / (eta * turn * radius * width**3 / (4.0 * gap**2)), ratio, _load)
    peak_angle = math.acos((1.0 - math.sqrt(1.0 + 24.0 * e * e)) / (4.0 * e))
    peak = 3.0 * eta * turn * e * width**2 / (4.0 * gap**2) * math.sin(peak_angle)
    peak /= (1.0 + e * math.cos(peak_angle)) ** 3
    torque = 2.0 * math.pi * eta * turn * radius**3 * width / (gap * math.sqrt(1.0 - e * e))
    flow = turn * radius * width * gap * e
    pressure = load / (2.0 * radius * width)
    sommerfeld = eta * v["speed"] / 60.0 / pressure * (radius / gap) ** 2
    out = {
        "eccentricity_ratio": e,
        "film_thickness": (1.0 - e) * v["radial_clearance"],
        "attitude_angle": math.degrees(math.atan2(math.pi * math.sqrt(1.0 - e * e), 4.0 * e)),
        "sommerfeld_number": sommerfeld,
        "ocvirk_number": sommerfeld * ratio**2,
        "mean_pressure": pressure / 1e6,
        "peak_pressure": peak / 1e6,
        "peak_angle": math.degrees(peak_angle),
        "friction_coefficient": torque / (load * radius),
        "friction_torque": torque,
        "power_loss": torque * turn,
        "side_flow": flow * 6e4,
    }
    if heat is not None:
        out["temperature_rise"] = torque * turn / (heat * flow)
    if ratio > 0.5 + 1e-9:
        ctx.warn(
            "not_a_short_bearing",
            "The width is more than half the diameter. The short-bearing theory then shows too much load capacity; use "
            "mechanical/M-3301.",
        )
    elif e > 0.8:
        ctx.warn(
            "high_eccentricity",
            "Above an eccentricity ratio of about 0.8 the short-bearing theory shows too much load capacity; use "
            "mechanical/M-3301.",
        )
    taylor_check(ctx, v["density"], turn * radius, gap, eta, radius)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Short journal bearing (Ocvirk)",
        version="1.0.0",
        summary="Eccentricity, smallest oil film, peak pressure, friction and side flow of a narrow journal bearing from the "
        "closed equations of the short-bearing theory.",
        keywords=(
            "short bearing theory",
            "ocvirk",
            "short journal bearing",
            "narrow plain bearing",
            "短轴承理论",
            "短轴承近似",
            "窄滑动轴承",
        ),
        inputs=(
            positive("load", "Steady radial load on the bearing.", "kN", "F"),
            BORE,
            WIDTH,
            CLEARANCE,
            SPEED,
            viscosity(),
            DENSITY,
            SPECIFIC_HEAT,
        ),
        outputs=(
            Output("film_thickness", "Smallest thickness of the oil film.", "um", "h_min"),
            Output("eccentricity_ratio", "Offset of the shaft over the radial clearance.", "1", "ε"),
            Output("attitude_angle", "Angle between the load line and the thinnest place of the film.", "deg", "φ"),
            Output("sommerfeld_number", "Sommerfeld number S.", "1", "S"),
            Output("ocvirk_number", "Sommerfeld number times (B/D)².", "1", "S_s"),
            Output("mean_pressure", "Load over projected area.", "MPa", "p_m"),
            Output("peak_pressure", "Highest pressure in the film.", "MPa", "p_max"),
            Output("peak_angle", "Place of the highest pressure, from the widest gap.", "deg", "θ_m"),
            Output("friction_coefficient", "Friction force over load.", "1", "f"),
            Output("friction_torque", "Friction torque on the shaft.", "N*m", "T_f"),
            Output("power_loss", "Friction power.", "W", "P_f"),
            Output("side_flow", "Oil that leaves at both ends.", "L/min", "Q"),
            Output("temperature_rise", "Temperature rise of the oil.", "delta_degC", "ΔT"),
        ),
        formulas=(
            "F = μ·ω·r·B³/(4·c²)·ε/(1 − ε²)²·√(16·ε² + π²·(1 − ε²)), solved for ε",
            "h_min = c·(1 − ε), tan φ = π·√(1 − ε²)/(4·ε)",
            "S = μ·N·(r/c)²/p_m, S_s = S·(B/D)², p_m = F/(B·D)",
            "p_max = 3·μ·ω·ε·B²/(4·c²)·sin θ_m/(1 + ε·cos θ_m)³",
            "cos θ_m = (1 − √(1 + 24·ε²))/(4·ε)",
            "T_f = 2·π·μ·ω·r³·B/(c·√(1 − ε²)), f = T_f/(F·r)",
            "Q = ω·r·B·c·ε, P_f = T_f·ω, ΔT = P_f/(ρ·c_p·Q)",
        ),
        assumptions=(
            "The bearing is so narrow that the oil flows to the sides much more than around the shaft.",
            "Only the half with converging gap carries pressure (half Sommerfeld condition).",
            "Laminar flow with one viscosity; oil fills the whole gap for the friction.",
        ),
        limitations=(
            "Use it for a width up to half the diameter. Wider bearings and very high eccentricity come out too strong.",
            "Oil grooves, misalignment and whirl are not covered.",
        ),
        sources=(
            rp1255(
                "section 10.2, equations 10-48 to 10-64",
                "Pressure, load, attitude angle and side flow of the short bearing with the half Sommerfeld condition.",
            ),
            HEAT_BALANCE,
        ),
        related=("mechanical/M-3301", "mechanical/M-3302"),
        formula=_formula,
    )
)
