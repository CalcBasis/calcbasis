"""mechanical/T-2107 — membrane stress and radial growth of a liquid-filled tank shell."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, WATER, optional_zero, positive

CALC_ID = "mechanical/T-2107"

MEMBRANE = Source(
    title="Thin cylindrical shell under liquid pressure",
    license_status="own_derivation",
    note="Equilibrium of a half ring gives the hoop force p·r. Hooke's law gives the radial growth r·(σ_h − ν·σ_a)/E. A "
    "disturbance at the bottom edge dies out as e^(−β·z) with β = (3·(1 − ν²))^(1/4)/√(r·t), from the bending equation of "
    "a cylinder D·w'''' + E·t·w/r² = p.",
)


def _formula(v, ctx):
    r, t, e, nu = v["diameter"] * 500.0, v["thickness"], v["elastic_modulus"] * 1000.0, v["poisson_ratio"]
    head = v["liquid_level"] - v["elevation"]
    if head < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the point lies above the liquid level.",
            hint="elevation has to be at most liquid_level.",
        )
    weight = v["specific_gravity"] * WATER * GRAVITY / 1000.0  # kPa for each metre
    pressure = weight * head + v["gas_pressure"]
    hoop = pressure / 1000.0 * r / t
    axial = v["gas_pressure"] / 1000.0 * r / (2.0 * t) - v["vertical_load"] / t
    growth = r * (hoop - nu * axial) / e
    slope = weight * 1e-6 * r**2 / (e * t)
    beta = (3.0 * (1.0 - nu**2)) ** 0.25 / math.sqrt(r * t)
    result = {
        "hoop_stress": hoop,
        "axial_stress": axial,
        "radial_growth": growth,
        "wall_rotation": math.degrees(slope),
        "pressure": pressure,
        "hoop_force": pressure * r / 1000.0,
        "equivalent_stress": math.sqrt(hoop**2 - hoop * axial + axial**2),
        "decay_length": 1.0 / beta,
        "edge_zone": 3.0 / beta / 1000.0,
    }
    if v["elevation"] < 3.0 / beta / 1000.0:
        ctx.warn(
            "near_bottom",
            f"The bottom holds the shell up to about {3.0 / beta / 1000.0:.3g} m. There the real growth and hoop stress are "
            "smaller, and bending is added.",
        )
    if t > r / 100.0:
        ctx.warn("thick_wall", "The wall is thick for a membrane; see mechanical/V-2004.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hoop stress and radial growth of a tank shell",
        version="1.0.0",
        summary=(
            "Membrane stresses, radial displacement and rotation of a liquid-filled tank shell at any height, and the height up to "
            "which the bottom holds the shell."
        ),
        keywords=(
            "tank hoop stress",
            "radial displacement of tank shell",
            "tank bulging when filled",
            "shell rotation",
            "membrane stress tank",
            "罐壁环向应力",
            "罐壁径向位移",
            "储罐膨胀变形",
            "罐壁转角",
            "薄膜应力",
        ),
        inputs=(
            positive("diameter", "Diameter of the shell at mid-thickness.", "m", "D"),
            positive("thickness", "Thickness of the shell at this height.", "mm", "t"),
            positive("liquid_level", "Liquid level above the tank bottom.", "m", "H"),
            Param("elevation", "Height of the point above the tank bottom.", unit="m", symbol="z", hard_min=0.0),
            positive("specific_gravity", "Specific gravity of the liquid, water = 1.", None, "G", hard_max=20.0),
            optional_zero("gas_pressure", "Gauge pressure above the liquid.", "kPa", "p_0", "open to the air"),
            optional_zero(
                "vertical_load",
                "Compression in the shell from the weight above, for each length of the circumference.",
                "N/mm",
                "N_a",
                "weight not counted",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                default=200.0,
                default_reason="usual value for carbon steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="usual value for steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("hoop_stress", "Hoop stress.", "MPa", "σ_h"),
            Output("axial_stress", "Vertical stress, tension positive.", "MPa", "σ_a"),
            Output("equivalent_stress", "Equivalent stress by von Mises.", "MPa", "σ_v"),
            Output("radial_growth", "Outward displacement of the shell.", "mm", "w"),
            Output("wall_rotation", "Rotation of the shell out of the vertical.", "deg", "ψ"),
            Output("pressure", "Pressure on the shell.", "kPa", "p"),
            Output("hoop_force", "Hoop force for each length of height.", "N/mm", "N_h"),
            Output("decay_length", "Height over which an edge disturbance falls to 37 %.", "mm", "l_e"),
            Output("edge_zone", "Height up to which the bottom holds the shell.", "m", "z_e"),
        ),
        formulas=(
            "p = G·ρ_w·g·(H − z) + p_0, ρ_w = 1000 kg/m³, g = 9.80665 m/s²",
            "N_h = p·r, σ_h = N_h/t, r = D/2",
            "σ_a = p_0·r/(2·t) − N_a/t",
            "w = r·(σ_h − ν·σ_a)/E, ψ = G·ρ_w·g·r²/(E·t)",
            "σ_v = √(σ_h² − σ_h·σ_a + σ_a²)",
            "l_e = √(r·t)/(3·(1 − ν²))^(1/4), z_e = 3·l_e",
        ),
        assumptions=(
            "Thin elastic shell that is free to move at this height, away from the bottom, stiffening rings and steps in thickness.",
        ),
        limitations=(
            "Bending near the bottom, at nozzles and at changes of thickness is not included.",
            "The shell thickness for a code comes from mechanical/T-2001.",
        ),
        sources=(MEMBRANE,),
        related=("mechanical/T-2001", "mechanical/V-2001", "mechanical/V-2014"),
        formula=_formula,
    )
)
