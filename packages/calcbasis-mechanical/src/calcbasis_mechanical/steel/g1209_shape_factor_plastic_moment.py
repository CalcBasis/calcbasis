"""mechanical/G-1209 — shape factor, yield moment and plastic moment of common sections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1201_i_section_properties import properties

CALC_ID = "mechanical/G-1209"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

PLASTIC = Source(
    title="Shape factors of common cross-sections (Horne, Plastic Theory of Structures; Neal, The Plastic "
    "Methods of Structural Analysis)",
    license_status="public_domain",
    note="Rectangle 1.5; solid circle 16/(3π) = 1.698; thin circular tube 4/π = 1.273; diamond 2.0; I sections "
    "about the major axis about 1.10 to 1.18 and about the minor axis about 1.5 to 1.6.",
)

SHAPES = ("rectangle", "solid_circle", "circular_tube", "diamond", "i_section_major", "i_section_minor")
NEEDS = {
    "rectangle": ("width", "depth"),
    "solid_circle": ("diameter",),
    "circular_tube": ("diameter", "thickness"),
    "diamond": ("width", "depth"),
    "i_section_major": ("width", "depth", "flange_thickness", "web_thickness"),
    "i_section_minor": ("width", "depth", "flange_thickness", "web_thickness"),
}


def moduli(shape: str, v) -> tuple[float, float]:
    """Elastic and plastic section moduli in mm³."""
    if shape == "rectangle":
        b, h = v["width"], v["depth"]
        return b * h**2 / 6.0, b * h**2 / 4.0
    if shape == "solid_circle":
        d = v["diameter"]
        return math.pi * d**3 / 32.0, d**3 / 6.0
    if shape == "circular_tube":
        d, t = v["diameter"], v["thickness"]
        if 2.0 * t >= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the wall thickness ({t:g} mm) is not below half "
                f"the diameter ({d:g} mm). No result is returned.",
                hint="Use solid_circle for a solid bar.",
            )
        inner = d - 2.0 * t
        return math.pi * (d**4 - inner**4) / (32.0 * d), (d**3 - inner**3) / 6.0
    if shape == "diamond":
        b, h = v["width"], v["depth"]
        return b * h**2 / 24.0, b * h**2 / 12.0
    h, b, tf, tw = v["depth"], v["width"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * tf >= h or tw >= b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the section "
            f"({h:g} x {b:g} mm with t_f = {tf:g} mm and t_w = {tw:g} mm). No result is returned.",
            hint="Check the depth, width and thicknesses.",
        )
    p = properties(h, b, tf, tw)
    axis = "x" if shape == "i_section_major" else "y"
    return p[f"elastic_modulus_{axis}"], p[f"plastic_modulus_{axis}"]


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in NEEDS:
        raise CalcError("invalid_value", f"Unknown shape {shape!r}.", hint="Use one of: " + ", ".join(SHAPES) + ".")
    for name in NEEDS[shape]:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs {name} for shape = {shape}. No result is returned.",
                hint=f"Give {name} with its unit.",
            )
    elastic, plastic = moduli(shape, v)
    fy = v["yield_strength"]
    return {
        "shape_factor": plastic / elastic,
        "plastic_moment": plastic * fy / 1.0e6,
        "yield_moment": elastic * fy / 1.0e6,
        "plastic_modulus": plastic,
        "elastic_modulus": elastic,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shape factor, yield moment and plastic moment of common sections",
        version="1.0.0",
        summary=(
            "Elastic and plastic section moduli, their ratio (the shape factor), the moment at first yield "
            "and the full plastic moment for common cross-sections: rectangle, solid circle, circular tube, "
            "diamond, and doubly symmetric I section about either axis. The shape factor shows the reserve "
            "between first yield and full plasticity: 1.5 for a rectangle, about 1.7 for a solid round bar "
            "and only about 1.1 to 1.2 for an I section about its major axis."
        ),
        keywords=(
            "shape factor",
            "plastic moment",
            "yield moment",
            "plastic modulus",
            "Mp",
            "My",
            "plastic reserve",
            "形状系数",
            "塑性弯矩",
            "屈服弯矩",
            "塑性截面模量",
            "截面塑性发展",
        ),
        inputs=(
            Param(
                "shape",
                "rectangle and diamond: width and depth (the diamond is a rhombus standing on a corner). "
                "solid_circle: diameter. circular_tube: outside diameter and wall thickness. i_section_major, "
                "i_section_minor: depth, flange width, flange and web thickness; bending about the major or "
                "the minor axis.",
                kind="choice",
                choices=SHAPES,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "width",
                "Width of a rectangle or diamond, or flange width of an I section.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "depth",
                "Depth of a rectangle or diamond in the plane of bending, or overall depth of an I section.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param("diameter", "Outside diameter of a circle or tube.", unit="mm", symbol="d", required=False, **_POS),
            Param("thickness", "Wall thickness of a tube.", unit="mm", symbol="t", required=False, **_POS),
            Param(
                "flange_thickness", "Flange thickness of an I section.", unit="mm", symbol="t_f", required=False, **_POS
            ),
            Param("web_thickness", "Web thickness of an I section.", unit="mm", symbol="t_w", required=False, **_POS),
        ),
        outputs=(
            Output("shape_factor", "Plastic modulus over elastic modulus, M_p/M_y.", "1", "k"),
            Output("plastic_moment", "Full plastic moment f_y·W_pl.", "kN*m", "M_p"),
            Output("yield_moment", "Moment at first yield f_y·W_el.", "kN*m", "M_y"),
            Output("plastic_modulus", "Plastic section modulus.", "mm**3", "W_pl"),
            Output("elastic_modulus", "Elastic section modulus.", "mm**3", "W_el"),
        ),
        formulas=(
            "k = W_pl/W_el = M_p/M_y",
            "rectangle: W_el = b·h²/6,   W_pl = b·h²/4,   k = 1.5",
            "solid circle: W_el = π·d³/32,   W_pl = d³/6,   k = 16/(3·π) = 1.698",
            "circular tube: W_el = π·(d⁴ − d_i⁴)/(32·d),   W_pl = (d³ − d_i³)/6",
            "diamond: W_el = b·h²/24,   W_pl = b·h²/12,   k = 2.0",
            "I section, major axis: W_pl = b·t_f·(h − t_f) + t_w·(h − 2·t_f)²/4",
        ),
        assumptions=(
            "Elastic-perfectly plastic material with equal yield strength in tension and compression; no "
            "axial force or shear.",
            "I sections are taken as three rectangles without fillets.",
        ),
        limitations=(
            "Whether the section can reach M_p depends on its class or compactness and on lateral restraint; "
            "neither is checked.",
            "For other shapes built from plates use G-1208.",
        ),
        sources=(PLASTIC,),
        related=("mechanical/G-1208", "mechanical/G-1201", "mechanical/G-4501"),
        formula=_formula,
    )
)
