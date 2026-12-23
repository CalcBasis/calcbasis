"""mechanical/T-1003 — volume in a tank at a given level, with bottom slope and growth of the shell."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, WATER, courses, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-1003"


def _formula(v, ctx):
    d, level = v["diameter"], v["liquid_level"]
    radius, area = d / 2.0, plan_area(d)
    height = sum(row["height"] for row in v["courses"])
    if level > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid stands above the shell of {height:g} m.",
            hint="Check the heights of the courses and the level.",
        )
    cone = radius * v["bottom_slope"]
    if v["bottom_shape"] == "up" and cone > level:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid does not cover the centre of the bottom, which is {cone:.4g} m high.",
            hint="The formula needs a level above the cone of the bottom.",
        )
    sign = {"flat": 0.0, "up": -1.0, "down": 1.0}[v["bottom_shape"]]
    density = WATER * v["specific_gravity"]
    # Hoop growth of each course: integral of (level - z)/t over the wetted height of the course.
    low, wet = 0.0, 0.0
    for row in v["courses"]:
        top = min(level, low + row["height"])
        if top <= low:
            break
        wet += ((level - low) ** 2 - (level - top) ** 2) / 2.0 / (row["thickness"] / 1000.0)
        low += row["height"]
    growth = 2.0 * math.pi * density * GRAVITY * radius**3 / (v["elastic_modulus"] * 1e6) * wet
    heat = 2.0 * v["expansion_coefficient"] * v["temperature_difference"]
    cylinder = area * level
    bottom = sign * area * cone / 3.0
    displaced = v["roof_mass"] * 1000.0 / density
    volume = (cylinder + bottom) * (1.0 + heat) + growth - displaced
    return {
        "volume": volume,
        "cylinder_volume": cylinder,
        "bottom_volume": bottom,
        "pressure_growth": growth,
        "thermal_growth": (cylinder + bottom) * heat,
        "roof_displacement": displaced,
        "volume_per_millimetre": area * (1.0 + heat),
        "liquid_mass": volume * density / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Volume of liquid in a tank at a given level",
        version="1.0.0",
        summary="Volume of liquid in an upright storage tank from the gauged level, with a sloped bottom, the growth of the shell under pressure and heat, and the liquid that a floating roof pushes aside.",
        keywords=(
            "tank strapping table",
            "tank calibration volume",
            "tank gauging level to volume",
            "litres per millimetre of tank",
            "储罐容积表",
            "液位换算体积",
            "每毫米容积",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the empty tank.", "m", "D"),
            positive("liquid_level", "Level above the foot of the shell.", "m", "h"),
            courses(),
            Param(
                "specific_gravity",
                "Specific gravity of the liquid.",
                symbol="G",
                default=1.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "bottom_shape",
                "Bottom: flat, cone with its centre up, or cone with its centre down.",
                kind="choice",
                choices=("flat", "up", "down"),
                default="flat",
                default_reason="no slope given",
            ),
            optional_zero("bottom_slope", "Rise of the bottom over its run.", None, "s", "flat bottom", hard_max=0.5),
            optional_zero("roof_mass", "Mass of a floating roof that swims on the liquid.", "t", "m_r", "fixed roof"),
            Param(
                "temperature_difference",
                "Shell temperature above the one at which the diameter was measured.",
                unit="delta_degC",
                symbol="ΔT",
                default=0.0,
                default_reason="shell at the reference temperature",
                hard_min=-200.0,
                hard_max=300.0,
            ),
            Param(
                "expansion_coefficient",
                "Linear thermal expansion of the shell.",
                unit="1/K",
                symbol="α",
                default=1.2e-5,
                default_reason="usual value for carbon steel",
                hard_min=0.0,
                hard_max=1e-4,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the shell.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="usual value for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume", "Volume of the liquid.", "m**3", "V"),
            Output("cylinder_volume", "Plain cylinder up to the level.", "m**3", "V_0"),
            Output("bottom_volume", "Change from the slope of the bottom.", "m**3", "V_b"),
            Output("pressure_growth", "Change from the pressure on the shell.", "m**3", "V_p"),
            Output("thermal_growth", "Change from the shell temperature.", "m**3", "V_T"),
            Output("roof_displacement", "Liquid pushed aside by the floating roof.", "m**3", "V_r"),
            Output("volume_per_millimetre", "Volume for one more millimetre of level.", "litre", "v_1"),
            Output("liquid_mass", "Mass of the liquid.", "t", "m"),
        ),
        formulas=(
            "V_0 = π/4·D²·h, V_b = ±π/4·D²·(s·D/2)/3, plus for a centre that lies lower",
            "V_p = 2·π·ρ·g·R³/E·Σ ∫(h − z)/t_i dz over the wetted courses, R = D/2, ρ = 1000·G",
            "V_T = 2·α·ΔT·(V_0 + V_b), V_r = m_r/ρ",
            "V = V_0 + V_b + V_p + V_T − V_r, v_1 = π/4·D²·(1 + 2·α·ΔT)·1 mm, m = ρ·V",
        ),
        assumptions=(
            "The level is measured from the foot of the shell. Diameter and thickness are inside values of the empty tank.",
            "Each ring of the shell grows freely under the pressure at its height. The bottom holds the lowest part back, which this ignores.",
        ),
        limitations=(
            "This is the geometry of an ideal tank. For custody transfer a tank has to be calibrated by measurement, with its real ovality, tilt and inner parts.",
            "The mass of a floating roof counts only while the roof swims freely.",
        ),
        sources=(
            Source(
                title="Volume of a cylinder and a cone, and membrane growth of a thin cylinder under liquid pressure",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Derived from geometry and from the hoop stress p·R/t; checked by numerical integration.",
            ),
        ),
        related=("mechanical/T-1001", "mechanical/T-1004", "mechanical/T-2107"),
        formula=_formula,
    )
)
