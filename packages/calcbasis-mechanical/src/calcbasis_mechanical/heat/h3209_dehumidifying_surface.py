"""mechanical/H-3209 — sensible and latent heat on a cold wet surface."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import dew_point, positive, saturation_pressure, scope_error, temperature
from ._insulation import AMBIENT, CONVECTION, HUMIDITY, LEWIS_SOURCE, PRESSURE, vapor_exchange

CALC_ID = "mechanical/H-3209"


def _formula(v, ctx):
    surface, air = v["surface_temperature"], v["ambient_temperature"]
    if surface >= air:
        raise scope_error(
            CALC_ID, "the surface is not colder than the air.", "For evaporation from water see mechanical/H-6107."
        )
    exchange = vapor_exchange(CALC_ID, v, surface)
    flux, latent = max(-exchange["flux"], 0.0), max(-exchange["heat"], 0.0)
    if flux == 0.0:
        ctx.warn("dry_surface", "The surface is above the dew point: nothing condenses.")
    elif surface < 0.0:
        ctx.warn("frost", "The water settles as frost, which grows and insulates the surface.")
    sensible = v["convection_coefficient"] * (air - surface)
    out = {
        "condensation_flux": 3600.0 * flux,
        "latent_flux": latent,
        "sensible_flux": sensible,
        "total_flux": latent + sensible,
        "sensible_share": sensible / (latent + sensible),
        "apparent_coefficient": (latent + sensible) / (air - surface),
    }
    if exchange["outside"] >= saturation_pressure(CALC_ID, -60.0):
        out["dew_point"] = dew_point(CALC_ID, exchange["outside"])
    if v["area"] is not None:
        out["heat_flow"] = (latent + sensible) * v["area"] / 1000.0
        out["water_flow"] = 3600.0 * flux * v["area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condensation from moist air on a cold surface: water and heat",
        version="1.0.0",
        summary=(
            "Water or frost that settles on a surface below the dew point and the heat it brings on top of "
            "convection: cooling coils, cold pipes and tanks, windows, cold rooms, heat exchangers in humid air."
        ),
        keywords=(
            "condensation rate cold surface",
            "latent and sensible heat coil",
            "dehumidification surface",
            "sweating pipe heat gain",
            "condensate per hour",
            "冷表面结露量",
            "冷凝水量",
            "潜热显热换热",
            "表冷器析湿",
            "凝露换热",
        ),
        inputs=(
            temperature("surface_temperature", "Temperature of the wet surface.", "t_s"),
            AMBIENT,
            HUMIDITY,
            CONVECTION,
            PRESSURE,
            positive("area", "Area of the surface.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("condensation_flux", "Water that condenses.", "kg/(m**2*h)", "g"),
            Output("latent_flux", "Heat of condensation.", "W/m**2", "q_l"),
            Output("sensible_flux", "Heat of convection.", "W/m**2", "q_s"),
            Output("total_flux", "Both together.", "W/m**2", "q"),
            Output("sensible_share", "Share of the sensible heat.", "1", "x_s"),
            Output(
                "apparent_coefficient",
                "Total heat flux over the difference between air and surface.",
                "W/(m**2*K)",
                "h_t",
            ),
            Output("dew_point", "Dew point of the air.", "degC", "t_d"),
            Output("heat_flow", "Heat flow of the whole area.", "kW", "Q"),
            Output("water_flow", "Condensate of the whole area.", "kg/h", "G"),
        ),
        formulas=(
            (
                "g = h_c/(1006 J/(kg·K)·0.847^(2/3))·(m_a − m_s), m_a and m_s: mass fraction of vapour in the air and "
                "at the surface"
            ),
            "m = 18.02·x/(18.02·x + 28.96·(1 − x)), x_a = φ·p_sat(t_a)/p, x_s = p_sat(t_s)/p",
            "q_l = g·r, r = 2.466 − 0.107·(t_s − 15)/45 MJ/kg, 2.837 MJ/kg below 0 °C",
            "q_s = h_c·(t_a − t_s), q = q_l + q_s, x_s = q_s/q, h_t = q/(t_a − t_s)",
            "g = 0 when the surface is above the dew point",
        ),
        assumptions=(
            "Heat and mass pass through the same boundary layer, so one coefficient gives the other.",
            "Little vapour in the air: the flow of vapour does not change the boundary layer.",
        ),
        limitations=(
            "Heat by radiation comes on top: see mechanical/H-4008.",
            "A film of water or frost makes the surface seen by the air warmer than the metal.",
        ),
        sources=(LEWIS_SOURCE,),
        related=(
            "mechanical/H-6107",
            "mechanical/P-804",
            "mechanical/H-5201",
            "mechanical/D-4001",
        ),
        formula=_formula,
    )
)
