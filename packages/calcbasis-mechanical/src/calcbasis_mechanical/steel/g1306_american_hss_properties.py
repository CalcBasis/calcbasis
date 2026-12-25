"""mechanical/G-1306 — American hollow structural sections (HSS) and pipe: properties from size and nominal wall."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1202_box_section_properties import properties

CALC_ID = "mechanical/G-1306"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
DENSITY = 7850.0

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    section="B4.1b, B4.2, G4 and commentary H3.1 (C-H3-1, C-H3-3)",
    note="Design wall thickness: 0.93 times the nominal wall, or the nominal wall for ASTM A1085 and A1065. "
    "Clear side length and shear area, and the torsion constant C of the commentary, which assumes 2·t "
    "for the corners. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
ATLAS = Source(
    title="ASTM A1085 properties chart and HSS section properties, A500 squares",
    publisher="Atlas Tube",
    url="https://www.atlastube.com/wp-content/uploads/2018/02/ASTM-A1085-Properties-Chart-PRG.pdf",
    license_status="method_cited",
    note="Read as extracted text on 2026-12-22, only to find and check the corner radii. With 2·t outside and 1·t inside, "
    "seven A1085 sizes agree with the printed area, second moment and plastic modulus within 0.3 % and with J within 0.7 %.",
)
GEOMETRY = Source(
    title="Section properties of rounded rectangular and circular tubes, own derivation",
    license_status="own_derivation",
    note="Exact geometry of the outline; torsion constant from Bredt's formula plus the wall term.",
)
FACTOR = {"A500": 0.93, "A1085": 1.0, "A1065": 1.0, "A53": 0.93}


def _formula(v, ctx):
    h, b, shape = v["depth"], v["width"], v["shape"]
    if shape == "rectangular" and b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a rectangular section needs its width.",
            hint="Give width, or choose shape = square.",
        )
    if shape != "rectangular":
        if b is not None and abs(b - h) > 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a {shape} section has one outside dimension, but depth and width differ.",
                hint="Leave width out, or choose shape = rectangular.",
            )
        b = h
    if v["standard"] == "A53" and shape != "round":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: ASTM A53 is a standard for round pipe.",
            hint="Choose shape = round, or another standard.",
        )
    t = FACTOR[v["standard"]] * v["nominal_wall"]
    if (2.0 if shape == "round" else 4.0) * t >= min(h, b):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too thick for this size.",
            hint="Check the outside dimensions and the wall thickness.",
        )
    if shape == "round":
        d = h - 2.0 * t
        area = math.pi / 4.0 * (h * h - d * d)
        ix = iy = math.pi / 64.0 * (h**4 - d**4)
        zx = zy = (h**3 - d**3) / 6.0
        j, c = 2.0 * ix, 4.0 * ix / h
        shear, surface = area / 2.0, math.pi * h
        out = {"diameter_ratio": h / t}
    else:
        p = properties(h, b, t, t, 2.0 * t, t)
        area, ix, iy = p["area"], p["moment_of_inertia_x"], p["moment_of_inertia_y"]
        zx, zy, j = p["plastic_modulus_x"], p["plastic_modulus_y"], p["torsion_constant"]
        c = 2.0 * (b - t) * (h - t) * t - 4.5 * (4.0 - math.pi) * t**3
        shear = 2.0 * (h - 3.0 * t) * t
        surface = 2.0 * (h + b) - (8.0 - 2.0 * math.pi) * 2.0 * t
        out = {"width_ratio": (b - 3.0 * t) / t, "depth_ratio": (h - 3.0 * t) / t}
        if h < b:
            ctx.warn("depth_below_width", "The depth is less than the width, so x is the weak axis here.")
    return out | {
        "design_wall": t,
        "area": area / 1e2,
        "mass_per_length": area * DENSITY / 1e6,
        "inertia_x": ix / 1e4,
        "elastic_modulus_x": 2.0 * ix / h / 1e3,
        "plastic_modulus_x": zx / 1e3,
        "gyration_radius_x": math.sqrt(ix / area) / 10.0,
        "inertia_y": iy / 1e4,
        "elastic_modulus_y": 2.0 * iy / b / 1e3,
        "plastic_modulus_y": zy / 1e3,
        "gyration_radius_y": math.sqrt(iy / area) / 10.0,
        "torsion_constant": j / 1e4,
        "torsion_modulus": c / 1e3,
        "shear_area": shear / 1e2,
        "surface_per_length": surface / 1e3,
        "shape_factor": zx * h / 2.0 / ix,
    }


register(
    Calculation(
        id=CALC_ID,
        name="American HSS and pipe: section properties with the design wall thickness (A500, A1085)",
        version="1.1.0",
        summary=(
            "Section properties of a square, rectangular or round HSS or a steel pipe from its outside size and nominal wall, "
            "with the design wall thickness of AISC 360."
        ),
        keywords=(
            "HSS section properties",
            "HSS 6x6x3/8 properties",
            "design wall thickness 0.93",
            "ASTM A500 rectangular tube properties",
            "ASTM A1085 HSS",
            "round HSS pipe section modulus",
            "HSS torsion constant C J",
            "美标 方管 矩形管 HSS",
            "HSS 设计壁厚",
            "美标 空心型钢 截面特性",
        ),
        inputs=(
            Param("shape", "Shape of the section.", kind="choice", choices=("square", "rectangular", "round")),
            Param(
                "standard",
                "Product standard. A500 and A53 take 0.93 of the nominal wall, A1085 and A1065 all of it.",
                kind="choice",
                choices=tuple(FACTOR),
            ),
            Param("depth", "Outside depth, or outside diameter.", unit="mm", symbol="H", **_POS),
            Param("width", "Outside width of a rectangular section.", unit="mm", symbol="B", required=False, **_POS),
            Param("nominal_wall", "Nominal wall thickness.", unit="mm", symbol="t_nom", **_POS),
        ),
        outputs=(
            Output("design_wall", "Design wall thickness.", "mm", "t"),
            Output("area", "Area of the section.", "cm^2", "A"),
            Output("mass_per_length", "Mass per metre of the section with the design wall.", "kg/m", "m"),
            Output("inertia_x", "Second moment of area, bending in the direction of the depth.", "cm^4", "I_x"),
            Output("elastic_modulus_x", "Elastic modulus about the same axis.", "cm^3", "S_x"),
            Output("plastic_modulus_x", "Plastic modulus about the same axis.", "cm^3", "Z_x"),
            Output("gyration_radius_x", "Radius of gyration about the same axis.", "cm", "r_x"),
            Output("inertia_y", "Second moment of area, bending in the direction of the width.", "cm^4", "I_y"),
            Output("elastic_modulus_y", "Elastic modulus about the same axis.", "cm^3", "S_y"),
            Output("plastic_modulus_y", "Plastic modulus about the same axis.", "cm^3", "Z_y"),
            Output("gyration_radius_y", "Radius of gyration about the same axis.", "cm", "r_y"),
            Output("torsion_constant", "Torsional constant.", "cm^4", "J"),
            Output("torsion_modulus", "HSS torsional constant for the shear stress.", "cm^3", "C"),
            Output("shear_area", "Shear area for a load along the depth.", "cm^2", "A_w"),
            Output("width_ratio", "Clear width over design wall.", "1", "b/t"),
            Output("depth_ratio", "Clear depth over design wall.", "1", "h/t"),
            Output("diameter_ratio", "Diameter over design wall.", "1", "D/t"),
            Output("surface_per_length", "Outside surface per metre of length.", "m^2/m", "A_L"),
            Output("shape_factor", "Plastic over elastic modulus.", "1", "Z/S", intermediate=True),
        ),
        formulas=(
            "t = 0.93·t_nom (A500, A53), t = t_nom (A1085, A1065)",
            "r_o = 2·t, r_i = t",
            "A = 2·t·(B + H − 2·t) − (4 − π)·(r_o² − r_i²)",
            "J = 4·A_m²·t/p + p·t³/3",
            "C = 2·(B − t)·(H − t)·t − 4.5·(4 − π)·t³",
            "b = B − 3·t, h = H − 3·t, A_w = 2·h·t",
            "A = π·(H² − H_i²)/4, J = 2·I, C = 2·J/H, A_w = A/2 (round)",
        ),
        assumptions=(
            "Uniform wall. A_m is the area inside the middle line of the wall and p its length.",
            "The delivered mass follows the nominal wall and is higher for A500.",
        ),
        limitations=(
            "Any size is accepted. Check with the supplier that it is made.",
            "Real corner radii reach up to three times the wall. The values here follow the usual tables.",
            "Gross properties. Effective widths of slender walls are not included.",
        ),
        sources=(AISC, ATLAS, GEOMETRY),
        related=("mechanical/G-1311", "mechanical/G-1202", "mechanical/G-3005", "mechanical/G-6401"),
        formula=_formula,
    )
)
