"""mechanical/G-1218 — section properties along a web-tapered I member."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1201_i_section_properties import properties
from .g3607_stepped_beam_deflection import deflection_ei

CALC_ID = "mechanical/G-1218"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_PIECES = 40

MECHANICS = Source(
    title="Section properties of I sections and deflection of non-prismatic beams by the unit-load method "
    "(mechanics of materials; structural analysis texts)",
    license_status="public_domain",
    note="The depth varies linearly between the ends; properties at any point are those of the I section "
    "with the local depth. The equivalent second moment gives the same midspan deflection of a simply "
    "supported beam under uniform load as the tapered member.",
)


def _formula(v, ctx):
    h1, h2 = v["depth_start"], v["depth_end"]
    b, tf, tw = v["flange_width"], v["flange_thickness"], v["web_thickness"]
    length = v["length"] * 1.0e3
    xi = v["position"]
    if 2.0 * tf >= min(h1, h2) or tw >= b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the smaller "
            f"section ({min(h1, h2):g} x {b:g} mm with t_f = {tf:g} mm and t_w = {tw:g} mm). "
            "No result is returned.",
            hint="Check the thicknesses against the smaller depth and the flange width.",
        )

    def depth(s: float) -> float:
        return h1 + (h2 - h1) * s

    here, start, end = properties(depth(xi), b, tf, tw), properties(h1, b, tf, tw), properties(h2, b, tf, tw)
    piece = length / _PIECES
    inertias = [properties(depth((k + 0.5) / _PIECES), b, tf, tw)["moment_of_inertia_x"] for k in range(_PIECES)]
    equivalent = (5.0 * length**4 / 384.0) / deflection_ei([piece] * _PIECES, inertias, 1.0, 0.0, length / 2.0)
    mean_area = (start["area"] + end["area"]) / 2.0
    angle = math.degrees(math.atan(abs(h2 - h1) / length))
    if angle > 15.0:
        ctx.warn(
            "steep_taper",
            f"The taper angle is {angle:.1f}°, above 15°: beam theory with the local section becomes "
            "inaccurate, and design guides for tapered members do not cover such tapers.",
        )
    return {
        "depth": depth(xi),
        "area": here["area"],
        "moment_of_inertia_x": here["moment_of_inertia_x"],
        "elastic_modulus_x": here["elastic_modulus_x"],
        "plastic_modulus_x": here["plastic_modulus_x"],
        "radius_of_gyration_x": here["radius_of_gyration_x"],
        "moment_of_inertia_y": here["moment_of_inertia_y"],
        "radius_of_gyration_y": here["radius_of_gyration_y"],
        "equivalent_inertia": equivalent,
        "inertia_start": start["moment_of_inertia_x"],
        "inertia_end": end["moment_of_inertia_x"],
        "taper_ratio": max(h1, h2) / min(h1, h2) - 1.0,
        "taper_angle": angle,
        "mass": mean_area * length * 7850.0e-9,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Section properties along a web-tapered I member",
        version="1.0.0",
        summary=(
            "Section properties of a doubly symmetric I member whose depth varies linearly along its length, "
            "as in portal frame rafters and columns: properties at any position, second moments at the two "
            "ends, the taper ratio and angle, the mass of the member, and the equivalent uniform second "
            "moment that gives the same midspan deflection under uniform load as a simply supported beam."
        ),
        keywords=(
            "tapered member",
            "web-tapered I section",
            "tapered beam properties",
            "equivalent moment of inertia tapered beam",
            "portal frame rafter haunch",
            "变截面构件",
            "楔形构件",
            "楔形梁截面特性",
            "变截面梁等效惯性矩",
            "门式刚架变截面",
        ),
        inputs=(
            Param("length", "Length of the member.", unit="m", symbol="L", **_POS),
            Param("depth_start", "Overall depth at the start.", unit="mm", symbol="h_1", **_POS),
            Param("depth_end", "Overall depth at the end.", unit="mm", symbol="h_2", **_POS),
            Param("flange_width", "Flange width, constant along the member.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Flange thickness, constant.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness, constant.", unit="mm", symbol="t_w", **_POS),
            Param(
                "position",
                "Position where the local properties are wanted, as a fraction of the length from the start.",
                unit="1",
                symbol="ξ",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="Mid-length.",
            ),
        ),
        outputs=(
            Output("depth", "Depth at the position.", "mm", "h"),
            Output("moment_of_inertia_x", "Major-axis second moment of area at the position.", "mm**4", "I_x"),
            Output("elastic_modulus_x", "Major-axis elastic modulus at the position.", "mm**3", "W_x"),
            Output("plastic_modulus_x", "Major-axis plastic modulus at the position.", "mm**3", "W_pl,x"),
            Output("area", "Area at the position.", "mm**2", "A"),
            Output("radius_of_gyration_x", "Major-axis radius of gyration at the position.", "mm", "i_x"),
            Output("moment_of_inertia_y", "Minor-axis second moment of area at the position.", "mm**4", "I_y"),
            Output("radius_of_gyration_y", "Minor-axis radius of gyration at the position.", "mm", "i_y"),
            Output(
                "equivalent_inertia",
                "Uniform I_x giving the same midspan deflection under uniform load, simply supported.",
                "mm**4",
                "I_eq",
            ),
            Output("inertia_start", "I_x at the start.", "mm**4", "I_x1"),
            Output("inertia_end", "I_x at the end.", "mm**4", "I_x2"),
            Output("taper_ratio", "Larger depth over smaller depth, minus one.", "1", "γ"),
            Output("taper_angle", "Angle between the flanges.", "deg", "α"),
            Output("mass", "Mass of the member at 7850 kg/m³.", "kg", "m"),
        ),
        formulas=(
            "h(ξ) = h_1 + (h_2 − h_1)·ξ",
            "I_x = (b·h³ − (b − t_w)·(h − 2·t_f)³)/12",
            "W_x = 2·I_x/h",
            "γ = h_max/h_min − 1",
            "I_eq = 5·w·L⁴/(384·E·δ_mid)",
        ),
        assumptions=(
            "Only the web depth varies, linearly; the flanges are constant and the section stays doubly symmetric.",
            "Properties at a point are those of the I section cut perpendicular to the member axis, with "
            "flat plates and no fillets.",
            "The equivalent second moment is found by unit-load integration over forty pieces.",
        ),
        limitations=(
            "The equivalent second moment applies to the midspan deflection of a simply supported member "
            "under uniform load only; for buckling of tapered members other equivalent properties apply.",
            "Singly symmetric tapered sections and members with varying flanges are not covered.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1201", "mechanical/G-3607", "mechanical/G-1206"),
        formula=_formula,
    )
)
