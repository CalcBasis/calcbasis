"""mechanical/X-6106 — size of a spray scrubber and its slurry tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive

CALC_ID = "mechanical/X-6106"


SIZE = own("Continuity and residence times", "Definitions of velocity, ratio of liquid to gas and residence time.")


def _formula(v, ctx):
    solids = [v[name] for name in ("solids_flow", "solids_time", "solids_share", "slurry_density")]
    if any(x is None for x in solids) and any(x is not None for x in solids):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the time of the solids needs solids_flow, solids_time, solids_share and slurry_density.",
            hint="Give all four or none.",
        )
    area = v["gas_flow"] / 3600.0 / v["gas_velocity"]
    diameter = math.sqrt(4.0 * area / math.pi)
    circulation = v["liquid_ratio"] / 1000.0 * v["gas_flow"]
    first = circulation * v["liquid_time"] / 60.0
    out = {
        "area": area,
        "diameter": diameter * 1000.0,
        "circulation": circulation,
        "pump_flow": circulation / v["pumps"],
        "spray_density": circulation / area,
        "contact_time": v["spray_height"] / v["gas_velocity"],
        "liquid_volume": first,
        "tank_volume": first,
    }
    if solids[0] is not None:
        out["solids_volume"] = solids[0] * solids[1] / (solids[2] * solids[3])
        out["tank_volume"] = max(first, out["solids_volume"])
    width = diameter if v["tank_diameter"] is None else v["tank_diameter"] / 1000.0
    out["tank_level"] = 4.0 * out["tank_volume"] / (math.pi * width**2)
    if out["tank_level"] > 3.0 * width:
        ctx.warn("tall_tank", "The slurry would stand higher than three diameters: take a wider tank.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Size of a spray scrubber: diameter, circulation and slurry tank",
        version="1.0.0",
        summary=(
            "Diameter of a spray tower from the gas velocity, the liquid pumped round, the time of the gas in the "
            "spray zone, and the volume and level of the slurry tank under it from the residence times of liquid "
            "and solids."
        ),
        keywords=(
            "FGD absorber diameter",
            "spray tower sizing",
            "slurry tank volume scrubber",
            "recirculation flow scrubber",
            "slurry residence time",
            "脱硫塔塔径",
            "空塔气速 脱硫塔",
            "浆液池容积",
            "循环浆液量",
            "浆液停留时间",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the conditions in the tower.", "m**3/h", "V_G"),
            positive("gas_velocity", "Gas velocity over the empty tower.", "m/s", "u"),
            positive("liquid_ratio", "Ratio of liquid to gas.", "L/m**3", "l"),
            positive("spray_height", "Height of the zone with spray.", "m", "h_S"),
            positive("liquid_time", "Time that the slurry stays in the tank between two rounds.", "min", "τ_L"),
            positive(
                "tank_diameter",
                "Inside diameter of the tank, when it differs from the tower.",
                "mm",
                "D_T",
                required=False,
            ),
            positive("solids_flow", "Solids that form, dry.", "kg/h", "m_P", required=False),
            positive("solids_time", "Time that the solids need to grow.", "h", "τ_S", required=False),
            Param(
                "solids_share",
                "Mass share of solids in the slurry.",
                symbol="w_S",
                hard_min=0.001,
                hard_max=0.6,
                required=False,
            ),
            positive("slurry_density", "Density of the slurry.", "kg/m**3", "ρ_S", required=False),
            Param(
                "pumps",
                "Pumps in operation.",
                symbol="n_P",
                whole=True,
                default=1,
                default_reason="total flow",
                hard_min=1,
                hard_max=20,
            ),
        ),
        outputs=(
            Output("area", "Cross-section of the tower.", "m**2", "A"),
            Output("diameter", "Inside diameter of the tower.", "mm", "D"),
            Output("circulation", "Slurry pumped round.", "m**3/h", "V_L"),
            Output("pump_flow", "Flow of one pump.", "m**3/h", "V_P"),
            Output("spray_density", "Slurry per cross-section.", "m/h", "B"),
            Output("contact_time", "Time of the gas in the spray zone.", "s", "τ_G"),
            Output("liquid_volume", "Tank volume for the time of the liquid.", "m**3", "V_1"),
            Output("solids_volume", "Tank volume for the time of the solids.", "m**3", "V_2"),
            Output("tank_volume", "Larger one of the two.", "m**3", "V_T"),
            Output("tank_level", "Level of the slurry in the tank.", "m", "h_T"),
        ),
        formulas=(
            "A = V_G/u, D = (4·A/π)^0.5",
            "V_L = l·V_G, V_P = V_L/n_P, B = V_L/A",
            "τ_G = h_S/u",
            "V_1 = V_L·τ_L",
            "V_2 = m_P·τ_S/(w_S·ρ_S)",
            "V_T = max(V_1, V_2), h_T = 4·V_T/(π·D_T²)",
        ),
        assumptions=(
            "The tower is empty and round, and gas and slurry are spread evenly.",
            "Without a tank diameter the tank is as wide as the tower.",
        ),
        limitations=(
            (
                "Velocity, ratio of liquid to gas and residence times come from the supplier or a plant that runs; no "
                "values are proposed here."
            ),
            "The mist eliminator sets its own limit for the gas velocity: mechanical/S-1003.",
            "Space above the slurry for foam and the gas inlet is not included.",
        ),
        sources=(SIZE,),
        related=(
            "mechanical/X-6103",
            "mechanical/X-6105",
            "mechanical/X-6107",
            "mechanical/X-4202",
        ),
        formula=_formula,
    )
)
