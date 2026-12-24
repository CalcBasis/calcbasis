"""mechanical/H-4304 — temperature of the clear sky and cooling at night."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import scope_error, temperature
from ._radiation import AHTT_SKY, SIGMA, ZERO, emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-4304"


def _formula(v, ctx):
    air, dew = v["air_temperature"], v["dew_point"]
    if dew > air + 1e-9:
        raise scope_error(CALC_ID, "the dew point lies above the air temperature.", "Check both.")
    sky_e = 0.711 + 0.0056 * dew + 7.3e-5 * dew**2 + 0.013 * math.cos(2.0 * math.pi * v["hour"] / 24.0)
    from_sky = sky_e * emissive_power(air)
    sky, e = temperature_of(from_sky), v["emissivity"]
    out = {
        "sky_emissivity": sky_e,
        "sky_temperature": sky,
        "below_air": air - sky,
        "flux_at_air": e * (emissive_power(air) - from_sky),
    }
    if v["coefficient"] is not None:
        h, back = v["coefficient"], v["back_heat"]
        low, high = -ZERO, max(air, sky) + (max(back, 0.0) / (e * SIGMA)) ** 0.25
        if h * (air - low) + back + e * from_sky < 0.0:
            raise scope_error(CALC_ID, "the back takes more heat than the surface receives.", "Check back_heat.")
        for _ in range(100):
            t = (low + high) / 2.0
            if e * (emissive_power(t) - from_sky) < h * (air - t) + back:
                low = t
            else:
                high = t
        out["surface_temperature"], out["surface_below_air"] = t, air - t
        if t < dew:
            ctx.warn("dew", "The surface falls below the dew point: dew or frost forms.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clear sky temperature and cooling of a surface at night",
        version="1.0.0",
        summary=(
            "Radiant temperature of a cloudless sky from the air temperature, dew point and hour, the heat a "
            "surface radiates to it, and how far a surface cools below the air at night: roofs, car roofs, "
            "radiative coolers, frost and dew risk."
        ),
        keywords=(
            "effective sky temperature",
            "clear sky emissivity",
            "night radiative cooling",
            "Berdahl Martin sky emittance",
            "roof colder than air at night",
            "天空等效温度",
            "天空有效温度",
            "夜间辐射冷却",
            "晴空发射率",
            "结霜结露 夜间",
        ),
        inputs=(
            temperature("air_temperature", "Air temperature near the ground.", "t_f"),
            Param(
                "dew_point",
                "Dew point of the air near the ground.",
                unit="degC",
                symbol="t_d",
                hard_min=-20.0,
                hard_max=30.0,
                range_reason="range of the correlation",
            ),
            Param(
                "hour",
                "Hour after midnight, solar time.",
                unit="hour",
                symbol="τ_h",
                required=False,
                default=0.0,
                default_reason="midnight",
                hard_min=0.0,
                hard_max=24.0,
            ),
            emissivity(
                "emissivity",
                "Emissivity of the surface.",
                "ε",
                required=False,
                default=0.9,
                default_reason="most paints, roofing and building materials",
            ),
            Param(
                "coefficient",
                "Coefficient of convection from the air to the surface.",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "back_heat",
                "Heat that reaches the surface from behind.",
                unit="W/m**2",
                symbol="q_b",
                required=False,
                default=0.0,
                default_reason="a well insulated back",
            ),
        ),
        outputs=(
            Output("sky_emissivity", "Emissivity of the sky, on the air temperature.", "1", "ε_k"),
            Output("sky_temperature", "Radiant temperature of the sky.", "degC", "t_k"),
            Output("below_air", "Air less sky.", "delta_degC", "Δt_k"),
            Output("flux_at_air", "Net heat radiated by a surface at air temperature.", "W/m**2", "q_0"),
            Output("surface_temperature", "Temperature that the surface reaches.", "degC", "t_s"),
            Output("surface_below_air", "Air less surface.", "delta_degC", "Δt_s"),
        ),
        formulas=(
            "ε_k = 0.711 + 0.0056·t_d + 7.3e-5·t_d² + 0.013·cos(2·π·τ_h/24), t_d in °C",
            "T_k = T_f·ε_k^(1/4), Δt_k = t_f − t_k",
            "q_0 = ε·σ·(T_f⁴ − T_k⁴)",
            "h·(t_f − t_s) + q_b = ε·σ·(T_s⁴ − T_k⁴), solved for t_s; Δt_s = t_f − t_s",
        ),
        assumptions=("The sky has no clouds, and the surface lies flat and sees the whole of it.",),
        limitations=(
            "Clouds, and buildings or trees around, make the sky warmer.",
            "If the surface falls below the dew point, dew or frost forms and its heat slows the cooling.",
            "The correlation was made from measurements at a few places in the United States.",
        ),
        sources=(AHTT_SKY,),
        related=(
            "mechanical/H-4303",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
