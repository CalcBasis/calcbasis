"""mechanical/H-5202 — vapour resistance needed for a barrier."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, saturation_pressure, scope_error, temperature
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

CALC_ID = "mechanical/H-5202"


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
    s = v["insulation_thickness"]
    volume = s / 1000.0 * (1.0 + (s / d if d is not None else 0.0))
    hours = v["life"] * 8766.0
    limit = v["water_limit"] * 1e6 * volume / hours

    def flux(barrier):
        return inward_vapor(vapor, surface, cold, barrier / wider, layer, CALC_ID)[0]

    free = flux(0.0)
    needed = 0.0
    if free > limit:
        low, high = 0.0, wider * vapor / limit
        for _ in range(80):
            middle = (low + high) / 2.0
            low, high = (middle, high) if flux(middle) > limit else (low, middle)
        needed = high
    out = {
        "barrier_resistance": needed,
        "flux_limit": limit,
        "flux_without": free,
        "water_without": free * hours / (1e6 * volume),
        "resistance_ratio": needed / (wider * layer),
    }
    if needed:
        out["barrier_permeance"] = 1.0 / needed
    else:
        ctx.warn("no_barrier", "The insulation alone is tight enough under these conditions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour barrier for cold insulation: resistance needed",
        version="1.0.0",
        summary=(
            "Resistance a vapour barrier on cold insulation needs so that the insulation takes up no more than a "
            "permitted share of water within its life."
        ),
        keywords=(
            "vapour barrier resistance required",
            "vapor retarder permeance cold insulation",
            "perm rating cold pipe",
            "moisture barrier cold storage",
            "insulation water content life",
            "防潮层蒸汽渗透阻",
            "保冷防潮层选择",
            "隔汽层所需阻力",
            "冷库隔汽层",
            "防潮层透湿率",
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
                "water_limit",
                "Volume of water over volume of insulation permitted at the end.",
                unit="1",
                symbol="x_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("life", "Time over which it may build up.", "year", "τ"),
        ),
        outputs=(
            Output("barrier_resistance", "Resistance needed.", "m**2*h*Pa/g", "R_b"),
            Output("barrier_permeance", "Largest permeance of the barrier.", "g/(m**2*h*Pa)", "W_b"),
            Output("flux_limit", "Vapour flux permitted per bare area.", "g/(m**2*h)", "g_m"),
            Output("flux_without", "Vapour flux without a barrier.", "g/(m**2*h)", "g_0"),
            Output(
                "water_without", "Share of water at the end without a barrier; it can pass 1 only on paper.", "1", "x_0"
            ),
            Output("resistance_ratio", "Resistance of the barrier over that of the insulation.", "1", "x_R"),
        ),
        formulas=(
            "g_m = x_m·1000 kg/m³·V/τ, V: volume of the insulation per bare area",
            "g(R_b) = max over z of (p_a − p_sat(t(z)))/(R_b/x_o + z·R_v) as in mechanical/H-5201",
            "g(R_b) = g_m, W_b = 1/R_b; R_b = 0 where g(0) ≤ g_m",
            "x_0 = g(0)·τ/(1000 kg/m³·V), x_R = R_b/(x_o·R_v)",
        ),
        assumptions=(
            "The conditions hold the whole time, and the water stays in the insulation.",
            "Vapour moves by diffusion alone.",
        ),
        limitations=(
            ("The value holds for the finished barrier with its joints: laboratory values of the foil are far better."),
            "Plants that warm up now and then dry out partly; that is left out, which is on the safe side.",
        ),
        sources=(
            VAPOR,
            COVER,
        ),
        related=(
            "mechanical/H-5201",
            "mechanical/H-7303",
            "mechanical/P-804",
        ),
        formula=_formula,
    )
)
