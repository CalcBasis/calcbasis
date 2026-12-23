"""mechanical/G-7182 — shear resistance of a plate girder web, AASHTO LRFD 6.10.9 in the FHWA handbook."""

from __future__ import annotations

from math import cos, radians, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import shear_ratio
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7182"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, fy, e = v["web_depth"], v["web_thickness"], v["web_yield_strength"], v["elastic_modulus"]
    kind, spacing = v["panel_type"], v["stiffener_spacing"]
    flanges = v["flange_area"]
    if kind != "unstiffened" and spacing is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a stiffened panel needs stiffener_spacing. No result is returned.",
            hint="Enter the distance between the transverse stiffeners, or choose unstiffened.",
        )
    if kind == "interior" and flanges is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an interior panel needs flange_area. No result is returned.",
            hint="Enter the area of both flanges together, without the concrete deck.",
        )
    aspect = spacing / d if kind != "unstiffened" else 0.0
    if kind == "end" and aspect > 1.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end panel is {aspect:.2f} web depths long, above 1.5. No result is returned.",
            hint="Put the first stiffener closer to the bearing, or check the web as unstiffened.",
        )
    stiffened = kind != "unstiffened" and aspect <= 3.0
    if kind == "interior" and not stiffened:
        ctx.warn("wide_panel", "The stiffeners are more than three web depths apart: the web counts as unstiffened.")
    k = 5.0 + 5.0 / aspect**2 if stiffened else 5.0
    slenderness = d / tw
    if slenderness > 150.0:
        ctx.warn("slender_web", "D/t_w is above 150: a longitudinal stiffener is needed.")
    c = shear_ratio(slenderness, e, k, fy)
    vp = 0.58 * fy * d * tw / 1000.0
    field, area_ratio = 0.0, None
    if kind == "interior" and stiffened:
        area_ratio = 2.0 * d * tw / flanges
        root = sqrt(1.0 + aspect**2)
        field = 0.87 * (1.0 - c) / (root if area_ratio <= 2.5 else root + aspect)
        if area_ratio > 2.5:
            ctx.warn("small_flanges", "The flanges are small against the web: the reduced tension field is used.")
    vn = vp * (c + field)
    out = {
        "design_resistance": v["shear_factor"] * vn,
        "nominal_resistance": vn,
        "buckling_resistance": c * vp,
        "tension_field_resistance": field * vp,
        "plastic_shear": vp,
        "shear_ratio": c,
        "buckling_coefficient": k,
        "slenderness": slenderness,
    }
    if area_ratio is not None:
        out["web_flange_ratio"] = area_ratio
    if v["shear_force"] is not None:
        out["web_shear"] = v["shear_force"] / cos(radians(v["web_angle"]))
        out["utilisation"] = out["web_shear"] / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a bridge girder web (AASHTO LRFD)",
        version="1.0.0",
        summary="Shear resistance of an unstiffened web, an end panel or an interior panel of a steel plate or tub girder, with shear buckling and the tension field.",
        keywords=(
            "AASHTO 6.10.9 web shear resistance",
            "bridge plate girder shear buckling",
            "tension field action interior panel",
            "end panel shear steel girder",
            "transverse stiffener spacing bridge girder",
            "桥梁钢板梁 腹板 抗剪承载力 AASHTO",
            "拉力场 中间区格 端区格",
            "钢梁 横向加劲肋 间距 抗剪",
        ),
        inputs=(
            Param(
                "panel_type",
                "Panel of the web: unstiffened, end (next to a bearing) or interior.",
                kind="choice",
                choices=("unstiffened", "end", "interior"),
            ),
            Param("web_depth", "Web depth. Along the slope for an inclined web.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="F_yw", **_POS),
            Param(
                "stiffener_spacing",
                "Distance between the transverse stiffeners. For stiffened panels.",
                unit="mm",
                symbol="d_o",
                required=False,
                **_POS,
            ),
            Param(
                "flange_area",
                "Area of both steel flanges together. For interior panels.",
                unit="mm^2",
                symbol="ΣA_f",
                required=False,
                **_POS,
            ),
            Param(
                "shear_force",
                "Factored vertical shear on one web.",
                unit="kN",
                symbol="V_u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "web_angle",
                "Angle of the web from the vertical.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Vertical web.",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for shear.",
                unit="1",
                symbol="φ_v",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design shear resistance of one web.", "kN", "φ_v·V_n"),
            Output("nominal_resistance", "Nominal shear resistance.", "kN", "V_n"),
            Output("utilisation", "Shear in the web over the design resistance.", "1", "U"),
            Output("buckling_resistance", "Shear buckling resistance.", "kN", "V_cr"),
            Output("tension_field_resistance", "Part of the tension field.", "kN", "V_tf"),
            Output("web_shear", "Shear in the plane of the web.", "kN", "V_ui", intermediate=True),
            Output("plastic_shear", "Plastic shear force.", "kN", "V_p", intermediate=True),
            Output("shear_ratio", "Shear buckling over shear yielding.", "1", "C", intermediate=True),
            Output("buckling_coefficient", "Shear buckling coefficient.", "1", "k", intermediate=True),
            Output("slenderness", "Web slenderness.", "1", "D/t_w", intermediate=True),
            Output("web_flange_ratio", "Twice the web area over the flange area.", "1", "r_A", intermediate=True),
        ),
        formulas=(
            "V_p = 0.58·F_yw·D·t_w, V_cr = C·V_p, V_ui = V_u/cos θ",
            "k = 5 (unstiffened or d_o > 3·D), k = 5 + 5/(d_o/D)² (stiffened)",
            "D/t_w ≤ 1.12·√(E·k/F_yw): C = 1",
            "D/t_w ≤ 1.40·√(E·k/F_yw): C = 1.12·√(E·k/F_yw)/(D/t_w)",
            "D/t_w > 1.40·√(E·k/F_yw): C = 1.57·E·k/(F_yw·(D/t_w)²)",
            "Unstiffened and end panels: V_n = C·V_p",
            "Interior: V_n = V_p·[C + 0.87·(1 − C)/√(1 + (d_o/D)²)] for r_A ≤ 2.5",
            "Interior: V_n = V_p·[C + 0.87·(1 − C)/(√(1 + (d_o/D)²) + d_o/D)] for r_A > 2.5",
            "r_A = 2·D·t_w/ΣA_f",
        ),
        assumptions=(
            "The web has no longitudinal stiffener and constant depth in the panel.",
            "The transverse stiffeners meet the stiffness rule of mechanical/G-7186.",
            "End panels get no tension field, and their stiffener spacing is at most 1.5·D.",
        ),
        limitations=(
            "Bending is checked on its own. The standard needs no interaction of shear and bending.",
            "Shear carried by a sloping bottom flange is left out.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("behavior", "5.3.8 (equations 5.3.8-1 to 5.3.8-9)"),
            fhwa("i_girder", "10.2.3.3 and 10.3 (AASHTO LRFD 6.10.9)"),
            fhwa("straight_tub", "8.5.1.2 (inclined webs)"),
        ),
        related=(
            "mechanical/G-7186",
            "mechanical/G-5107",
        ),
        formula=_formula,
    )
)
