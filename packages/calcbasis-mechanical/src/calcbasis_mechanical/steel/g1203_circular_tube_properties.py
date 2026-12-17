"""mechanical/G-1203 — section properties of a circular hollow section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1203"
STEEL_DENSITY = 7850.0  # kg/m³

MECHANICS = Source(
    title="Section properties of a circular ring (strength of materials)",
    license_status="public_domain",
    note="A = π(D² − d²)/4, I = π(D⁴ − d⁴)/64, plastic modulus (D³ − d³)/6, polar constant I_t = 2·I.",
)


def _formula(v, ctx):
    d_out, t = v["outside_diameter"], v["wall_thickness"]
    if 2.0 * t >= d_out:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall ({t:g} mm) is not smaller than the outside "
            f"radius ({d_out / 2.0:g} mm), so there is no bore. No result is returned.",
            hint="Check the wall thickness and its unit.",
        )
    d_in = d_out - 2.0 * t
    area = math.pi * (d_out**2 - d_in**2) / 4.0
    inertia = math.pi * (d_out**4 - d_in**4) / 64.0
    return {
        "area": area,
        "mass_per_length": area * STEEL_DENSITY / 1.0e6,
        "moment_of_inertia": inertia,
        "elastic_modulus": inertia / (d_out / 2.0),
        "plastic_modulus": (d_out**3 - d_in**3) / 6.0,
        "radius_of_gyration": math.sqrt(inertia / area),
        "torsion_constant": 2.0 * inertia,
        "torsion_modulus": 2.0 * inertia / (d_out / 2.0),
        "surface_area_per_length": math.pi * d_out / 1000.0,
        "inside_diameter": d_in,
        "diameter_to_thickness": d_out / t,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Circular hollow section properties",
        version="1.0.0",
        summary=(
            "Geometric properties of a round tube used as a structural member: area and mass, second moment of "
            "area, elastic and plastic section moduli, radius of gyration, torsion constant and torsional "
            "modulus, the outside surface per metre for painting, and the diameter-to-thickness ratio that "
            "section classification uses. The formulas are exact for any wall thickness."
        ),
        keywords=(
            "circular hollow section",
            "CHS",
            "round HSS",
            "tube section properties",
            "pipe column",
            "moment of inertia",
            "plastic modulus",
            "D/t ratio",
            "圆管截面",
            "圆钢管",
            "截面特性",
            "惯性矩",
            "截面模量",
            "塑性截面模量",
            "径厚比",
        ),
        inputs=(
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("wall_thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("moment_of_inertia", "Second moment of area about any diameter.", "mm**4", "I"),
            Output("elastic_modulus", "Elastic section modulus.", "mm**3", "W"),
            Output("plastic_modulus", "Plastic section modulus.", "mm**3", "W_pl"),
            Output("radius_of_gyration", "Radius of gyration.", "mm", "i"),
            Output("torsion_constant", "Torsion constant (polar second moment of area).", "mm**4", "I_t"),
            Output(
                "torsion_modulus",
                "Torsional section modulus: torque divided by it is the shear stress.",
                "mm**3",
                "W_t",
            ),
            Output("surface_area_per_length", "Outside surface per metre of length.", "m**2/m", "A_L"),
            Output("diameter_to_thickness", "D/t, used for section classification.", "1", intermediate=True),
            Output("inside_diameter", "Inside diameter D − 2·t.", "mm", "d", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "d = D − 2·t",
            "A = π·(D² − d²)/4",
            "I = π·(D⁴ − d⁴)/64",
            "W = I/(D/2)",
            "W_pl = (D³ − d³)/6",
            "i = √(I/A)",
            "I_t = 2·I;   W_t = 2·W",
            "A_L = π·D",
        ),
        assumptions=("Concentric circular outline with a uniform wall.",),
        limitations=(
            "Gross properties: no reduction for local buckling of a thin wall.",
            "Nominal dimensions; mill tolerances on the wall are not deducted.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1202", "mechanical/P-105", "mechanical/G-1403", "mechanical/G-1401"),
        formula=_formula,
    )
)
