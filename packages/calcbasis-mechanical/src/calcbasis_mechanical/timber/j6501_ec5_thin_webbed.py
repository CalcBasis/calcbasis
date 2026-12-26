"""mechanical/J-6501 — glued beam with thin webs of board (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, column_factor, en1995, missing, scope_error

CALC_ID = "mechanical/J-6501"


def _formula(v, ctx):
    webs = 1 if v["section"] == "i" else 2
    width, flange, thin, clear = v["flange_width"], v["flange_depth"], v["web_thickness"], v["web_height"]
    if clear > 70.0 * thin * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the web is {clear / thin:.0f} times as high as thick and the rule ends at 70.",
            "Take a thicker web or analyse its buckling.",
        )
    total = clear + 2.0 * flange
    stiffness = v["flange_modulus"] * width * (total**3 - clear**3) / 12.0
    stiffness += v["web_modulus"] * webs * thin * total**3 / 12.0
    curve = 1e6 * v["moment"] / stiffness
    edge = v["flange_modulus"] * curve * total / 2.0
    middle = v["flange_modulus"] * curve * (clear + flange) / 2.0
    web = v["web_modulus"] * curve * total / 2.0
    factor = 1.0
    if v["unbraced_length"] is not None:
        if v["flange_compression_k"] is None or v["flange_modulus_5"] is None:
            raise missing(
                CALC_ID, "unbraced_length needs flange_compression_k and flange_modulus_5.", "Give both values."
            )
        slender = math.sqrt(12.0) * 1000.0 * v["unbraced_length"] / width
        relative = slender / math.pi * math.sqrt(v["flange_compression_k"] / v["flange_modulus_5"])
        factor = column_factor(relative, "solid")
    capacity = webs * thin * min(clear, 35.0 * thin) * (1.0 + flange / clear) * v["panel_shear_strength"] / 1000.0
    static = width * flange * (clear + flange) / 2.0
    glue = 1000.0 * v["shear"] * v["flange_modulus"] * static / (stiffness * 2.0 * flange)
    reach = thin / 2.0 if webs == 1 else thin
    strength = v["rolling_shear_strength"] * min(1.0, 4.0 * reach / flange) ** 0.8
    uses = {
        "flange_use": max(
            edge / v["flange_bending_strength"],
            middle / v["flange_tension_strength"],
            middle / (factor * v["flange_compression_strength"]),
        ),
        "web_use": web / min(v["web_tension_strength"], v["web_compression_strength"]),
        "shear_use": v["shear"] / capacity,
        "glue_use": glue / strength,
    }
    if max(uses.values()) > 1.0 + 1e-9:
        ctx.warn("overloaded", "A part of the beam is not strong enough. Look at the four utilizations.")
    return {
        "stiffness": stiffness / 1e9,
        "edge_stress": edge,
        "flange_stress": middle,
        "web_stress": web,
        "buckling_factor": factor,
        "web_shear_capacity": capacity,
        "glue_stress": glue,
        "glue_strength": strength,
        **uses,
        "utilization": max(uses.values()),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glued beam with thin webs of board (Eurocode 5)",
        version="1.0.0",
        summary="Stresses in the timber flanges, the board webs and the glue lines of an I or box beam, with shear buckling of the webs and sideways buckling of the flange.",
        keywords=(
            "thin-webbed beam",
            "I-joist",
            "box beam",
            "plywood web",
            "OSB web",
            "glue line",
            "薄腹梁",
            "工字梁",
            "箱形梁",
            "胶合梁",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "section",
                "i: one web between two flange halves. box: two webs outside the flanges.",
                kind="choice",
                choices=("i", "box"),
            ),
            Param(
                "flange_width",
                "Timber width of a flange without the webs.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_depth", "Depth of each flange.", unit="mm", symbol="h_f", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "web_thickness", "Thickness of one web.", unit="mm", symbol="b_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "web_height",
                "Clear distance between the flanges.",
                unit="mm",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_modulus",
                "Modulus of elasticity of the flanges.",
                unit="MPa",
                symbol="E_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_modulus",
                "Modulus of elasticity of the webs in bending in their plane.",
                unit="MPa",
                symbol="E_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("moment", "Design moment.", unit="kN*m", symbol="M_d", hard_min=0.0, hard_min_exclusive=True),
            Param("shear", "Design shear force.", unit="kN", symbol="V_d", hard_min=0.0),
            Param(
                "flange_bending_strength",
                "Design bending strength of the flanges.",
                unit="MPa",
                symbol="f_m,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_tension_strength",
                "Design tensile strength of the flanges.",
                unit="MPa",
                symbol="f_t,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_compression_strength",
                "Design compressive strength of the flanges.",
                unit="MPa",
                symbol="f_c,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_tension_strength",
                "Design tensile strength of the webs in their plane.",
                unit="MPa",
                symbol="f_t,w,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_compression_strength",
                "Design compressive strength of the webs in their plane.",
                unit="MPa",
                symbol="f_c,w,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_shear_strength",
                "Design panel shear strength of the webs.",
                unit="MPa",
                symbol="f_v,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rolling_shear_strength",
                "Design planar (rolling) shear strength of the webs.",
                unit="MPa",
                symbol="f_v,90,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unbraced_length",
                "Distance between the points that hold the compressed flange. Leave out if it is held all along.",
                unit="m",
                symbol="l_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_compression_k",
                "Characteristic compressive strength of the flanges, for the unbraced length.",
                unit="MPa",
                symbol="f_c,0,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_modulus_5",
                "Modulus of elasticity of the flanges, 5 % value, for the unbraced length.",
                unit="MPa",
                symbol="E_0,05",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stiffness", "Bending stiffness.", "kN*m**2", "EI"),
            Output("edge_stress", "Stress at the edge of a flange.", "MPa", "σ_f,max"),
            Output("flange_stress", "Stress in the middle of a flange.", "MPa", "σ_f"),
            Output("web_stress", "Stress at the edge of a web.", "MPa", "σ_w"),
            Output("buckling_factor", "Factor for sideways buckling of the flange.", "1", "k_c"),
            Output("web_shear_capacity", "Design shear capacity of all webs.", "kN", "V_R"),
            Output("glue_stress", "Mean shear stress between a web and a flange.", "MPa", "τ_g"),
            Output("glue_strength", "Strength there with the factor for deep flanges.", "MPa", "f_g"),
            Output("flange_use", "Utilization of the flanges.", "1", "U_f"),
            Output("web_use", "Utilization of the webs in bending.", "1", "U_w"),
            Output("shear_use", "Utilization of the webs in shear.", "1", "U_v"),
            Output("glue_use", "Utilization of the glue lines.", "1", "U_g"),
            Output("utilization", "Largest utilization.", "1", "U"),
        ),
        formulas=(
            "EI = E_f·b·(H³ - h_w³)/12 + E_w·n_w·b_w·H³/12, H = h_w + 2·h_f",
            "σ_f,max = E_f·M_d·H/(2·EI) ≤ f_m,d",
            "σ_f = E_f·M_d·(h_w + h_f)/(2·EI) ≤ f_t,0,d and ≤ k_c·f_c,0,d",
            "k_c from λ = √12·l_c/b",
            "V_R = n_w·b_w·min(h_w, 35·b_w)·(1 + h_f/h_w)·f_v,0,d, h_w ≤ 70·b_w",
            "τ_g = V_d·E_f·S_f/(EI·2·h_f), S_f = b·h_f·(h_w + h_f)/2",
            "f_g = f_v,90,d·min(1, (4·b_ef/h_f)^0.8), b_ef = b_w/2 (i), b_w (box)",
        ),
        assumptions=(
            "Both flanges are alike, and the webs run over the full depth. Strain is linear over the depth.",
            "Each flange touches the webs on two glued faces: both sides of the one web, or one side of each of the two webs.",
        ),
        limitations=(
            EC5_SCOPE,
            "Glued splices of the webs and flanges, holes and the bearing at the supports need their own checks.",
            "For the final state divide each modulus by 1 + k_def of its material and check again: the board creeps more, so the flanges take a larger share.",
            "The deflection of such beams has a large part from shear of the web, which the stiffness here leaves out.",
            "The buckling factor takes the curve of solid timber and the width of the timber alone.",
        ),
        sources=(en1995("9.1.1", "Equations 9.1 to 9.11 and Figure 9.1."),),
        related=(
            "mechanical/J-6502",
            "mechanical/J-6503",
            "mechanical/J-6708",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)
