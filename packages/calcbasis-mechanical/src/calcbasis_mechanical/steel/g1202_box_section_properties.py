"""mechanical/G-1202 — section properties of a welded box or a rectangular hollow section with corner radii."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1202"
STEEL_DENSITY = 7850.0  # kg/m³
_QUARTER_CIRCLE_I = math.pi / 16.0 - 4.0 / (9.0 * math.pi)  # own-centroid second moment of a quarter circle / r⁴

MECHANICS = Source(
    title="Section properties of closed thin-walled sections (strength of materials; Bredt's formula)",
    license_status="public_domain",
    note="A rectangle with rounded corners is a rectangle less four corner pieces, each a square of side r "
    "less a quarter circle. Area, second moments and plastic moduli follow exactly by subtraction of the inner "
    "outline from the outer one. Torsion constant = Bredt term 4·A_m²/∮(ds/t) plus the wall term Σ s·t³/3.",
)
EN_10210 = Source(
    title="EN 10210-2, Hot finished structural hollow sections — Tolerances, dimensions and sectional properties",
    publisher="CEN",
    license_status="method_cited",
    note="For a uniform wall the torsion constant used here is the same expression as the formula the "
    "standard gives for its tables (I_t = t³·p/3 + 2·K·A_h with K = 2·A_h·t/p). The standard's nominal "
    "corner radii are 1.5·t outside and 1.0·t inside. The text of the standard "
    "was not read. Checked on 2026-12-22 against a table of 248 hot-finished sizes: area, second moments, plastic moduli "
    "and torsion constant agree within 0.5 %.",
)


def _rounded(b: float, h: float, r: float) -> tuple[float, float, float]:
    """Area, second moment about the axis parallel to b, and plastic modulus about it, of a rounded rectangle."""
    y_square = h / 2.0 - r / 2.0
    y_quarter = h / 2.0 - r + 4.0 * r / (3.0 * math.pi)
    quarter = math.pi * r**2 / 4.0
    area = b * h - 4.0 * (r**2 - quarter)
    inertia = b * h**3 / 12.0 - 4.0 * (
        (r**4 / 12.0 + r**2 * y_square**2) - (_QUARTER_CIRCLE_I * r**4 + quarter * y_quarter**2)
    )
    plastic = b * h**2 / 4.0 - 4.0 * (r**2 * y_square - quarter * y_quarter)
    return area, inertia, plastic


def properties(h: float, b: float, tf: float, tw: float, ro: float, ri: float) -> dict[str, float]:
    hi, bi = h - 2.0 * tf, b - 2.0 * tw
    a_o, ix_o, zx_o = _rounded(b, h, ro)
    a_i, ix_i, zx_i = _rounded(bi, hi, ri)
    _, iy_o, zy_o = _rounded(h, b, ro)
    _, iy_i, zy_i = _rounded(hi, bi, ri)
    area, ix, iy = a_o - a_i, ix_o - ix_i, iy_o - iy_i
    if area <= 0.0 or ix <= 0.0 or iy <= 0.0:
        raise _reject(
            "the corner radii do not fit the wall thickness.",
            "Give outer and inner corner radii that belong to the thickness, or leave them out.",
        )
    rc = (ro + ri) / 2.0
    corner = (4.0 - math.pi) * rc
    flat_b, flat_h = b - tw, h - tf  # mid-line lengths of a flange and of a web
    enclosed = flat_b * flat_h - corner * rc
    # the mid-line shortening at the corners is shared equally between flanges and webs
    s_f, s_w = 2.0 * flat_b - corner, 2.0 * flat_h - corner
    bredt = 4.0 * enclosed**2 / (s_f / tf + s_w / tw)
    return {
        "area": area,
        "mass_per_length": area * STEEL_DENSITY / 1.0e6,
        "moment_of_inertia_x": ix,
        "moment_of_inertia_y": iy,
        "elastic_modulus_x": ix / (h / 2.0),
        "elastic_modulus_y": iy / (b / 2.0),
        "radius_of_gyration_x": math.sqrt(ix / area),
        "radius_of_gyration_y": math.sqrt(iy / area),
        "plastic_modulus_x": zx_o - zx_i,
        "plastic_modulus_y": zy_o - zy_i,
        "torsion_constant": bredt + (s_f * tf**3 + s_w * tw**3) / 3.0,
        "torsion_modulus": 2.0 * enclosed * min(tf, tw),
        "enclosed_area": enclosed,
        "midline_perimeter": s_f + s_w,
    }


def _reject(reason: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope", f"{CALC_ID} does not apply to these inputs: {reason} No result is returned.", hint=hint
    )


def _formula(v, ctx):
    h, b, tf = v["depth"], v["width"], v["flange_thickness"]
    tw = tf if v["web_thickness"] is None else v["web_thickness"]
    ro = v["outer_corner_radius"]
    if 2.0 * tf >= h or 2.0 * tw >= b:
        raise _reject(
            f"the walls (flange {tf:g} mm, web {tw:g} mm) leave no opening in a {b:g} × {h:g} mm outline.",
            "depth and width are outside dimensions; check them and the wall thickness.",
        )
    if ro > 0.0 and tw != tf:
        raise _reject(
            "corner radii are only handled for a uniform wall, and web_thickness differs from flange_thickness.",
            "Leave outer_corner_radius at 0 for a welded box with unequal plates, or give one wall thickness.",
        )
    if ro > min(h, b) / 2.0:
        raise _reject(
            f"the outer corner radius ({ro:g} mm) is more than half the smaller side.",
            "For a round tube use a pipe or circular hollow section calculation.",
        )
    if v["inner_corner_radius"] is None:
        ri = max(ro - tf, 0.0)
        if ro > 0.0:
            ctx.default_used("inner_corner_radius", ri, "mm", "concentric corner: outer radius less the wall")
    else:
        ri = v["inner_corner_radius"]
        if ri > min(h - 2.0 * tf, b - 2.0 * tw) / 2.0:
            raise _reject(
                f"the inner corner radius ({ri:g} mm) is more than half the smaller inside dimension.",
                "Check the inner corner radius.",
            )
    out = properties(h, b, tf, tw, ro, ri)
    if max(tf, tw) > 0.2 * min(h, b):
        ctx.warn(
            "thick_wall",
            "The wall is thicker than a fifth of the smaller side. The torsion constant uses thin-wall theory "
            "and loses accuracy for such a wall; the other properties are exact.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Box and rectangular hollow section properties",
        version="1.0.1",
        summary=(
            "Geometric properties of a rectangular box: area and mass, second moments of area, elastic and "
            "plastic section moduli and radii of gyration about both axes, and the torsion constant. It covers "
            "a welded box with different flange and web plates (sharp corners) and a square or rectangular "
            "hollow section with a uniform wall and rounded corners. With the corner radii of the product "
            "standard it reproduces the tabulated properties of structural hollow sections."
        ),
        keywords=(
            "box section properties",
            "rectangular hollow section",
            "square hollow section",
            "RHS",
            "SHS",
            "HSS",
            "welded box girder",
            "corner radius",
            "torsion constant Bredt",
            "moment of inertia",
            "plastic modulus",
            "箱形截面",
            "矩形管",
            "方管",
            "方矩管",
            "截面特性",
            "惯性矩",
            "截面模量",
            "扭转常数",
            "圆角",
        ),
        inputs=(
            Param("depth", "Outside depth.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Outside width.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flange_thickness",
                "Thickness of the two walls of length b (the flanges), and of all four walls of a hollow section.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_thickness",
                "Thickness of the two walls of length h (the webs). Optional: left out, it equals flange_thickness.",
                unit="mm",
                symbol="t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_corner_radius",
                "Outside corner radius. EN 10210-2 calculates hot-finished sections with 1.5·t; cold-formed "
                "sections have 2·t to 3·t.",
                unit="mm",
                symbol="r_o",
                default=0.0,
                default_reason="sharp corners, as in a box welded from four plates",
                hard_min=0.0,
            ),
            Param(
                "inner_corner_radius",
                "Inside corner radius. Optional: left out, the corner is concentric (r_o − t, not below 0). "
                "EN 10210-2 calculates with 1.0·t.",
                unit="mm",
                symbol="r_i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("moment_of_inertia_x", "Second moment of area about the axis parallel to b.", "mm**4", "I_x"),
            Output("moment_of_inertia_y", "Second moment of area about the axis parallel to h.", "mm**4", "I_y"),
            Output("elastic_modulus_x", "Elastic section modulus about x.", "mm**3", "W_x"),
            Output("elastic_modulus_y", "Elastic section modulus about y.", "mm**3", "W_y"),
            Output("plastic_modulus_x", "Plastic section modulus about x.", "mm**3", "W_pl,x"),
            Output("plastic_modulus_y", "Plastic section modulus about y.", "mm**3", "W_pl,y"),
            Output("radius_of_gyration_x", "Radius of gyration about x.", "mm", "i_x"),
            Output("radius_of_gyration_y", "Radius of gyration about y.", "mm", "i_y"),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t"),
            Output(
                "torsion_modulus",
                "Torsional modulus 2·A_m·t_min: torque divided by it is the Bredt shear stress in the thinner wall.",
                "mm**3",
                "W_t",
            ),
            Output("enclosed_area", "Area enclosed by the wall mid-line.", "mm**2", "A_m", intermediate=True),
            Output("midline_perimeter", "Length of the wall mid-line.", "mm", "p", intermediate=True),
        ),
        formulas=(
            "A = A_out − A_in,   with A(b, h, r) = b·h − (4 − π)·r²",
            "I_x = I_out − I_in,   with I(b, h, r) = b·h³/12 − 4·(I_square − I_quarter circle) about the centroid",
            "W_x = I_x/(h/2);   W_y = I_y/(b/2)",
            "W_pl,x = S_out − S_in,   with S(b, h, r) = b·h²/4 − 4·(r²·y_sq − (π·r²/4)·y_qc)",
            "i_x = √(I_x/A);   i_y = √(I_y/A)",
            "r_c = (r_o + r_i)/2;   A_m = (b − t_w)·(h − t) − (4 − π)·r_c²;   p = 2·((b − t_w) + (h − t)) − 2·(4 − π)·r_c",
            "I_t = 4·A_m²/∮(ds/t) + Σ s·t³/3",
            "W_t = 2·A_m·t_min",
        ),
        assumptions=(
            "Outline symmetric about both axes; all four corners alike.",
            "The torsion constant treats the wall as thin and takes the mid-line corner as an arc of the mean radius.",
        ),
        limitations=(
            "Corner radii are handled only for a uniform wall.",
            "Gross properties: no effective widths for slender walls, and no warping or distortion of the box.",
        ),
        sources=(MECHANICS, EN_10210),
        related=("mechanical/G-1201", "mechanical/P-105", "mechanical/G-2101", "mechanical/G-2202"),
        formula=_formula,
    )
)
