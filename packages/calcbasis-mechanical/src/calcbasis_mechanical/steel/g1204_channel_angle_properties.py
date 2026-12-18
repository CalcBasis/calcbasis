"""mechanical/G-1204 — section properties of channels and angles from their dimensions."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1206_built_up_section_properties import STEEL_DENSITY, elastic_properties
from .g1214_principal_axes import principal

CALC_ID = "mechanical/G-1204"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHAPES = ("channel", "angle")

THIN_WALL = Source(
    title="Section properties of composite areas and of thin-walled open sections (mechanics of materials; "
    "Timoshenko & Gere, Theory of Elastic Stability; Vlasov, Thin-Walled Elastic Beams)",
    license_status="public_domain",
    note="Channel shear centre at e = 3·b₀²·t_f/(6·b₀·t_f + h₀·t_w) behind the web centre line, with b₀ and h₀ "
    "measured on the centre lines. The shear centre of an angle is where the leg centre lines meet. "
    "St Venant constant as the sum of b·t³/3 over the plates.",
)


def channel_shear_centre(b0: float, h0: float, tf: float, tw: float) -> float:
    """Distance from the web centre line to the shear centre of a channel (on the side away from the flanges)."""
    return 3.0 * b0**2 * tf / (6.0 * b0 * tf + h0 * tw)


def channel_warping(b0: float, h0: float, tf: float, tw: float) -> float:
    """Warping constant of a channel from centre-line dimensions."""
    return tf * b0**3 * h0**2 / 12.0 * (3.0 * b0 * tf + 2.0 * h0 * tw) / (6.0 * b0 * tf + h0 * tw)


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in SHAPES:
        raise CalcError(
            "invalid_value",
            f"shape = {shape!r} is not one of {', '.join(SHAPES)}.",
            hint="Use channel or angle.",
        )
    h, b, t = v["depth"], v["width"], v["thickness"]
    if shape == "channel":
        tf = v["flange_thickness"]
        if tf is None:
            raise CalcError(
                "missing_input",
                "flange_thickness is needed for a channel.",
                hint="Give the flange thickness of the channel.",
            )
        if 2.0 * tf >= h or t >= b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the section "
                f"({h:g} x {b:g} mm with t_f = {tf:g} mm and t_w = {t:g} mm). No result is returned.",
                hint="Check the thicknesses against the depth and the width.",
            )
        plates = [
            (t, h, t / 2.0, h / 2.0),
            (b - t, tf, t + (b - t) / 2.0, tf / 2.0),
            (b - t, tf, t + (b - t) / 2.0, h - tf / 2.0),
        ]
        b0, h0 = b - t / 2.0, h - tf
        torsion = (2.0 * b0 * tf**3 + h0 * t**3) / 3.0
    else:
        if t >= h or t >= b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the thickness ({t:g} mm) is not below both leg "
                f"lengths ({h:g} and {b:g} mm). No result is returned.",
                hint="Check the leg lengths and the thickness.",
            )
        plates = [(t, h, t / 2.0, h / 2.0), (b - t, t, t + (b - t) / 2.0, t / 2.0)]
        torsion = (h + b - t) * t**3 / 3.0
    p = elastic_properties(plates)
    major, minor, angle = principal(p["ix"], p["iy"], p["ixy"])
    out = {
        "area": p["area"],
        "mass_per_length": p["area"] * 1.0e-6 * STEEL_DENSITY,
        "centroid_x": p["cx"],
        "centroid_y": p["cy"],
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "product_of_inertia": p["ixy"],
        "principal_inertia_major": major,
        "principal_inertia_minor": minor,
        "principal_angle": angle,
        "radius_of_gyration_x": math.sqrt(p["ix"] / p["area"]),
        "radius_of_gyration_y": math.sqrt(p["iy"] / p["area"]),
        "radius_of_gyration_min": math.sqrt(minor / p["area"]),
        "torsion_constant": torsion,
    }
    if shape == "channel":
        e = channel_shear_centre(b0, h0, tf, t)
        out["shear_centre_from_web"] = e
        out["shear_centre_x0"] = e + p["cx"] - t / 2.0
        out["shear_centre_y0"] = 0.0
        out["warping_constant"] = channel_warping(b0, h0, tf, t)
    else:
        out["shear_centre_x0"] = p["cx"] - t / 2.0
        out["shear_centre_y0"] = p["cy"] - t / 2.0
    out["polar_radius_shear_centre"] = math.sqrt(
        out["shear_centre_x0"] ** 2 + out["shear_centre_y0"] ** 2 + (p["ix"] + p["iy"]) / p["area"]
    )
    if max(t, v["flange_thickness"] or 0.0) > min(h, b) / 4.0:
        ctx.warn(
            "thick_wall",
            "A plate is thicker than a quarter of the smaller overall dimension. The shear centre and the "
            "torsion and warping constants use thin-wall theory and are approximate here.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section properties of channels and angles",
        version="1.0.0",
        summary=(
            "Section properties of a channel or an angle made of flat plates, from its dimensions: area, mass, "
            "centroid, second moments and product of inertia, principal axes and least radius of gyration, "
            "shear centre position, polar radius of gyration about the shear centre, St Venant torsion "
            "constant and, for channels, the warping constant. Use it for welded or cold-formed shapes and "
            "to check values of rolled shapes; root fillets and toe radii are not included."
        ),
        keywords=(
            "channel section properties",
            "angle section properties",
            "shear centre of channel",
            "unequal angle principal axes",
            "least radius of gyration",
            "warping constant channel",
            "槽钢截面特性",
            "角钢截面特性",
            "剪心",
            "剪切中心",
            "不等边角钢主轴",
            "最小回转半径",
        ),
        inputs=(
            Param("shape", "Section shape.", kind="choice", choices=SHAPES),
            Param(
                "depth",
                "Channel: overall depth. Angle: length of the vertical leg.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param(
                "width",
                "Channel: overall flange width from the back of the web. Angle: length of the horizontal leg.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Channel: web thickness. Angle: leg thickness.", unit="mm", symbol="t", **_POS),
            Param(
                "flange_thickness",
                "Flange thickness of the channel. Not used for an angle.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("centroid_x", "Centroid distance from the back of the web or of the vertical leg.", "mm", "x_c"),
            Output("centroid_y", "Centroid height above the outer face of the bottom flange or leg.", "mm", "y_c"),
            Output(
                "moment_of_inertia_x", "Second moment of area about the horizontal centroidal axis.", "mm**4", "I_x"
            ),
            Output("moment_of_inertia_y", "Second moment of area about the vertical centroidal axis.", "mm**4", "I_y"),
            Output("product_of_inertia", "Product of inertia about the centroidal axes.", "mm**4", "I_xy"),
            Output("principal_inertia_major", "Larger principal second moment of area.", "mm**4", "I_1"),
            Output("principal_inertia_minor", "Smaller principal second moment of area.", "mm**4", "I_2"),
            Output("principal_angle", "Angle from the x axis to the major principal axis, anticlockwise.", "deg", "α"),
            Output("radius_of_gyration_x", "√(I_x/A).", "mm", "i_x"),
            Output("radius_of_gyration_y", "√(I_y/A).", "mm", "i_y"),
            Output("radius_of_gyration_min", "√(I_2/A), the least radius of gyration.", "mm", "i_min"),
            Output(
                "shear_centre_from_web",
                "Channel: distance of the shear centre behind the web centre line.",
                "mm",
                "e",
            ),
            Output("shear_centre_x0", "Horizontal distance between the centroid and the shear centre.", "mm", "x_0"),
            Output("shear_centre_y0", "Vertical distance between the centroid and the shear centre.", "mm", "y_0"),
            Output(
                "polar_radius_shear_centre",
                "Polar radius of gyration about the shear centre.",
                "mm",
                "r_0",
            ),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t"),
            Output("warping_constant", "Channel: warping constant.", "mm**6", "I_w"),
        ),
        formulas=(
            "I_x = Σ(b_i·h_i³/12 + A_i·(y_i − y_c)²)",
            "I_1,2 = (I_x + I_y)/2 ± √(((I_x − I_y)/2)² + I_xy²)",
            "e = 3·b_0²·t_f/(6·b_0·t_f + h_0·t_w)",
            "r_0² = x_0² + y_0² + (I_x + I_y)/A",
            "I_t = Σ b_i·t_i³/3",
            "I_w = t_f·b_0³·h_0²/12 · (3·b_0·t_f + 2·h_0·t_w)/(6·b_0·t_f + h_0·t_w)",
        ),
        assumptions=(
            "The section is made of flat rectangular plates with square corners; fillets, toe radii and "
            "flange taper are ignored.",
            "b_0 = b − t_w/2 and h_0 = h − t_f are the centre-line dimensions of the channel.",
            "The angle has its vertical leg on the left and its horizontal leg at the bottom.",
        ),
        limitations=(
            "Rolled channels and angles have root fillets: their tabulated area and second moments are a few "
            "percent larger than the values here.",
            "The shear centre and the torsion and warping constants come from thin-wall theory.",
            "The warping constant of an angle is small and is not returned.",
        ),
        sources=(THIN_WALL,),
        related=("mechanical/G-1206", "mechanical/G-1214", "mechanical/G-2103", "mechanical/G-2102"),
        formula=_formula,
    )
)
