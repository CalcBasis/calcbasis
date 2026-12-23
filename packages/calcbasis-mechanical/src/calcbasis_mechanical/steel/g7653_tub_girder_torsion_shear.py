"""mechanical/G-7653 — torsional shear in a steel tub or box girder, after the FHWA superstructure manual 6.4.8.3.2 and 6.5.7.1.2."""

from __future__ import annotations

from math import degrees, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7653"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    top, bottom = v["top_width"], v["bottom_width"]
    steel, deck = v["steel_depth"], v["composite_depth"]
    if v["composite_torque"] and deck is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a composite torque needs composite_depth. No result is returned.",
            hint="It runs from mid-thickness of the bottom flange to mid-thickness of the deck.",
        )
    if deck is not None and deck < steel:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the composite section is shallower than the steel tub. No result is returned.",
            hint="composite_depth runs up to mid-thickness of the deck.",
        )
    mean = 0.5 * (top + bottom)
    lean = 0.5 * abs(top - bottom)
    # the web runs over the steel depth; its length follows the slope
    web = sqrt(steel**2 + lean**2)
    area = mean * steel
    # kN·m/mm² = 1e6 N/mm
    first = v["steel_torque"] * 1e6 / (2.0 * area)
    out = {"steel_area": area / 100.0}
    second = 0.0
    if deck is not None:
        out["composite_area"] = mean * deck / 100.0
        second = v["composite_torque"] * 1e6 / (2.0 * mean * deck)
    flow = first + second
    out["shear_flow"] = flow
    out["flange_shear_stress"] = flow / v["bottom_thickness"]
    out["flange_shear_resistance"] = 0.75 * v["shear_factor"] * v["flange_yield"] / sqrt(3.0)
    out["flange_ratio"] = out["flange_shear_stress"] / out["flange_shear_resistance"]
    if out["flange_ratio"] > 1.0:
        ctx.warn("flange_shear", "The torsional shear stress in the box flange is above its limit.")
    out["web_torsion_shear"] = flow * web / 1000.0
    bending = 0.5 * v["vertical_shear"] * web / steel
    out["web_shear"] = bending + out["web_torsion_shear"]
    out["other_web_shear"] = bending - out["web_torsion_shear"]
    out["web_shear_stress"] = out["web_shear"] * 1000.0 / (web * v["web_thickness"])
    if v["top_thickness"] is not None:
        around = top / v["top_thickness"] + bottom / v["bottom_thickness"] + 2.0 * web / v["web_thickness"]
        out["torsion_constant"] = 4.0 * area**2 / around / 1e4
        # rad/mm to deg/m
        out["twist_rate"] = (
            degrees(v["steel_torque"] * 1e6 / (v["shear_modulus"] * out["torsion_constant"] * 1e4)) * 1000.0
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional shear in a steel tub or box girder: bottom flange, both webs and torsion constant (AASHTO LRFD)",
        version="1.0.0",
        summary="Shear flow from torque on the steel tub and on the composite box, the shear stress in the bottom flange against its limit, and the shear along each inclined web from bending and torsion together.",
        keywords=(
            "tub girder torsion shear flow T/(2A) web shear",
            "box girder bottom flange torsional shear stress limit",
            "inclined web shear Vu/cos bridge box girder",
            "St. Venant torsion constant tub girder equivalent plate",
            "槽形钢梁 扭转 剪力流 腹板剪力",
            "箱梁 底板 扭转剪应力 钢桥",
            "斜腹板 剪力 弯扭 箱形钢梁",
        ),
        inputs=(
            Param(
                "top_width", "Distance between the webs at the top, centre to centre.", unit="mm", symbol="b_t", **_POS
            ),
            Param(
                "bottom_width",
                "Distance between the webs at the bottom, centre to centre.",
                unit="mm",
                symbol="b_b",
                **_POS,
            ),
            Param(
                "steel_depth",
                "Depth from mid-thickness of the bottom flange to the plane of the top lateral bracing.",
                unit="mm",
                symbol="h_s",
                **_POS,
            ),
            Param(
                "composite_depth",
                "Depth from mid-thickness of the bottom flange to mid-thickness of the deck.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param("bottom_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_b", **_POS),
            Param("web_thickness", "Thickness of one web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "top_thickness",
                "Thickness of the plate that is equal to the top lateral bracing, for the torsion constant.",
                unit="mm",
                symbol="t_eq",
                required=False,
                **_POS,
            ),
            Param(
                "steel_torque",
                "Factored torque on the steel tub, before the deck has hardened.",
                unit="kN*m",
                symbol="T_s",
                hard_min=0.0,
            ),
            Param(
                "composite_torque",
                "Factored torque on the composite box.",
                unit="kN*m",
                symbol="T_c",
                hard_min=0.0,
                default=0.0,
                default_reason="Construction stage.",
            ),
            Param(
                "vertical_shear",
                "Factored vertical shear on the whole girder from bending.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                default=0.0,
                default_reason="Torsion only.",
            ),
            Param("flange_yield", "Yield strength of the bottom flange.", unit="MPa", symbol="F_yf", **_POS),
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
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=77200.0,
                default_reason="Steel, 11,200 ksi.",
                **_POS,
            ),
        ),
        outputs=(
            Output("flange_ratio", "Torsional shear stress of the bottom flange over its limit.", "1", "η_f"),
            Output("flange_shear_stress", "Torsional shear stress in the bottom flange.", "MPa", "f_v"),
            Output("flange_shear_resistance", "Limit of the torsional shear stress in a box flange.", "MPa", "F_vr"),
            Output("web_shear", "Factored shear along the more loaded web.", "kN", "V_ui"),
            Output("other_web_shear", "Factored shear along the other web. Negative means reversed.", "kN", "V_uo"),
            Output("web_shear_stress", "Mean shear stress in the more loaded web.", "MPa", "τ_w"),
            Output("shear_flow", "Shear flow from both torques.", "N/mm", "f"),
            Output("web_torsion_shear", "Part of the web shear from torsion.", "kN", "V_T"),
            Output("torsion_constant", "Torsion constant of the steel tub with its lateral bracing.", "cm^4", "J"),
            Output("twist_rate", "Twist per metre from the torque on the steel tub.", "deg/m", "ϑ"),
            Output("steel_area", "Enclosed area of the steel tub.", "cm^2", "A_s", intermediate=True),
            Output("composite_area", "Enclosed area of the composite box.", "cm^2", "A_c", intermediate=True),
        ),
        formulas=(
            "A_s = h_s·(b_t + b_b)/2, A_c = h_c·(b_t + b_b)/2",
            "f = T_s/(2·A_s) + T_c/(2·A_c)",
            "f_v = f/t_b ≤ F_vr = 0.75·φ_v·F_yf/√3",
            "D_w = √(h_s² + ((b_t − b_b)/2)²), cosθ = h_s/D_w",
            "V_ui = V/(2·cosθ) + f·D_w, V_uo = V/(2·cosθ) − f·D_w",
            "τ_w = V_ui/(D_w·t_w)",
            "J = 4·A_s²/(b_t/t_eq + b_b/t_b + 2·D_w/t_w)",
            "ϑ = T_s/(G·J)",
        ),
        assumptions=(
            "The section keeps its shape, with cross-frames inside the box.",
            "Each web takes half of the vertical shear from bending. Warping shear is left out, as AASHTO LRFD allows.",
        ),
        limitations=(
            "Add the largest torque and the largest shear of the same sign for a safe result, also if they do not occur together.",
            "Check the web itself with G-7182, with the depth taken along the slope.",
            "The shear in the deck and the force in the lateral bracing are separate checks. G-7180 gives the equivalent plate.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("superstructures", "6.4.8.3.2 (pages 6.274 to 6.278) and 6.5.7.1.2 (page 6.612)", ""),
            fhwa(
                "curved_tub",
                "Section G2-1, article 6.11.3.2 and 6.11.1.1 (pages 68 to 69), and 7.7.1.3 (page 79)",
                "The example gives 7,921 and 8,750 in², 0.40 and 1.15 ksi.",
            ),
        ),
        related=(
            "mechanical/G-7180",
            "mechanical/G-7182",
            "mechanical/G-7618",
        ),
        formula=_formula,
    )
)
