"""mechanical/T-9002 — buried horizontal tank: cover and safety against floating."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, WATER, optional_zero, positive
from ._yard import FOOT, INCH, cfr1910

CALC_ID = "mechanical/T-9002"
# Smallest earth cover and smallest slab, in mm, for each kind of surface.
COVER = {
    "no_traffic_earth": (2.0 * FOOT * 1000.0, 0.0),
    "no_traffic_slab": (1.0 * FOOT * 1000.0, 4.0 * INCH),
    "traffic_earth": (3.0 * FOOT * 1000.0, 0.0),
    "traffic_concrete": (18.0 * INCH, 6.0 * INCH),
    "traffic_asphalt": (18.0 * INCH, 8.0 * INCH),
}


def _formula(v, ctx):
    d, length, cover = v["diameter"], v["length"], v["earth_cover"] / 1000.0
    earth, slab = COVER[v["surface"]]
    paving = v["slab_thickness"]
    if v["earth_cover"] < earth * (1.0 - 1e-9) or paving < slab * (1.0 - 1e-9):
        ctx.warn(
            "cover_too_thin",
            f"This surface needs at least {earth:.0f} mm of earth"
            + (f" and a slab of {slab:.0f} mm." if slab else "."),
        )
    if v["dry_density"] > v["wet_density"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the dry soil is heavier than the soaked soil.",
            hint="wet_density is the density with all pores full of water.",
        )
    volume = math.pi / 4.0 * d**2 * length
    # Heights over the bottom of the tank.
    top, ground = d, d + cover
    water = ground - v["water_depth"]
    level = min(max(water, 0.0), d)
    if level >= d:
        wet = volume
    else:
        half = math.acos(1.0 - 2.0 * level / d)
        wet = length * d**2 / 4.0 * (half - math.sin(half) * math.cos(half))
    lift = WATER * wet * GRAVITY / 1000.0
    # Soil straight above the tank: a block down to the axis minus the upper half of the tank.
    # Below the water level it counts with its density in water.

    def above(z):
        """Soil volume straight above the tank and below the height z."""
        if z <= d / 2.0:
            return 0.0
        y = min(z, top) - d / 2.0
        r = d / 2.0
        circle = y * math.sqrt(max(r * r - y * y, 0.0)) + r * r * math.asin(min(y / r, 1.0))
        return length * (d * (z - d / 2.0) - circle)

    under = above(min(max(water, 0.0), ground))
    soil = ((above(ground) - under) * v["dry_density"] + under * (v["wet_density"] - WATER)) * GRAVITY / 1000.0
    slab_weight = v["concrete_density"] * d * length * paving / 1000.0 * GRAVITY / 1000.0
    dead = v["deadman_volume"] * (v["concrete_density"] - WATER) * GRAVITY / 1000.0
    empty = v["tank_mass"] * GRAVITY / 1000.0
    hold = empty + soil + slab_weight + dead
    needed = v["safety_factor"] * lift
    if hold < needed * (1.0 - 1e-9):
        ctx.warn("tank_floats", "The empty tank is not safe against floating. Add cover, a slab or hold-down blocks.")
    result = {
        "utilization": 100.0 * needed / hold,
        "buoyancy": lift,
        "holding_weight": hold,
        "soil_weight": soil,
        "slab_weight": slab_weight,
        "deadman_weight": dead,
        "extra_concrete": max(needed - hold, 0.0) * 1000.0 / ((v["concrete_density"] - WATER) * GRAVITY),
        "least_cover": earth,
        "least_slab": slab,
        "volume": volume,
    }
    if lift > 0.0:
        result["safety"] = hold / lift
    if v["straps"] is not None:
        result["strap_force"] = max(v["safety_factor"] * lift - empty - soil - slab_weight, 0.0) / (2.0 * v["straps"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Buried tank: safety against floating and earth cover",
        version="1.0.0",
        summary="Checks whether an empty buried horizontal tank stays down when ground water rises, with earth cover, slab and hold-down blocks, and gives the smallest cover of 29 CFR 1910.106.",
        keywords=(
            "underground tank buoyancy",
            "buried tank flotation",
            "hold-down straps underground tank",
            "deadman anchor tank",
            "earth cover underground tank",
            "埋地油罐抗浮",
            "埋地罐覆土厚度",
            "地下储罐上浮",
        ),
        inputs=(
            positive("diameter", "Outside diameter of the tank.", "m", "D"),
            positive("length", "Length of the tank.", "m", "L"),
            positive("tank_mass", "Mass of the empty tank.", "kg", "m_t"),
            positive("earth_cover", "Earth between tank and slab or surface.", "mm", "h_e"),
            Param(
                "surface",
                "Surface above the tank: with or without traffic, earth only or with a slab.",
                kind="choice",
                choices=tuple(COVER),
                default="no_traffic_earth",
                default_reason="open ground without vehicles",
            ),
            optional_zero("slab_thickness", "Thickness of the slab over the tank.", "mm", "h_s", "no slab"),
            optional_zero(
                "water_depth",
                "Depth of the ground water below the top of the earth.",
                "m",
                "z_w",
                "flooded up to the surface",
            ),
            positive(
                "dry_density",
                "Density of the soil above the ground water.",
                "kg/m**3",
                "ρ_d",
                required=False,
                default=1700.0,
                default_reason="usual value for loose sand and gravel",
                hard_max=3000.0,
            ),
            Param(
                "wet_density",
                "Density of the soaked soil, with the water in it.",
                unit="kg/m**3",
                symbol="ρ_w",
                default=1900.0,
                default_reason="usual low value for soaked sand and gravel",
                hard_min=1000.0,
                hard_max=3000.0,
            ),
            optional_zero(
                "deadman_volume", "Volume of concrete that the straps hold down.", "m**3", "V_c", "no hold-down blocks"
            ),
            Param(
                "concrete_density",
                "Density of the concrete.",
                unit="kg/m**3",
                symbol="ρ_c",
                default=2400.0,
                default_reason="usual value for reinforced concrete",
                hard_min=1100.0,
                hard_max=5000.0,
            ),
            Param(
                "safety_factor",
                "Safety against floating.",
                symbol="S",
                default=1.2,
                default_reason="common choice in practice, not from a code",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive(
                "straps", "Number of straps over the tank.", None, "n", required=False, whole=True, hard_max=100.0
            ),
        ),
        outputs=(
            Output("utilization", "Uplift with its factor over the weight.", "percent", "η"),
            Output("safety", "Weight over uplift.", "1", "S_f"),
            Output("buoyancy", "Uplift of the empty tank.", "kN", "F_b"),
            Output("holding_weight", "Weight that holds the tank down.", "kN", "W"),
            Output("soil_weight", "Weight of the soil straight above, in water where it is flooded.", "kN", "W_e"),
            Output("slab_weight", "Weight of the slab above the tank.", "kN", "W_s"),
            Output("deadman_weight", "Weight of the blocks in water.", "kN", "W_c"),
            Output("extra_concrete", "Concrete below water still to add.", "m**3", "ΔV"),
            Output("strap_force", "Force in each leg of a strap.", "kN", "T"),
            Output("least_cover", "Smallest earth cover for this surface.", "mm", "h_min"),
            Output("least_slab", "Smallest slab for this surface.", "mm", "h_smin"),
            Output("volume", "Outside volume of the tank.", "m**3", "V"),
        ),
        formulas=(
            "V = π/4·D²·L, F_b = 1000·g·V_wet, V_wet = part of V below the ground water",
            "W_e = g·[ρ_d·V_1 + (ρ_w − 1000)·V_2], V_1 + V_2 = D·L·(h_e + D/2) − π/8·D²·L above and below the ground water",
            "W_s = ρ_c·g·D·L·h_s, W_c = (ρ_c − 1000)·g·V_c, W = m_t·g + W_e + W_s + W_c",
            "S_f = W/F_b, η = S·F_b/W, ΔV = (S·F_b − W)/((ρ_c − 1000)·g), not below 0",
            "T = (S·F_b − m_t·g − W_e − W_s)/(2·n), not below 0",
        ),
        assumptions=(
            "The tank is empty. Its heads are flat.",
            "Only the soil straight above the tank counts. Friction on the sides of this block is left out, on the safe side.",
            "The slab lies above the ground water and only its part above the tank counts. The blocks lie below it.",
        ),
        limitations=(
            "The cover follows the rule of the United States for workplaces. The slab must reach at least 1 ft (0.3 m) past the tank on all sides.",
            "The pressure of soil and water on the shell can buckle an empty tank. This is a separate check.",
            "While the pit is still open the soil does not hold the tank. Fill it with water or keep the pit dry.",
        ),
        sources=(
            cfr1910("(b)(3)(ii)", "Earth cover and slabs over underground tanks, with and without traffic."),
            Source(
                title="Balance of buoyancy and weight of a buried cylinder",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Archimedes and plain geometry, checked by numerical integration.",
            ),
        ),
        related=("mechanical/T-9001", "mechanical/V-1012", "mechanical/T-5205"),
        formula=_formula,
    )
)
