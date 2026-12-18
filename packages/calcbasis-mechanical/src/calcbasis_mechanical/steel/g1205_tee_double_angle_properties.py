"""mechanical/G-1205 — section properties of tees and double angles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1206_built_up_section_properties import STEEL_DENSITY, elastic_properties

CALC_ID = "mechanical/G-1205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHAPES = ("tee", "double_angle")

MECHANICS = Source(
    title="Section properties of composite areas; shear centre and polar radius of gyration of singly "
    "symmetric sections (mechanics of materials; Timoshenko & Gere, Theory of Elastic Stability)",
    license_status="public_domain",
    note="The shear centre of a tee, and of two angles back to back, is taken where the flange centre line "
    "crosses the axis of symmetry. r_0² = y_0² + (I_x + I_y)/A and H = 1 − y_0²/r_0².",
)


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in SHAPES:
        raise CalcError(
            "invalid_value",
            f"shape = {shape!r} is not one of {', '.join(SHAPES)}.",
            hint="Use tee or double_angle.",
        )
    h, b, t = v["depth"], v["width"], v["thickness"]
    if shape == "tee":
        tf = v["flange_thickness"]
        if tf is None:
            raise CalcError(
                "missing_input",
                "flange_thickness is needed for a tee.",
                hint="Give the flange thickness of the tee.",
            )
        if tf >= h or t >= b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the flange or the stem does not fit in the "
                f"section ({h:g} x {b:g} mm with t_f = {tf:g} mm and t_w = {t:g} mm). No result is returned.",
                hint="Check the thicknesses against the depth and the width.",
            )
        plates = [(b, tf, 0.0, tf / 2.0), (t, h - tf, 0.0, tf + (h - tf) / 2.0)]
        torsion = (b * tf**3 + (h - tf / 2.0) * t**3) / 3.0
        flange = tf
    else:
        gap = v["gap"]
        if t >= h or t >= b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the thickness ({t:g} mm) is not below both leg "
                f"lengths ({h:g} and {b:g} mm). No result is returned.",
                hint="Check the leg lengths and the thickness.",
            )
        plates = []
        for side in (-1.0, 1.0):
            plates.append((t, h, side * (gap / 2.0 + t / 2.0), h / 2.0))
            plates.append((b - t, t, side * (gap / 2.0 + t + (b - t) / 2.0), t / 2.0))
        torsion = 2.0 * (h + b - t) * t**3 / 3.0
        flange = t
    p = elastic_properties(plates)
    y0 = p["cy"] - flange / 2.0
    r0_sq = y0**2 + (p["ix"] + p["iy"]) / p["area"]
    return {
        "area": p["area"],
        "mass_per_length": p["area"] * 1.0e-6 * STEEL_DENSITY,
        "centroid_y": p["cy"],
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "elastic_modulus_x_stem": p["ix"] / p["top"],
        "elastic_modulus_x_flange": p["ix"] / p["bottom"],
        "elastic_modulus_y": p["iy"] / p["right"],
        "radius_of_gyration_x": math.sqrt(p["ix"] / p["area"]),
        "radius_of_gyration_y": math.sqrt(p["iy"] / p["area"]),
        "shear_centre_y0": y0,
        "polar_radius_shear_centre": math.sqrt(r0_sq),
        "flexural_constant": 1.0 - y0**2 / r0_sq,
        "torsion_constant": torsion,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Section properties of tees and double angles",
        version="1.0.0",
        summary=(
            "Section properties of a tee, or of two angles back to back, made of flat plates: area, mass, "
            "centroid, second moments, section moduli at the flange face and at the stem tip, radii of "
            "gyration, the distance from the centroid to the shear centre, the polar radius of gyration about "
            "the shear centre, the constant H used in flexural-torsional buckling, and the St Venant torsion "
            "constant. Root fillets and toe radii are not included."
        ),
        keywords=(
            "tee section properties",
            "double angle properties",
            "back to back angles",
            "polar radius of gyration",
            "flexural-torsional buckling constant H",
            "T 形截面特性",
            "T 型钢",
            "双角钢截面特性",
            "双角钢组合截面",
            "极回转半径",
            "剪心距离",
        ),
        inputs=(
            Param("shape", "Section shape.", kind="choice", choices=SHAPES),
            Param(
                "depth",
                "Tee: overall depth, flange face to stem tip. Double angle: length of the legs that are back to back.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param(
                "width",
                "Tee: flange width. Double angle: length of the outstanding leg of one angle.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Tee: stem thickness. Double angle: leg thickness.", unit="mm", symbol="t", **_POS),
            Param(
                "flange_thickness",
                "Flange thickness of the tee. Not used for double angles.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "gap",
                "Clear gap between the two angles (the gusset plate thickness). Not used for a tee.",
                unit="mm",
                symbol="g",
                hard_min=0.0,
                default=0.0,
                default_reason="Angles in contact back to back.",
            ),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output(
                "centroid_y", "Centroid distance from the outer face of the flange or outstanding legs.", "mm", "y_c"
            ),
            Output(
                "moment_of_inertia_x", "Second moment of area about the axis parallel to the flange.", "mm**4", "I_x"
            ),
            Output("moment_of_inertia_y", "Second moment of area about the axis of symmetry.", "mm**4", "I_y"),
            Output("elastic_modulus_x_stem", "I_x over the distance to the stem tip.", "mm**3", "W_x,stem"),
            Output("elastic_modulus_x_flange", "I_x over the distance to the flange face.", "mm**3", "W_x,fl"),
            Output("elastic_modulus_y", "I_y over half the overall width.", "mm**3", "W_y"),
            Output("radius_of_gyration_x", "√(I_x/A).", "mm", "i_x"),
            Output("radius_of_gyration_y", "√(I_y/A).", "mm", "i_y"),
            Output("shear_centre_y0", "Distance between the centroid and the shear centre.", "mm", "y_0"),
            Output("polar_radius_shear_centre", "Polar radius of gyration about the shear centre.", "mm", "r_0"),
            Output("flexural_constant", "H = 1 − y_0²/r_0².", "1", "H"),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t"),
        ),
        formulas=(
            "y_c = Σ A_i·y_i / Σ A_i",
            "I_x = Σ(b_i·h_i³/12 + A_i·(y_i − y_c)²)",
            "y_0 = y_c − t_f/2",
            "r_0² = y_0² + (I_x + I_y)/A",
            "H = 1 − y_0²/r_0²",
            "I_t = Σ b_i·t_i³/3",
        ),
        assumptions=(
            "The section is made of flat rectangular plates with square corners; fillets and toe radii are ignored.",
            "The two angles act together as one section about both axes (enough connectors; see G-2104 for "
            "the modified slenderness when they are not closely connected).",
            "The shear centre is where the flange centre line crosses the axis of symmetry.",
        ),
        limitations=(
            "Rolled tees and angles have root fillets: their tabulated area and second moments are a few "
            "percent larger than the values here.",
            "Angles with the short or the long legs back to back are both covered: depth is always the leg "
            "that is back to back.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1204", "mechanical/G-1206", "mechanical/G-2102", "mechanical/G-2104"),
        formula=_formula,
    )
)
