"""mechanical/G-7183 — lateral bending of a girder flange from deck overhang brackets, wind, curvature and sloping webs."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7183"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    b, t, length = v["flange_width"], v["flange_thickness"], v["unbraced_length"]
    ratio = None
    line, point = v["lateral_line_load"], v["lateral_point_load"]
    if v["bracket_line_load"] or v["bracket_point_load"]:
        if v["bracket_arm"] is None or v["bracket_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bracket loads need bracket_arm and bracket_height. No result is returned.",
                hint="Enter the distance of the load from the web, and the height between the bracket forces.",
            )
        ratio = v["bracket_arm"] / v["bracket_height"]
        line += v["bracket_line_load"] * ratio
        point += v["bracket_point_load"] * ratio
    m_line = line * length**2 / 12.0
    m_point = point * length / 8.0
    m_wind = v["wind_line_load"] * length**2 / 10.0
    m_curve = 0.0
    if v["curve_radius"] is not None:
        if v["moment"] is None or v["girder_depth"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a curved girder needs moment and girder_depth. No result is returned.",
                hint="Enter the factored bending moment and the depth between the flanges.",
            )
        if length > v["curve_radius"] / 10.0:
            ctx.warn("long_panel", "The unbraced length is above a tenth of the radius.")
        m_curve = abs(v["moment"]) * length**2
        m_curve /= v["curvature_divisor"] * v["curve_radius"] * v["girder_depth"] / 1000.0
    total = m_line + m_point + m_wind + m_curve
    if total == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no lateral load is given. No result is returned.",
            hint="Enter a bracket load, a lateral load, a wind load, or a radius with the moment.",
        )
    modulus = t * b**2 / 6.0
    stress = v["amplification"] * total * 1e6 / modulus
    limit = 0.6 * v["yield_strength"]
    out = {
        "lateral_stress": stress,
        "lateral_moment": total,
        "utilisation": stress / limit,
        "stress_limit": limit,
        "line_load_moment": m_line,
        "point_load_moment": m_point,
        "wind_moment": m_wind,
        "curvature_moment": m_curve,
        "section_modulus": modulus / 1000.0,
    }
    if ratio is not None:
        out["bracket_ratio"] = ratio
    if stress > limit:
        ctx.warn("stress_limit", "The lateral bending stress is above 0.6 of the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral bending of a bridge girder flange (deck overhang, wind, curvature)",
        version="1.0.0",
        summary="Lateral bending moment and stress in the flange of a steel bridge girder between two braces, from deck overhang brackets, wind, curvature and other lateral loads.",
        keywords=(
            "flange lateral bending stress",
            "deck overhang bracket exterior girder",
            "curved girder flange lateral bending moment",
            "wind load on bottom flange bridge girder",
            "AASHTO 6.10.1.6 lateral bending",
            "钢梁 翼缘 侧向弯曲 应力",
            "悬臂模板托架 外侧主梁",
            "曲线梁 翼缘 侧弯",
        ),
        inputs=(
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param("unbraced_length", "Distance between the braces of the flange.", unit="m", symbol="L_b", **_POS),
            Param("yield_strength", "Yield strength of the flange.", unit="MPa", symbol="F_yf", **_POS),
            Param(
                "bracket_line_load",
                "Factored vertical load on the overhang brackets, per length of girder.",
                unit="kN/m",
                symbol="p_v",
                default=0.0,
                default_reason="No bracket load.",
                hard_min=0.0,
            ),
            Param(
                "bracket_point_load",
                "Factored vertical point load on the brackets, such as a finishing machine.",
                unit="kN",
                symbol="P_v",
                default=0.0,
                default_reason="No point load.",
                hard_min=0.0,
            ),
            Param(
                "bracket_arm",
                "Horizontal distance from the load to the web.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "bracket_height",
                "Height between the horizontal bracket forces.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "lateral_line_load",
                "Other factored lateral load on the flange, such as the share of sloping webs.",
                unit="kN/m",
                symbol="F_l",
                default=0.0,
                default_reason="No other lateral load.",
                hard_min=0.0,
            ),
            Param(
                "lateral_point_load",
                "Other factored lateral point load at mid length.",
                unit="kN",
                symbol="P_l",
                default=0.0,
                default_reason="No other point load.",
                hard_min=0.0,
            ),
            Param(
                "wind_line_load",
                "Factored wind load on the flange.",
                unit="kN/m",
                symbol="W",
                default=0.0,
                default_reason="No wind.",
                hard_min=0.0,
            ),
            Param(
                "curve_radius",
                "Radius of the girder. For curved girders.",
                unit="m",
                symbol="R",
                required=False,
                **_POS,
            ),
            Param(
                "moment", "Factored bending moment of the girder in the panel.", unit="kN*m", symbol="M", required=False
            ),
            Param("girder_depth", "Distance between the flanges.", unit="mm", symbol="D", required=False, **_POS),
            Param(
                "curvature_divisor",
                "Divisor N of the curvature moment.",
                unit="1",
                symbol="N",
                default=12.0,
                default_reason="Value in the curved tub girder example. Past practice also used 10.",
                hard_min=10.0,
                hard_max=12.0,
            ),
            Param(
                "amplification",
                "Second-order amplification factor.",
                unit="1",
                symbol="AF",
                default=1.0,
                default_reason="Tension flange, or a short unbraced length. Take it from mechanical/G-7184 for a compression flange.",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("lateral_stress", "Lateral bending stress at the flange tips.", "MPa", "f_l"),
            Output("lateral_moment", "Total lateral bending moment, without amplification.", "kN*m", "M_l"),
            Output("utilisation", "Lateral bending stress over its limit.", "1", "U"),
            Output("stress_limit", "Limit of the lateral bending stress.", "MPa", "0.6·F_yf"),
            Output("line_load_moment", "Moment from lateral line loads.", "kN*m", "M_1", intermediate=True),
            Output("point_load_moment", "Moment from lateral point loads.", "kN*m", "M_2", intermediate=True),
            Output("wind_moment", "Moment from wind.", "kN*m", "M_w", intermediate=True),
            Output("curvature_moment", "Moment from curvature.", "kN*m", "M_LAT", intermediate=True),
            Output(
                "section_modulus",
                "Section modulus of the flange about the vertical axis.",
                "cm^3",
                "S_f",
                intermediate=True,
            ),
            Output("bracket_ratio", "Lateral force over the vertical bracket load.", "1", "a/h", intermediate=True),
        ),
        formulas=(
            "F_l,tot = F_l + p_v·a/h, P_l,tot = P_l + P_v·a/h",
            "M_1 = F_l,tot·L_b²/12, M_2 = P_l,tot·L_b/8",
            "M_w = W·L_b²/10",
            "M_LAT = M·L_b²/(N·R·D)",
            "M_l = M_1 + M_2 + M_w + M_LAT",
            "f_l = AF·M_l/S_f ≤ 0.6·F_yf, S_f = t_f·b_f²/6",
        ),
        assumptions=(
            "The flange is continuous over many braces of equal spacing, so the end moments are those of a fixed beam.",
            "All parts are added with the same sign at the worst point.",
            "The web does not help the flange in lateral bending.",
        ),
        limitations=(
            "Bending of the web from the bracket force at its lower end is not checked.",
            "Skewed supports with staggered cross-frames need an analysis.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("straight_tub", "8.2 (deck overhang loads and sloping webs)"),
            fhwa("curved_tub", "7.7 (curvature moment)"),
            fhwa("i_girder", "10.2.4.1 (wind, AASHTO LRFD C4.6.2.7.1)"),
        ),
        related=(
            "mechanical/G-7184",
            "mechanical/G-7178",
        ),
        formula=_formula,
    )
)
