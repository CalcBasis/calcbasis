"""mechanical/M-3301 — operating point of a journal bearing with a full oil film."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._drive import positive
from ._film import (
    BORE,
    CLEARANCE,
    DENSITY,
    HEAT_BALANCE,
    REYNOLDS,
    SPECIFIC_HEAT,
    SPEED,
    WIDTH,
    JournalFilm,
    journal_eccentricity,
    oil_heat,
    rp1255,
    taylor_check,
    viscosity,
)

CALC_ID = "mechanical/M-3301"


def _formula(v, ctx):
    radius, width, gap = v["diameter"] / 2e3, v["width"] / 1e3, v["radial_clearance"] / 1e6
    turn, eta, load = v["speed"] * math.pi / 30.0, v["viscosity"] / 1e3, v["load"] * 1e3
    ratio = v["width"] / v["diameter"]
    if not 0.1 <= ratio <= 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: width over diameter is {ratio:.3g}.",
            hint="The film solution covers B/D from 0.1 to 4. Common bearings have 0.3 to 1.",
        )
    heat = oil_heat(CALC_ID, v)
    pressure = eta * turn * (radius / gap) ** 2
    scale = pressure * radius * width
    eccentricity = journal_eccentricity(CALC_ID, load / scale, ratio, lambda e: JournalFilm(e, ratio).force)
    film = JournalFilm(eccentricity, ratio)
    torque = film.torque * eta * turn * radius**3 * width / gap
    flow = film.side_flow * radius * gap * turn * width
    smallest = (1.0 - eccentricity) * v["radial_clearance"]
    out = {
        "sommerfeld_number": 2.0 * scale / (2.0 * math.pi * load),
        "eccentricity_ratio": eccentricity,
        "film_thickness": smallest,
        "attitude_angle": math.degrees(film.attitude),
        "mean_pressure": load / (2.0 * radius * width) / 1e6,
        "peak_pressure": film.peak * pressure / 1e6,
        "film_end_angle": math.degrees(film.end_angle),
        "friction_coefficient": torque / (load * radius),
        "friction_torque": torque,
        "power_loss": torque * turn,
        "side_flow": flow * 6e4,
    }
    if heat is not None:
        out["temperature_rise"] = torque * turn / (heat * flow)
    if v["allowed_film_thickness"] is not None:
        out["film_utilization"] = v["allowed_film_thickness"] / smallest
        if out["film_utilization"] > 1.0 + 1e-9:
            ctx.warn("film_too_thin", "The smallest film is thinner than allowed; the surfaces can touch.")
    if eccentricity < 0.3:
        ctx.warn(
            "light_load",
            "The eccentricity ratio is below 0.3. Lightly loaded shafts tend to whirl in the oil film at high speed.",
        )
    taylor_check(ctx, v["density"], turn * radius, gap, eta, radius)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Journal bearing with a full oil film",
        version="1.0.0",
        summary="Eccentricity, smallest oil film, attitude angle, peak pressure, friction, power loss, oil flow and "
        "temperature rise of a plain journal bearing of finite width under a steady load.",
        keywords=(
            "journal bearing",
            "hydrodynamic bearing",
            "sommerfeld number",
            "minimum film thickness",
            "raimondi boyd",
            "plain bearing",
            "径向滑动轴承",
            "索末菲数",
            "最小油膜厚度",
            "动压轴承",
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
            positive(
                "allowed_film_thickness",
                "Smallest film that is allowed, from the roughness of shaft and bearing.",
                "um",
                "h_zul",
                required=False,
            ),
        ),
        outputs=(
            Output("film_thickness", "Smallest thickness of the oil film.", "um", "h_min"),
            Output("eccentricity_ratio", "Offset of the shaft over the radial clearance.", "1", "ε"),
            Output("sommerfeld_number", "Sommerfeld number S.", "1", "S"),
            Output("attitude_angle", "Angle between the load line and the thinnest place of the film.", "deg", "φ"),
            Output("mean_pressure", "Load over projected area.", "MPa", "p_m"),
            Output("peak_pressure", "Highest pressure in the film.", "MPa", "p_max"),
            Output("film_end_angle", "End of the pressure film, from the widest gap.", "deg", "θ_2"),
            Output("friction_coefficient", "Friction force at the shaft over the load.", "1", "f"),
            Output("friction_torque", "Friction torque on the shaft.", "N*m", "T_f"),
            Output("power_loss", "Friction power.", "W", "P_f"),
            Output("side_flow", "Oil that leaves at both ends.", "L/min", "Q"),
            Output("temperature_rise", "Temperature rise of the oil.", "delta_degC", "ΔT"),
            Output("film_utilization", "Allowed over smallest film thickness.", "1", "u_h"),
        ),
        formulas=(
            "S = μ·N·(r/c)²/p_m, N = n/60, r = D/2, p_m = F/(B·D)",
            "∂/∂θ(h³·∂p/∂θ) + r²·∂/∂y(h³·∂p/∂y) = 6·μ·ω·r²·∂h/∂θ",
            "h = c·(1 + ε·cos θ), h_min = c·(1 − ε)",
            "p = 0 at θ = 0 and y = ±B/2, p = ∂p/∂θ = 0 at θ_2",
            "ε, φ from the balance of the film forces with F",
            "T_f = 2·π·μ·ω·r³·B/(c·√(1 − ε²)) + F·c·ε·sin φ/2",
            "f = T_f/(F·r), P_f = T_f·ω, ΔT = P_f/(ρ·c_p·Q)",
        ),
        assumptions=(
            "Full round bearing, shaft parallel to the bore, steady load and speed, laminar flow.",
            "The viscosity is the same in the whole film; use its value at the mean oil temperature.",
            "The oil enters at the widest gap without extra pressure, and the pressure film ends along a straight line.",
            "The oil fills the whole gap for the friction, also behind the end of the pressure film.",
        ),
        limitations=(
            "Oil grooves in the loaded part, partial bearings and misaligned shafts are not covered.",
            "Repeat with the viscosity at the new mean temperature until the temperature rise no longer changes.",
            "Stability against whirl of fast and lightly loaded shafts is not checked.",
        ),
        sources=(
            rp1255(
                "chapters 10 and 11, equations 10-5 and 11-1, figures 11-2 to 11-8",
                "Read for the Reynolds equation of the finite bearing and for the charts after Raimondi and Boyd (1958). "
                "The values here come from an own solution, not from the charts.",
            ),
            REYNOLDS,
            HEAT_BALANCE,
        ),
        related=("mechanical/M-3302", "mechanical/M-3303", "mechanical/M-3404"),
        formula=_formula,
    )
)
