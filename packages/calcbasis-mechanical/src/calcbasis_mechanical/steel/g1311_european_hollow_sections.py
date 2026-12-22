"""mechanical/G-1311 — European hot-finished and cold-formed hollow sections: properties from size and wall."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1202_box_section_properties import properties

CALC_ID = "mechanical/G-1311"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
DENSITY = 7850.0

GEOMETRY = Source(
    title="Section properties of rounded rectangular and circular tubes, own derivation",
    license_status="own_derivation",
    note="Exact geometry of the outline; torsion constant from Bredt's formula plus the wall term.",
)
TABLES = Source(
    title="Section tables of Murray Steel Products and voestalpine for EN 10219, and of the package eurocodepy 2027.1.0 for "
    "hot-finished sections",
    license_status="method_cited",
    note="Used only to find and check the corner radii, read on 2026-12-22. With 2.0, 2.5 and 3.0 times the wall outside "
    "and one wall less inside, 51 cold-formed sizes agree with the printed area, second moment, plastic modulus and "
    "torsion constant. With 1.5 and 1.0 times the wall, 248 hot-finished sizes agree within 0.5 %, the torsion "
    "modulus included. The standards "
    "EN 10210-2 and EN 10219-2 themselves were not read.",
)


def corner_radii(process: str, t: float) -> tuple[float, float]:
    """Outside and inside corner radius used for the section tables, in mm."""
    if process == "hot_finished":
        return 1.5 * t, 1.0 * t
    k = 2.0 if t <= 6.0 else 2.5 if t <= 10.0 else 3.0
    return k * t, (k - 1.0) * t


def _formula(v, ctx):
    h, t = v["depth"], v["wall_thickness"]
    shape = v["shape"]
    b = v["width"]
    if shape == "rectangular" and b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a rectangular section needs its width. No result is returned.",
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
    if 2.0 * t >= min(h, b):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall leaves no opening in the section. No result is returned.",
            hint="Check the outside dimensions and the wall thickness.",
        )
    if shape == "circular":
        d = h - 2.0 * t
        area = math.pi / 4.0 * (h * h - d * d)
        inertia = math.pi / 64.0 * (h**4 - d**4)
        plastic = (h**3 - d**3) / 6.0
        ro = 0.0
        out = {
            "inertia_y": inertia,
            "inertia_z": inertia,
            "plastic_modulus_y": plastic,
            "plastic_modulus_z": plastic,
            "torsion_constant": 2.0 * inertia,
            "torsion_modulus": 4.0 * inertia / h,
        }
        surface = math.pi * h
    else:
        ro, ri = corner_radii(v["process"], t)
        if 2.0 * ro > min(h, b):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the corner radius of {ro:g} mm does not fit in this section. No result is returned.",
                hint="Check the wall thickness; for unusual radii use mechanical/G-1202.",
            )
        p = properties(h, b, t, t, ro, ri)
        area = p["area"]
        out = {
            "inertia_y": p["moment_of_inertia_x"],
            "inertia_z": p["moment_of_inertia_y"],
            "plastic_modulus_y": p["plastic_modulus_x"],
            "plastic_modulus_z": p["plastic_modulus_y"],
            "torsion_constant": p["torsion_constant"],
            "torsion_modulus": p["torsion_constant"] / (t + 2.0 * p["enclosed_area"] / p["midline_perimeter"]),
        }
        out["outer_corner_radius"], out["inner_corner_radius"] = ro, ri
        surface = 2.0 * (h + b) - (8.0 - 2.0 * math.pi) * ro
    if h < b:
        ctx.warn("depth_below_width", "The depth is less than the width, so y is the weak axis here.")
    out |= {
        "area": area,
        "mass_per_length": area * DENSITY / 1e6,
        "elastic_modulus_y": out["inertia_y"] / (h / 2.0),
        "elastic_modulus_z": out["inertia_z"] / (b / 2.0),
        "gyration_radius_y": math.sqrt(out["inertia_y"] / area),
        "gyration_radius_z": math.sqrt(out["inertia_z"] / area),
        "shear_area": 2.0 * area / math.pi if shape == "circular" else area * h / (b + h),
        "surface_per_length": surface / 1e3,
        "slenderness": h / t if shape == "circular" else (max(h, b) - 3.0 * t) / t,
    }
    return {k: value * SCALE.get(k, 1.0) for k, value in out.items()}


SCALE = {
    "area": 1e-2,
    "shear_area": 1e-2,
    "inertia_y": 1e-4,
    "inertia_z": 1e-4,
    "torsion_constant": 1e-4,
    "elastic_modulus_y": 1e-3,
    "elastic_modulus_z": 1e-3,
    "plastic_modulus_y": 1e-3,
    "plastic_modulus_z": 1e-3,
    "torsion_modulus": 1e-3,
    "gyration_radius_y": 1e-1,
    "gyration_radius_z": 1e-1,
}

register(
    Calculation(
        id=CALC_ID,
        name="European hollow sections SHS, RHS and CHS: section properties (hot finished, cold formed)",
        version="1.0.0",
        summary=(
            "Section properties of a square, rectangular or circular hollow section from its outside size and wall, with the "
            "corner radii that the European section tables use for hot-finished and cold-formed tubes."
        ),
        keywords=(
            "SHS section properties",
            "RHS 200x100x8 properties",
            "CHS section properties",
            "EN 10219 cold formed hollow section",
            "EN 10210 hot finished hollow section",
            "corner radius hollow section",
            "tube torsion constant",
            "欧标 方管 矩形管",
            "空心型钢 截面特性",
            "冷成型 热成型 方矩管",
            "圆管 截面特性",
        ),
        inputs=(
            Param("shape", "Shape of the section.", kind="choice", choices=("square", "rectangular", "circular")),
            Param(
                "process",
                "hot_finished (EN 10210) or cold_formed (EN 10219). It sets the corner radii; a circular section does not "
                "depend on it.",
                kind="choice",
                choices=("hot_finished", "cold_formed"),
            ),
            Param("depth", "Outside depth, or outside diameter.", unit="mm", symbol="h", **_POS),
            Param("width", "Outside width of a rectangular section.", unit="mm", symbol="b", required=False, **_POS),
            Param("wall_thickness", "Nominal wall thickness.", unit="mm", symbol="t", **_POS),
        ),
        outputs=(
            Output("area", "Area of the section.", "cm^2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("inertia_y", "Second moment of area, bending in the direction of the depth.", "cm^4", "I_y"),
            Output("elastic_modulus_y", "Elastic modulus about the same axis.", "cm^3", "W_el,y"),
            Output("plastic_modulus_y", "Plastic modulus about the same axis.", "cm^3", "W_pl,y"),
            Output("gyration_radius_y", "Radius of gyration about the same axis.", "cm", "i_y"),
            Output("inertia_z", "Second moment of area, bending in the direction of the width.", "cm^4", "I_z"),
            Output("elastic_modulus_z", "Elastic modulus about the same axis.", "cm^3", "W_el,z"),
            Output("plastic_modulus_z", "Plastic modulus about the same axis.", "cm^3", "W_pl,z"),
            Output("gyration_radius_z", "Radius of gyration about the same axis.", "cm", "i_z"),
            Output("torsion_constant", "Torsion constant.", "cm^4", "I_t"),
            Output("torsion_modulus", "Torsion modulus.", "cm^3", "W_t"),
            Output("shear_area", "Shear area for a load along the depth.", "cm^2", "A_v"),
            Output("surface_per_length", "Outside surface per metre of length.", "m^2/m", "A_L"),
            Output("outer_corner_radius", "Outside corner radius used.", "mm", "r_o"),
            Output("inner_corner_radius", "Inside corner radius used.", "mm", "r_i"),
            Output(
                "slenderness",
                "Wall slenderness for the section class: d/t, or (larger side − 3t)/t.",
                "1",
                "λ_w",
                intermediate=True,
            ),
        ),
        formulas=(
            "r_o = 1.5·t, r_i = 1.0·t (hot finished)",
            "r_o = 2.0·t, 2.5·t, 3.0·t for t ≤ 6, t ≤ 10, t > 10 mm; r_i = r_o − t (cold formed)",
            "A = 2·t·(b + h − 2·t) − (4 − π)·(r_o² − r_i²)",
            "I_t = 4·A_m²·t/p + p·t³/3",
            "W_t = I_t/(t + 2·A_m/p)",
            "A_v = A·h/(b + h) (square, rectangular), A_v = 2·A/π (circular)",
            "A = π·(d² − d_i²)/4, I = π·(d⁴ − d_i⁴)/64, W_pl = (d³ − d_i³)/6 (circular)",
        ),
        assumptions=("Nominal dimensions and uniform wall.", "The weld seam is not counted."),
        limitations=(
            "Any size is accepted. Check with the supplier that it is made.",
            "Real corner radii may differ from the nominal ones, for cold-formed tubes by up to 20 %.",
            "Gross properties. Effective widths of slender walls are not included.",
        ),
        sources=(GEOMETRY, TABLES),
        related=("mechanical/G-1202", "mechanical/G-1203", "mechanical/G-1103", "mechanical/G-1215"),
        formula=_formula,
    )
)
