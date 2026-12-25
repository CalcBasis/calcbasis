"""mechanical/Q-6110 — duct size for the least transport velocity of dust."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EPA_DUCTS

CALC_ID = "mechanical/Q-6110"


FT_PER_MIN = 0.00508  # m/s
VELOCITIES = {  # ft/min; the upper end where the source gives a range
    "gas_or_very_fine_light_dust": 2000.0,
    "fine_dry_dust_or_powder": 3000.0,
    "average_industrial_dust": 3500.0,
    "coarse_dust": 4500.0,
    "heavy_or_moist_dust": 4500.0,
    "aluminium_dust_coarse": 4000.0,
    "brass_turnings": 4000.0,
    "cast_iron_boring_dust": 4000.0,
    "clay_dust": 3500.0,
    "coal_dust_powdered": 4000.0,
    "cocoa_dust": 3000.0,
    "flour_dust": 5000.0,
    "grain_dust": 3000.0,
    "lead_dust": 4000.0,
    "limestone_dust": 3500.0,
    "magnesium_dust_coarse": 3000.0,
    "metal_turnings": 5000.0,
    "plastics_dust_buffing": 3000.0,
    "rubber_dust_fine": 2500.0,
    "rubber_dust_coarse": 4000.0,
    "silica_dust": 4500.0,
    "soap_dust": 3000.0,
    "soapstone_dust": 3000.0,
    "spray_paint": 2000.0,
    "starch_dust": 3000.0,
    "stone_dust": 3500.0,
    "tobacco_dust": 3500.0,
}


def _formula(v, ctx):
    kind = v["material"]
    if (kind == "other") == (v["transport_velocity"] is None):
        raise CalcError(
            "missing_input" if kind == "other" else "invalid_value",
            f"{CALC_ID}: give a material of the list or a transport velocity, not both.",
            hint="With the material other give transport_velocity.",
        )
    least = v["transport_velocity"] if kind == "other" else VELOCITIES[kind] * FT_PER_MIN
    if kind == "heavy_or_moist_dust":
        ctx.warn(
            "open_ended", "The source asks for more than 22.9 m/s with heavy or moist dust and names no upper value."
        )
    flow = v["flow"] / 3600.0
    largest = math.sqrt(4.0 * flow / (math.pi * least))
    size = largest if v["duct_diameter"] is None else v["duct_diameter"] / 1000.0
    area = math.pi / 4.0 * size**2
    velocity = flow / area
    if velocity < least * (1.0 - 1e-9):
        ctx.warn("dust_settles", "The duct is too wide: dust will settle in it.")
    if velocity > 30.5:
        ctx.warn("fast", "Above about 30 m/s pressure loss, noise and wear grow quickly.")
    return {
        "least_velocity": least,
        "largest_diameter": 1000.0 * largest,
        "velocity": velocity,
        "velocity_pressure": 0.5 * v["density"] * velocity**2,
        "velocity_ratio": velocity / least,
        "least_flow": 3600.0 * area * least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Duct size for the least transport velocity of dust",
        version="1.0.0",
        summary="Largest round duct that still carries a dust without settling, from the air flow and the least transport velocity of the material, with the velocity and velocity pressure in the duct chosen and the least flow it can carry.",
        keywords=(
            "minimum transport velocity",
            "dust duct diameter",
            "conveying velocity",
            "dust collection duct",
            "最低输送风速",
            "除尘风管管径",
            "粉尘沉积",
            "风管风速",
        ),
        inputs=(
            Param("flow", "Air flow in the duct.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "material",
                "Kind of dust. Leave it out and give the velocity instead for others.",
                kind="choice",
                choices=(
                    "gas_or_very_fine_light_dust",
                    "fine_dry_dust_or_powder",
                    "average_industrial_dust",
                    "coarse_dust",
                    "heavy_or_moist_dust",
                    "aluminium_dust_coarse",
                    "brass_turnings",
                    "cast_iron_boring_dust",
                    "clay_dust",
                    "coal_dust_powdered",
                    "cocoa_dust",
                    "flour_dust",
                    "grain_dust",
                    "lead_dust",
                    "limestone_dust",
                    "magnesium_dust_coarse",
                    "metal_turnings",
                    "plastics_dust_buffing",
                    "rubber_dust_fine",
                    "rubber_dust_coarse",
                    "silica_dust",
                    "soap_dust",
                    "soapstone_dust",
                    "spray_paint",
                    "starch_dust",
                    "stone_dust",
                    "tobacco_dust",
                    "other",
                ),
                required=False,
                default="other",
                default_reason="velocity given",
            ),
            Param(
                "transport_velocity",
                "Least velocity that carries the dust, for the material other.",
                unit="m/s",
                symbol="u_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_diameter",
                "Inner diameter of the duct chosen.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C and 101.325 kPa",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("least_velocity", "Least velocity that carries the dust.", "m/s", "u_min"),
            Output("largest_diameter", "Largest diameter that keeps this velocity.", "mm", "D_max"),
            Output("velocity", "Velocity in the duct chosen, or in the largest one.", "m/s", "u_t"),
            Output("velocity_pressure", "Velocity pressure at this velocity.", "Pa", "p_v"),
            Output("velocity_ratio", "Velocity over the least one.", "1", "r_u"),
            Output("least_flow", "Least flow that keeps the duct chosen clear.", "m**3/h", "Q_min"),
        ),
        formulas=(
            "D_max = √[4·Q/(π·u_min)]",
            "u_t = Q/(π/4·D²), p_v = ρ/2·u_t²",
            "Q_min = π/4·D²·u_min",
        ),
        assumptions=(
            "The load of dust is light, so it does not change the density of the stream.",
            "Where the source gives a range the upper end is used.",
        ),
        limitations=(
            "Dense phase conveying and pipes for granules follow other rules.",
            "Explosive dusts need further measures against ignition.",
        ),
        sources=(EPA_DUCTS,),
        related=(
            "mechanical/Q-6109",
            "mechanical/Q-6104",
            "mechanical/Q-6105",
            "mechanical/S-6002",
        ),
        formula=_formula,
    )
)
