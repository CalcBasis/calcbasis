"""mechanical/H-5201 — water vapour entering cold insulation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import dew_point, own, positive, saturation_pressure, scope_error, temperature
from ._insulation import (
    AMBIENT,
    BODY,
    CONDUCTIVITY,
    COVER,
    DIAMETER,
    HUMIDITY,
    SURFACE,
    THICKNESS,
    base_diameter,
    cover,
    inward_vapor,
)

CALC_ID = "mechanical/H-5201"


VAPOR = own(
    "Vapour that enters cold insulation",
    "Derived from steady diffusion: the vapour pressure is a straight line over the resistance that touches the "
    "saturation curve where condensation begins and follows it from there to the cold face.",
)


def _formula(v, ctx):
    d, air, cold = base_diameter(CALC_ID, v), v["ambient_temperature"], v["cold_temperature"]
    if cold >= air:
        raise scope_error(CALC_ID, "the wall is not colder than the air.", "This is for cold insulation.")
    resistance, wider = cover(d, v["insulation_thickness"], v["conductivity"])
    layer = resistance * v["conductivity"] / v["permeability"]  # m²·h·Pa/g per bare area
    film = 1.0 / (v["coefficient"] * wider)
    surface = air + (cold - air) * film / (film + resistance)
    outside = v["relative_humidity"] * saturation_pressure(CALC_ID, air)
    vapor = min(outside, saturation_pressure(CALC_ID, surface))
    if outside > vapor:
        ctx.warn("wet_surface", "The surface is below the dew point: water runs off it. Make the insulation thicker.")
    if vapor <= saturation_pressure(CALC_ID, cold):
        raise scope_error(CALC_ID, "the air is too dry to condense at the cold wall.", "No vapour barrier is needed.")
    flux, z = inward_vapor(vapor, surface, cold, v["barrier_resistance"] / wider, layer, CALC_ID)
    s = v["insulation_thickness"]
    gain = flux * v["duration"] * 24.0 / 1000.0
    volume = s / 1000.0 * (1.0 + (s / d if d is not None else 0.0))
    share = gain / 1000.0 / volume
    if share > 0.05:
        ctx.warn("much_water", "More than 5 % of the volume fills with water: a better vapour barrier is needed.")
    out = {
        "vapor_flux": flux,
        "water_gain": gain,
        "water_share": share,
        "wet_from": z * s if d is None else (d / 2.0 + s) * (1.0 - wider**-z),
        "wet_temperature": surface + z * (cold - surface),
        "surface_temperature": surface,
        "dew_point": dew_point(CALC_ID, outside),
    }
    if d is not None:
        out["water_per_length"] = gain * math.pi * d / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water that enters cold insulation and where it condenses",
        version="1.0.0",
        summary=(
            "Vapour that a cold pipe, vessel or cold room draws through its insulation, the depth from which the "
            "insulation gets wet, and the water or ice it holds after a time, with or without a vapour barrier."
        ),
        keywords=(
            "cold insulation moisture ingress",
            "vapour barrier cold pipe",
            "condensation inside insulation cold",
            "water vapor diffusion insulation",
            "ice in cold insulation",
            "保冷层水汽渗透",
            "保冷层内部结露",
            "保冷材料吸水",
            "冷管道保温受潮",
            "保冷层冷凝位置",
        ),
        inputs=(
            BODY,
            DIAMETER,
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            temperature("cold_temperature", "Temperature of the cold pipe or wall.", "t_c"),
            AMBIENT,
            HUMIDITY,
            Param(
                "permeability",
                "Permeability of the insulation for water vapour.",
                unit="g/(m*h*Pa)",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "barrier_resistance",
                "Resistance of the vapour barrier on the outside, per its area.",
                unit="m**2*h*Pa/g",
                symbol="R_b",
                hard_min=0.0,
                default=0.0,
                default_reason="no vapour barrier",
            ),
            positive("duration", "Time at these conditions.", "day", "τ", default=365.0, default_reason="one year"),
        ),
        outputs=(
            Output("vapor_flux", "Vapour flux per bare area.", "g/(m**2*h)", "g"),
            Output("water_gain", "Water taken up per bare area over the time.", "kg/m**2", "m_w"),
            Output("water_share", "Volume of the water over that of the insulation.", "1", "x_w"),
            Output("wet_from", "Depth from the outer surface at which condensation begins.", "mm", "x_c"),
            Output("wet_temperature", "Temperature at that depth.", "degC", "t_x"),
            Output("surface_temperature", "Temperature of the outer surface.", "degC", "t_s"),
            Output("dew_point", "Dew point of the air.", "degC", "t_d"),
            Output("water_per_length", "Water taken up per length of a cylinder over the time.", "kg/m", "m_L"),
        ),
        formulas=(
            (
                "t(z) = t_s + z·(t_c − t_s), t_s = t_a + (t_c − t_a)·(1/(h·x_o))/(1/(h·x_o) + R), z: share of the "
                "resistance R from the outside"
            ),
            (
                "flat: R = s/k, R_v = s/δ, x_o = 1; cylinder: R = D/(2·k)·ln(x_o), R_v = D/(2·δ)·ln(x_o), x_o = 1 + "
                "2·s/D"
            ),
            "p_a = φ·p_sat(t_a), at most p_sat(t_s)",
            ("g = max over z of (p_a − p_sat(t(z)))/(R_b/x_o + z·R_v); condensation begins at the z of the maximum"),
            "m_w = g·τ, x_w = m_w/(1000 kg/m³·V), V: volume of the insulation per bare area",
            "x_c = z·s (flat), x_c = D_o/2·(1 − x_o^(−z)) (cylinder)",
        ),
        assumptions=(
            "Steady state; the water stays where it condenses and does not change the insulation.",
            "Vapour moves by diffusion alone; the barrier has no holes.",
            "Saturation over ice below 0 °C.",
        ),
        limitations=(
            (
                "Joints, holes and supports let in more water than the whole sound surface: judge the barrier by its "
                "installed state."
            ),
            "Wet insulation conducts more heat, so the wet zone grows faster than computed.",
            "Open pores and gaps carry moist air by flow, which is not covered.",
        ),
        sources=(
            VAPOR,
            COVER,
        ),
        related=(
            "mechanical/H-5202",
            "mechanical/P-804",
            "mechanical/H-7302",
            "mechanical/H-3209",
        ),
        formula=_formula,
    )
)
