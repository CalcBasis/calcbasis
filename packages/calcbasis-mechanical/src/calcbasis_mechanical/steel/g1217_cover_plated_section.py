"""mechanical/G-1217 — I section reinforced with flange cover plates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1206_built_up_section_properties import STEEL_DENSITY, elastic_properties
from .g1208_plastic_modulus_plates import plastic_properties

CALC_ID = "mechanical/G-1217"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Section properties of composite areas and shear flow at a connection plane (any mechanics of "
    "materials text, for example Gere & Timoshenko, Mechanics of Materials)",
    license_status="public_domain",
    note="I = Σ(b·h³/12 + A·d²) about the centroid of the reinforced section; shear flow between a cover "
    "plate and the flange q = V·A_p·d_p/I_x.",
)


def _formula(v, ctx):
    h, b, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * tf >= h or tw >= b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the section "
            f"({h:g} x {b:g} mm with t_f = {tf:g} mm and t_w = {tw:g} mm). No result is returned.",
            hint="Check the thicknesses against the depth and the flange width.",
        )
    covers = {}
    for side in ("top", "bottom"):
        width, thick = v[f"{side}_plate_width"], v[f"{side}_plate_thickness"]
        if (width is None) != (thick is None):
            raise CalcError(
                "missing_input",
                f"Give both {side}_plate_width and {side}_plate_thickness, or neither.",
                hint=f"Leave both {side} plate inputs out when there is no {side} cover plate.",
            )
        if width is not None:
            covers[side] = (width, thick)
    if not covers:
        raise CalcError(
            "missing_input",
            "No cover plate given.",
            hint="Give the width and thickness of a top plate, a bottom plate or both.",
        )
    base = [(b, tf, 0.0, tf / 2.0), (tw, h - 2.0 * tf, 0.0, h / 2.0), (b, tf, 0.0, h - tf / 2.0)]
    plates = list(base)
    if "top" in covers:
        plates.append((covers["top"][0], covers["top"][1], 0.0, h + covers["top"][1] / 2.0))
    if "bottom" in covers:
        plates.append((covers["bottom"][0], covers["bottom"][1], 0.0, -covers["bottom"][1] / 2.0))
    p0, p = elastic_properties(base), elastic_properties(plates)
    plastic = plastic_properties(plates)
    out = {
        "area": p["area"],
        "mass_per_length": p["area"] * 1.0e-6 * STEEL_DENSITY,
        "centroid_shift": p["cy"] - h / 2.0,
        "moment_of_inertia_x": p["ix"],
        "elastic_modulus_x_top": p["ix"] / p["top"],
        "elastic_modulus_x_bottom": p["ix"] / p["bottom"],
        "plastic_modulus_x": plastic["zx"],
        "moment_of_inertia_y": p["iy"],
        "radius_of_gyration_y": math.sqrt(p["iy"] / p["area"]),
        "inertia_gain": p["ix"] / p0["ix"],
        "modulus_gain": min(p["ix"] / p["top"], p["ix"] / p["bottom"]) / (p0["ix"] / (h / 2.0)),
        "base_moment_of_inertia_x": p0["ix"],
    }
    shear = v["shear_force"]
    for side, (width, thick) in covers.items():
        centre = h + thick / 2.0 if side == "top" else -thick / 2.0
        first = width * thick * abs(centre - p["cy"])
        out[f"{side}_plate_first_moment"] = first
        if shear is not None:
            out[f"{side}_plate_shear_flow"] = shear * 1.0e3 * first / p["ix"]
        if width > b + 1e-9:
            ctx.warn(
                f"{side}_plate_wider_than_flange",
                f"The {side} cover plate ({width:g} mm) is wider than the flange ({b:g} mm): check the "
                "outstand of the plate for local buckling and that the welds can be made.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="I section reinforced with cover plates",
        version="1.0.0",
        summary=(
            "Section properties of an I section strengthened by a cover plate on the top flange, the bottom "
            "flange or both: area, shift of the centroid, second moments, elastic moduli at the top and "
            "bottom fibres, plastic modulus, and the gain over the bare section. With a shear force it also "
            "gives the longitudinal shear flow that the welds or bolts of each cover plate must carry."
        ),
        keywords=(
            "cover plate",
            "cover plated beam",
            "reinforced I section",
            "strengthening with plates",
            "shear flow cover plate weld",
            "盖板加固",
            "加盖板",
            "贴板加固",
            "加固后截面特性",
            "盖板焊缝剪力流",
        ),
        inputs=(
            Param("depth", "Overall depth of the I section, without cover plates.", unit="mm", symbol="h", **_POS),
            Param("flange_width", "Flange width of the I section.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Flange thickness of the I section.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness of the I section.", unit="mm", symbol="t_w", **_POS),
            Param("top_plate_width", "Width of the top cover plate.", unit="mm", symbol="b_p1", required=False, **_POS),
            Param(
                "top_plate_thickness",
                "Thickness of the top cover plate.",
                unit="mm",
                symbol="t_p1",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_plate_width",
                "Width of the bottom cover plate.",
                unit="mm",
                symbol="b_p2",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_plate_thickness",
                "Thickness of the bottom cover plate.",
                unit="mm",
                symbol="t_p2",
                required=False,
                **_POS,
            ),
            Param(
                "shear_force",
                "Shear force at the section, for the shear flow at the cover plates. Optional.",
                unit="kN",
                symbol="V",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("moment_of_inertia_x", "Second moment of area of the reinforced section.", "mm**4", "I_x"),
            Output("elastic_modulus_x_top", "I_x over the distance to the top fibre.", "mm**3", "W_x,top"),
            Output("elastic_modulus_x_bottom", "I_x over the distance to the bottom fibre.", "mm**3", "W_x,bot"),
            Output("plastic_modulus_x", "Plastic modulus of the reinforced section.", "mm**3", "W_pl,x"),
            Output("inertia_gain", "I_x of the reinforced section over I_x of the bare section.", "1"),
            Output(
                "modulus_gain",
                "Smaller elastic modulus of the reinforced section over the modulus of the bare section.",
                "1",
            ),
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("centroid_shift", "Rise of the centroid above mid-depth of the I section.", "mm", "Δy"),
            Output("moment_of_inertia_y", "Second moment of area about the web axis.", "mm**4", "I_y"),
            Output("radius_of_gyration_y", "√(I_y/A).", "mm", "i_y"),
            Output("top_plate_shear_flow", "Longitudinal shear per unit length at the top plate.", "N/mm", "q_1"),
            Output("bottom_plate_shear_flow", "Longitudinal shear per unit length at the bottom plate.", "N/mm", "q_2"),
            Output(
                "top_plate_first_moment",
                "First moment of the top plate about the neutral axis.",
                "mm**3",
                intermediate=True,
            ),
            Output(
                "bottom_plate_first_moment",
                "First moment of the bottom plate about the neutral axis.",
                "mm**3",
                intermediate=True,
            ),
            Output("base_moment_of_inertia_x", "I_x of the bare I section.", "mm**4", intermediate=True),
        ),
        formulas=(
            "y_c = Σ A_i·y_i / Σ A_i",
            "I_x = Σ(b_i·h_i³/12 + A_i·(y_i − y_c)²)",
            "W_x = I_x/c",
            "q = V·A_p·d_p/I_x",
        ),
        assumptions=(
            "The I section is made of three flat plates; root fillets are ignored.",
            "The cover plates are centred on the web and act fully with the section (continuous welds or "
            "slip-free bolting).",
            "The shear flow is the total for the plate; with two lines of weld each line carries half.",
        ),
        limitations=(
            "Stresses locked in when plates are added under load are not considered: the properties apply "
            "to loads added after strengthening.",
            "Curtailment of the plates, local buckling of the plates and fatigue at the plate ends are not checked.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1201", "mechanical/G-1206", "mechanical/G-1208", "mechanical/G-3409"),
        formula=_formula,
    )
)
