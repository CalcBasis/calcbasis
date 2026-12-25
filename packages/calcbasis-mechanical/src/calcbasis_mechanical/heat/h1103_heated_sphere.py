"""mechanical/H-1103 — sphere with a uniform heat source."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FOURIER, coefficient, positive, scope_error, temperature

CALC_ID = "mechanical/H-1103"


def _formula(v, ctx):
    k, source, r = v["conductivity"], v["heat_source"], v["outer_diameter"] / 2000.0
    film_resistance = 1.0 / v["coefficient"] if v["coefficient"] is not None else 0.0
    flux = source * r / 3.0
    film = flux * film_resistance
    rise = source * r**2 / (6.0 * k)
    surface = v["fluid_temperature"] + film
    out = {
        "surface_temperature": surface,
        "highest_temperature": surface + rise,
        "heat_flow": source * 4.0 / 3.0 * math.pi * r**3,
        "heat_flux": flux,
        "inner_rise": rise,
        "film_rise": film,
    }
    if v["diameter"] is not None:
        x = v["diameter"] / 2000.0
        if x > r:
            raise scope_error(CALC_ID, "the diameter wanted lies outside the ball.", "Take a smaller one.")
        out["diameter_temperature"] = surface + source * (r**2 - x**2) / (6.0 * k)
    if v["temperature_limit"] is not None:
        room = v["temperature_limit"] - v["fluid_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the limit is not above the coolant.", "Raise the limit or cool more deeply.")
        out["largest_heat_source"] = room / (r * film_resistance / 3.0 + r**2 / (6.0 * k))
        half = film_resistance * k  # the root of r² + 2·half·r = 6·k·room/source
        square = 6.0 * k * room / source
        out["largest_diameter"] = 2000.0 * square / (half + math.sqrt(half**2 + square))
        if out["highest_temperature"] > v["temperature_limit"]:
            ctx.warn("too_hot", "The centre exceeds the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sphere with a uniform heat source: highest temperature",
        version="1.0.0",
        summary=(
            "Temperature in the centre and at any radius of a solid ball that releases heat evenly and is cooled "
            "on its surface: stored grain or compost, waste packages, reacting pellets. Also the greatest size "
            "that stays below a limit."
        ),
        keywords=(
            "heat generation in a sphere",
            "self heating sphere",
            "pellet centre temperature",
            "critical size heat generation",
            "内热源球体",
            "球形发热体中心温度",
            "自热堆芯温度",
            "颗粒内部温升",
        ),
        inputs=(
            positive("outer_diameter", "Diameter of the ball.", "mm", "D_o"),
            positive("heat_source", "Heat released per volume.", "W/m**3", "q_v"),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            temperature(
                "fluid_temperature",
                "Temperature of the coolant when its coefficient is given, else of the cooled surface.",
                "t_f",
            ),
            coefficient("coefficient", "Surface coefficient on the cooled surface.", "h", required=False),
            Param(
                "diameter",
                "Diameter at which the temperature is wanted.",
                unit="mm",
                symbol="D_x",
                required=False,
                hard_min=0.0,
            ),
            temperature(
                "temperature_limit",
                "Highest temperature allowed in the material, for the greatest heat source.",
                "t_l",
                required=False,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Surface temperature.", "degC", "t_s"),
            Output("highest_temperature", "Temperature in the centre.", "degC", "t_m"),
            Output("heat_flow", "Heat released by the ball.", "W", "Q"),
            Output("heat_flux", "Heat flux through the surface.", "W/m**2", "q_A"),
            Output("inner_rise", "Rise from the surface to the centre.", "delta_degC", "Δt_k"),
            Output("film_rise", "Rise from the coolant to the surface.", "delta_degC", "Δt_h"),
            Output("diameter_temperature", "Temperature at the diameter wanted.", "degC", "t_x"),
            Output("largest_heat_source", "Heat source that brings the centre to the limit.", "W/m**3", "q_m"),
            Output("largest_diameter", "Diameter that brings the centre to the limit.", "mm", "D_m"),
        ),
        formulas=(
            "r_o = D_o/2, Q = q_v·4·π·r_o³/3, q_A = q_v·r_o/3",
            "Δt_h = q_A/h, t_s = t_f + Δt_h",
            "Δt_k = q_v·r_o²/(6·k), t_m = t_s + Δt_k",
            "t_x = t_s + q_v·(r_o² − (D_x/2)²)/(6·k)",
            "q_m = q_v·(t_l − t_f)/(Δt_h + Δt_k)",
            "D_m = 2·r: q_v·(r²/(6·k) + r/(3·h)) = t_l − t_f",
        ),
        assumptions=("Steady state, the same heat source everywhere, equal cooling all round.",),
        limitations=(
            (
                "A heat source that grows with the temperature, as in self heating, leads to higher temperatures and "
                "may have no steady state."
            ),
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1101",
            "mechanical/H-1102",
            "mechanical/H-1003",
        ),
        formula=_formula,
    )
)
