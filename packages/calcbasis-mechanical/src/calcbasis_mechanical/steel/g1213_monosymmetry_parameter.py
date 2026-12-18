"""mechanical/G-1213 — monosymmetry parameter and polar radius of singly symmetric I and tee sections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1206_built_up_section_properties import elastic_properties

CALC_ID = "mechanical/G-1213"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STABILITY = Source(
    title="Monosymmetry parameter of singly symmetric beams (Timoshenko & Gere, Theory of Elastic Stability; "
    "Galambos, Structural Members and Frames; Kitipornchai & Trahair, Buckling properties of monosymmetric "
    "I-beams, 1980)",
    license_status="public_domain",
    note="β_x = (1/I_x)·∫y·(x² + y²)dA − 2·y_0, with y measured from the centroid and y_0 the shear centre "
    "coordinate (sign conventions differ between texts); r_0² = y_0² + (I_x + I_y)/A. Approximation β_x ≈ 0.9·h_0·(2ρ − 1)·(1 − (I_y/I_x)²) with "
    "ρ = I_1/(I_1 + I_2).",
)


def monosymmetry(plates: list[tuple[float, float, float, float]], cy: float, ix: float, y0: float) -> float:
    """β_x of a set of rectangles symmetric about the y axis; y is positive upwards from the centroid."""
    total = 0.0
    for b, h, _, y in plates:
        y1, y2 = y - h / 2.0 - cy, y + h / 2.0 - cy
        total += b**3 / 12.0 * (y2**2 - y1**2) / 2.0 + b * (y2**4 - y1**4) / 4.0
    return total / ix - 2.0 * y0


def _formula(v, ctx):
    h, b1, t1, tw = v["depth"], v["top_flange_width"], v["top_flange_thickness"], v["web_thickness"]
    b2, t2 = v["bottom_flange_width"], v["bottom_flange_thickness"]
    if (b2 is None) != (t2 is None):
        raise CalcError(
            "missing_input",
            "Give both bottom_flange_width and bottom_flange_thickness, or neither for a tee.",
            hint="Leave both bottom flange inputs out for a tee section.",
        )
    if b2 is None:
        b2, t2 = 0.0, 0.0
    if t1 + t2 >= h or tw >= b1 or (b2 > 0.0 and tw >= b2):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the section "
            f"({h:g} mm deep, flanges {b1:g} x {t1:g} and {b2:g} x {t2:g} mm, web {tw:g} mm). "
            "No result is returned.",
            hint="Check the thicknesses against the depth and the flange widths.",
        )
    plates = [(b1, t1, 0.0, h - t1 / 2.0), (tw, h - t1 - t2, 0.0, t2 + (h - t1 - t2) / 2.0)]
    if b2 > 0.0:
        plates.append((b2, t2, 0.0, t2 / 2.0))
    p = elastic_properties(plates)
    h0 = h - t1 / 2.0 - t2 / 2.0
    i1, i2 = t1 * b1**3 / 12.0, t2 * b2**3 / 12.0
    rho = i1 / (i1 + i2)
    shear_centre = (h - t1 / 2.0) - h0 * (1.0 - rho)
    y0 = shear_centre - p["cy"]
    r0_sq = y0**2 + (p["ix"] + p["iy"]) / p["area"]
    beta = -monosymmetry(plates, p["cy"], p["ix"], y0)
    out = {
        "monosymmetry_parameter": beta,
        "shear_centre_y0": y0,
        "polar_radius_shear_centre": math.sqrt(r0_sq),
        "flexural_constant": 1.0 - y0**2 / r0_sq,
        "flange_ratio": rho,
        "centroid_y": p["cy"],
        "shear_centre_height": shear_centre,
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "area": p["area"],
        "warping_constant": h0**2 * i1 * i2 / (i1 + i2),
        "torsion_constant": (b1 * t1**3 + b2 * t2**3 + h0 * tw**3) / 3.0,
        "approximate_parameter": 0.9 * h0 * (2.0 * rho - 1.0) * (1.0 - (p["iy"] / p["ix"]) ** 2),
    }
    if p["iy"] >= p["ix"]:
        ctx.warn(
            "minor_axis_bending",
            "I_y is not below I_x: the section does not buckle laterally when bent about the x axis, and the "
            "approximate formula does not apply.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Monosymmetry parameter and polar radius of singly symmetric I and tee sections",
        version="1.0.0",
        summary=(
            "Monosymmetry parameter β_x of an I section with unequal flanges, or of a tee, together with the "
            "shear centre position y_0, the polar radius of gyration about the shear centre r_0, the constant "
            "H, the flange ratio ρ, and the warping and torsion constants. β_x enters the elastic critical "
            "moment of singly symmetric beams, and r_0 and H enter flexural-torsional buckling of columns. "
            "The integral is evaluated exactly for the three plates and the common approximation is given "
            "for comparison."
        ),
        keywords=(
            "monosymmetry parameter",
            "monosymmetric beam",
            "beta x",
            "Wagner coefficient",
            "polar radius of gyration about shear centre",
            "unequal flange I section",
            "不对称参数",
            "单轴对称截面",
            "单轴对称工字形",
            "不等翼缘工字形",
            "极回转半径",
            "剪心坐标",
        ),
        inputs=(
            Param("depth", "Overall depth.", unit="mm", symbol="h", **_POS),
            Param("top_flange_width", "Top flange width.", unit="mm", symbol="b_1", **_POS),
            Param("top_flange_thickness", "Top flange thickness.", unit="mm", symbol="t_1", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "bottom_flange_width",
                "Bottom flange width. Leave out for a tee.",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_flange_thickness",
                "Bottom flange thickness. Leave out for a tee.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "monosymmetry_parameter",
                "Monosymmetry parameter, positive when the top flange is the larger one.",
                "mm",
                "β_x",
            ),
            Output(
                "shear_centre_y0",
                "Shear centre coordinate from the centroid, positive towards the top flange.",
                "mm",
                "y_0",
            ),
            Output("polar_radius_shear_centre", "Polar radius of gyration about the shear centre.", "mm", "r_0"),
            Output("flexural_constant", "H = 1 − y_0²/r_0².", "1", "H"),
            Output("flange_ratio", "ρ = I_1/(I_1 + I_2), the top flange share of the flange I_y.", "1", "ρ"),
            Output("warping_constant", "Warping constant.", "mm**6", "I_w"),
            Output("torsion_constant", "Thin-wall St Venant torsion constant.", "mm**4", "I_t"),
            Output(
                "approximate_parameter",
                "0.9·h_0·(2ρ − 1)·(1 − (I_y/I_x)²), for comparison.",
                "mm",
                "β_x,approx",
            ),
            Output("centroid_y", "Centroid height above the bottom face.", "mm", "y_c", intermediate=True),
            Output("shear_centre_height", "Shear centre height above the bottom face.", "mm", intermediate=True),
            Output("moment_of_inertia_x", "Second moment of area about the x axis.", "mm**4", "I_x", intermediate=True),
            Output("moment_of_inertia_y", "Second moment of area about the y axis.", "mm**4", "I_y", intermediate=True),
            Output("area", "Cross-sectional area.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "β_x = (1/I_x)·∫y·(x² + y²)dA − 2·y_0",
            "ρ = I_1/(I_1 + I_2)",
            "r_0² = y_0² + (I_x + I_y)/A",
            "H = 1 − y_0²/r_0²",
            "I_w = h_0²·I_1·I_2/(I_1 + I_2)",
            "β_x ≈ 0.9·h_0·(2ρ − 1)·(1 − (I_y/I_x)²)",
        ),
        assumptions=(
            "The section is symmetric about the web axis (y) and is made of three flat plates.",
            "The shear centre lies on the web at h_0·I_2/(I_1 + I_2) below the top flange centre line.",
            "In the β_x integral y and y_0 are measured from the centroid, positive towards the bottom flange, so "
            "that β_x is positive when the top flange is the larger one. The reported y_0 is positive towards "
            "the top flange.",
        ),
        limitations=(
            "Sign conventions for β_x differ between texts and codes (some define β_x with the opposite sign, "
            "and EN-based formulas use z_j = −β_x/2 or +β_x/2). Check the convention of the formula the "
            "value goes into: here β_x is positive when the top flange is the larger one, which is the usual "
            "convention when the top flange is in compression.",
            "The approximate formula is meant for I sections; for tees it can be 20 percent off.",
            "Fillets and lips are not included.",
        ),
        sources=(STABILITY,),
        related=("mechanical/G-1211", "mechanical/G-1205", "mechanical/G-3301", "mechanical/G-2102"),
        formula=_formula,
    )
)
