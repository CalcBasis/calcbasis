"""mechanical/P-501 — pressure wave speed in a liquid-filled elastic pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER

CALC_ID = "mechanical/P-501"

# Restraint factor c_1 for a thin-walled elastic pipe, as a function of Poisson's ratio.
RESTRAINTS = {
    "anchored_upstream_only": lambda nu: 1.0 - nu / 2.0,
    "anchored_throughout": lambda nu: 1.0 - nu**2,
    "expansion_joints_throughout": lambda nu: 1.0,
}

KORTEWEG = Source(
    title="Korteweg's wave speed formula with pipe restraint factors (Wylie and Streeter, Fluid Transients)",
    license_status="method_cited",
    note="a = √(K/ρ)/√(1 + (K/E)·(D/e)·c_1). For thin-walled pipe c_1 = 1 − ν/2 when anchored at the upstream end "
    "only, 1 − ν² when anchored against axial movement throughout, and 1 with expansion joints throughout.",
)


def _formula(v, ctx):
    k, e_mod = v["bulk_modulus"] * 1e9, v["elastic_modulus"] * 1e9
    ratio = v["inside_diameter"] / v["wall_thickness"]
    c1 = RESTRAINTS[v["restraint"]](v["poisson_ratio"])
    rigid = math.sqrt(k / v["density"])
    speed = rigid / math.sqrt(1.0 + k / e_mod * ratio * c1)
    if ratio < 25.0:
        ctx.warn(
            "thick_wall",
            f"D/e = {ratio:.1f} is below 25. The thin-wall restraint factors underestimate the stiffness of a "
            "thick wall, so the true wave speed is somewhat higher than this result.",
        )
    return {
        "wave_speed": speed,
        "rigid_pipe_wave_speed": rigid,
        "restraint_factor": c1,
        "diameter_to_thickness": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure wave speed in a liquid-filled pipe",
        version="1.0.0",
        summary=(
            "Speed of a pressure wave (water hammer wave) in a liquid-filled elastic pipe by Korteweg's formula, "
            "a = √(K/ρ)/√(1 + (K/E)·(D/e)·c_1), with the factor c_1 for how the pipe is restrained. The wave "
            "speed is the input to every surge estimate."
        ),
        keywords=(
            "water hammer wave speed",
            "pressure wave celerity",
            "Korteweg formula",
            "surge wave speed",
            "水锤波速",
            "压力波速",
            "波速计算",
        ),
        inputs=(
            Param(
                "bulk_modulus",
                "Bulk modulus of the liquid at operating temperature: about 2.2 GPa for water at 20 °C, 1.0 to "
                "1.7 GPa for oils. No default.",
                unit="GPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
            DIAMETER,
            Param(
                "wall_thickness",
                "Wall thickness of the pipe.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Young's modulus of the pipe wall: about 200 GPa for steel, 170 for ductile iron, 3 for PVC, "
                "0.8 to 1.1 for polyethylene (short-term). No default.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "restraint",
                "How the pipe is held against axial movement. No default; the three cases differ by up to "
                "about 10 % in the wall term.",
                kind="choice",
                choices=tuple(RESTRAINTS),
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the pipe wall.",
                symbol="ν",
                default=0.3,
                default_reason="steel; plastics are 0.38 to 0.46",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("wave_speed", "Pressure wave speed in the pipe.", "m/s", "a"),
            Output("rigid_pipe_wave_speed", "Speed of sound in the liquid, the limit for a rigid pipe.", "m/s", "a_0"),
            Output("restraint_factor", "Restraint factor.", "1", "c_1", intermediate=True),
            Output("diameter_to_thickness", "D/e.", "1", intermediate=True),
        ),
        formulas=(
            "a_0 = √(K/ρ)",
            "a = a_0/√(1 + (K/E)·(D/e)·c_1)",
            "c_1 = 1 − ν/2 (anchored upstream only); 1 − ν² (anchored throughout); 1 (expansion joints)",
        ),
        assumptions=(
            "Thin-walled, linearly elastic pipe of circular section, full of liquid with no free gas.",
            "The wall responds quasi-statically to the pressure wave.",
        ),
        limitations=(
            "Even a small fraction of free or released gas lowers the wave speed drastically; this is not modelled.",
            "Plastic pipe is viscoelastic: use the short-term (dynamic) modulus, and expect extra damping.",
            "Thick-walled pipe, lined pipe, tunnels and reinforced concrete need other factors.",
        ),
        sources=(KORTEWEG,),
        related=("mechanical/P-502", "mechanical/P-122"),
        formula=_formula,
    )
)
