"""mechanical/R-5502 — Ductile wall in an earthquake (EN 1998-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1998_1,
)

CALC_ID = "mechanical/R-5502"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    high = v["ductility"] == "high"
    length, web, clear = v["length"], v["thickness"], v["storey_height"] * 1e3
    height = v["wall_height"] * 1e3
    if v["core_width"] >= web:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: core_width must be below thickness.",
            hint="It is measured between the centre lines of the hoops.",
        )
    if length < 4.0 * web * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: a wall is at least four times as long as thick.", hint="Design it as a column."
        )
    q, basic, resisting, moment = (
        v["behaviour_factor"],
        v["basic_behaviour_factor"],
        v["resisting_moment"],
        v["design_moment"],
    )
    fcd, fyd = v["long_term_factor"] * f / 1.5, fy / 1.15
    slender = height / length > 2.0
    if not high:
        factor = 1.5
    elif slender:
        if v["spectrum_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a slender wall of class high needs spectrum_ratio.",
                hint="Ordinate of the elastic spectrum at the end of its plateau over the ordinate at the first period of the building.",
            )
        factor = q * math.sqrt((1.2 * resisting / (q * moment)) ** 2 + 0.1 * v["spectrum_ratio"] ** 2)
        factor = max(min(factor, q), 1.5)
    else:
        factor = min(1.2 * resisting / moment, q)
    region = min(max(length, height / 6.0), 2.0 * length, clear if v["storeys"] <= 6.0 else 2.0 * clear)
    axial = v["axial_force"] * 1e3 / (length * web * fcd)
    limit = 0.35 if high else 0.40
    if v["first_period"] >= v["corner_period"]:
        ductility = 2.0 * basic * moment / resisting - 1.0
    else:
        ductility = 1.0 + 2.0 * (basic * moment / resisting - 1.0) * v["corner_period"] / v["first_period"]
    ductility = max(ductility, 1.0) * (1.5 if v["steel_class"] == "B" else 1.0)
    pressed = axial + v["web_ratio"] / 100.0 * fyd / fcd
    confined = max(30.0 * ductility * pressed * fyd / 2.0e5 * web / v["core_width"] - 0.035, 0.0)
    depth = min(pressed * length * web / v["core_width"], length)
    strain = 0.0035 + 0.1 * confined
    least = max(0.15 * length, 1.5 * web)
    end = max(depth * (1.0 - 0.0035 / strain), least)
    short = end <= max(2.0 * web, 0.2 * length) * (1.0 + 1e-9)
    thick = max(200.0, clear / (15.0 if short else 10.0))
    result = {
        "design_shear": factor * v["shear"],
        "shear_factor": factor,
        "critical_height": region / 1e3,
        "axial_ratio": axial,
        "axial_limit": limit,
        "curvature_ductility": ductility,
        "confinement": confined,
        "neutral_depth": depth,
        "end_length": end,
        "least_web": max(150.0, clear / 20.0),
        "least_end": thick,
    }
    floor = 0.12 if high else 0.08
    if v["confinement_effect"] is not None:
        result["hoop_ratio"] = max(confined / v["confinement_effect"], floor)
    if axial > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_much_axial",
            f"The axial force is above {limit:.2f} times the strength of the concrete. Make the wall thicker or longer.",
        )
    if web < max(150.0, clear / 20.0) * (1.0 - 1e-9):
        ctx.warn("web_too_thin", "The web is thinner than the code allows.")
    if not high and axial <= 0.15 * (1.0 + 1e-9):
        ctx.warn(
            "confinement_not_needed", "With so little axial force, class medium lets the ends follow EN 1992-1-1 alone."
        )
    elif web < thick * (1.0 - 1e-9):
        ctx.warn("end_too_thin", "The confined ends must be thicker than this wall, so widen the ends.")
    if not slender and not high:
        ctx.warn("squat_wall", "The factor 1.5 is used for this squat wall too.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ductile wall in an earthquake (EN 1998-1)",
        version="1.0.0",
        summary="Design shear force, height of the critical region, limit of the axial force, and confined ends of a ductile concrete wall, to EN 1998-1, 5.4.2.4, 5.4.3.4 and 5.5.3.4.",
        keywords=(
            "ductile wall",
            "shear wall",
            "capacity design",
            "shear magnification",
            "boundary element",
            "critical region",
            "curvature ductility",
            "EN 1998",
            "Eurocode 8",
            "欧标抗震墙",
            "剪力放大系数",
            "约束边缘构件",
        ),
        inputs=(
            Param("ductility", "Ductility class of the building.", kind="choice", choices=("medium", "high")),
            positive("length", "Length of the wall.", "mm", "l_w"),
            positive("thickness", "Thickness of the web and of the ends.", "mm", "b_w"),
            positive(
                "core_width",
                "Width of the confined core at the ends, between the centre lines of the hoops.",
                "mm",
                "b_o",
            ),
            positive("wall_height", "Height of the whole wall above its base.", "m", "h_w"),
            positive("storey_height", "Clear height of the storey at the base.", "m", "h_s"),
            positive("storeys", "Number of storeys.", "1", "n"),
            CYLINDER,
            BAR_STRENGTH,
            not_negative("axial_force", "Design axial compression in the earthquake.", "kN", "N_Ed"),
            positive("shear", "Shear force at the base from the analysis.", "kN", "V'_Ed"),
            positive("design_moment", "Bending moment at the base from the analysis.", "kN*m", "M_Ed"),
            positive("resisting_moment", "Design bending strength at the base with the real bars.", "kN*m", "M_Rd"),
            Param("behaviour_factor", "Behaviour factor q of the design.", unit="1", symbol="q", hard_min=1.5),
            Param(
                "basic_behaviour_factor",
                "Basic value q_o of the behaviour factor (Table 5.1).",
                unit="1",
                symbol="q_o",
                hard_min=1.5,
            ),
            positive("first_period", "First period of the building in this direction.", "s", "T_1"),
            positive("corner_period", "Period at the end of the plateau of the spectrum.", "s", "T_C"),
            positive(
                "spectrum_ratio",
                "Elastic spectrum at T_C over the elastic spectrum at T_1. For slender walls of class high.",
                "1",
                "S_r",
                False,
            ),
            not_negative("web_ratio", "Ratio of the upright web bars.", "percent", "ρ_v"),
            Param(
                "steel_class",
                "Ductility class of the bars by EN 1992-1-1, Annex C. Class high needs C.",
                kind="choice",
                choices=("B", "C"),
                default="B",
                default_reason="the safe choice",
            ),
            Param(
                "confinement_effect",
                "Effectiveness of the hoops, 5.4.3.2.2 (8). Gives the ratio of the hoops.",
                unit="1",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            ALPHA_CC,
        ),
        outputs=(
            Output("design_shear", "Design shear force.", "kN", "V_Ed"),
            Output("shear_factor", "Factor on the shear force of the analysis.", "1", "ε"),
            Output("critical_height", "Height of the critical region above the base.", "m", "h_cr"),
            Output("axial_ratio", "Axial force over the strength of the concrete section.", "1", "ν_d"),
            Output("axial_limit", "Largest allowed value of it.", "1", "ν_max"),
            Output("curvature_ductility", "Curvature ductility that the base needs.", "1", "μ_φ"),
            Output("confinement", "Confinement that the ends need, as α·ω_wd.", "1", "ω_a"),
            Output("hoop_ratio", "Mechanical ratio by volume of the hoops. Only with confinement_effect.", "1", "ω_wd"),
            Output("neutral_depth", "Depth of the compression zone.", "mm", "x_u"),
            Output("end_length", "Least length of the confined ends.", "mm", "l_c"),
            Output("least_web", "Least thickness of the web.", "mm", "b_1"),
            Output("least_end", "Least thickness of the confined ends.", "mm", "b_2"),
        ),
        formulas=(
            "V_Ed = ε·V'_Ed, class medium: ε = 1.5",
            "class high, h_w/l_w > 2: ε = q·√[(1.2·M_Rd/(q·M_Ed))² + 0.1·S_r²], from 1.5 to q",
            "class high, h_w/l_w ≤ 2: ε = 1.2·M_Rd/M_Ed, not above q",
            "h_cr = max(l_w, h_w/6), not above 2·l_w, nor h_s (up to 6 storeys) or 2·h_s (above)",
            "ν_d = N_Ed/(l_w·b_w·f_cd), ν_max = 0.40 medium, 0.35 high",
            "μ_φ = 2·q_M − 1 for T_1 ≥ T_C, 1 + 2·(q_M − 1)·T_C/T_1 for T_1 < T_C, q_M = q_o·M_Ed/M_Rd",
            "steel of class B: 1.5·μ_φ",
            "ω_a = 30·μ_φ·(ν_d + ω_v)·ε_yd·b_w/b_o − 0.035, ω_v = ρ_v·f_yd/f_cd, ε_yd = f_yd/E_s",
            "x_u = (ν_d + ω_v)·l_w·b_w/b_o",
            "l_c = max[x_u·(1 − 0.0035/ε_c), 0.15·l_w, 1.5·b_w], ε_c = 0.0035 + 0.1·ω_a",
            "ω_wd = max(ω_a/α, 0.08), high: 0.12",
            "b_1 = max(150 mm, h_s/20), b_2 = max(200 mm, h_s/15), or h_s/10 for l_c > max(2·b_w, 0.2·l_w)",
        ),
        assumptions=(
            "The wall is a rectangle and yields only at its base.",
            "The length l_c is measured from the hoop near the edge.",
        ),
        limitations=(
            SCOPE_EN,
            "Amendment A1:2013 of EN 1998-1 was not read.",
            "The shear strength, sliding at joints and the shear envelope of dual systems are not part of this. In dual systems the shear at the top is at least half of that at the base (5.4.2.4 (8)).",
            "Shift the moment envelope upwards by the tension shift, 5.4.2.4 (5).",
            "The ends hold at least 0.5 % of upright bars. In class high the web has at least 0.2 % each way.",
            "For flanged walls use 5.4.3.4.2 (5).",
        ),
        sources=(
            en1998_1("5.4.2.4, 5.5.2.4", "Design shear force of walls."),
            en1998_1("5.4.3.4, 5.5.3.4, 5.4.1.2.3", "Critical region, axial force, confined ends and thickness."),
            en1998_1("5.2.3.4", "Curvature ductility."),
        ),
        related=(
            "mechanical/R-5501",
            "mechanical/R-5507",
            "mechanical/R-5101",
        ),
        formula=_formula,
    )
)
