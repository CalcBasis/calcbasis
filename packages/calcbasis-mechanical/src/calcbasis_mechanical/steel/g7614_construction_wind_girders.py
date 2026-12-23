"""mechanical/G-7614 — wind on steel bridge girders before the deck is cast, after design example 1 of the FHWA handbook."""

from __future__ import annotations

from math import hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7614"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# (moment in the span, moment at the fixed end, shear at the fixed end, deflection E·I·δ/(W·L⁴))
_ENDS = {
    "simple": (1.0 / 8.0, 0.0, 0.5, 5.0 / 384.0),
    "propped": (9.0 / 128.0, 1.0 / 8.0, 5.0 / 8.0, 1.0 / 185.0),
    "fixed": (1.0 / 24.0, 1.0 / 12.0, 0.5, 1.0 / 384.0),
}


def _formula(v, ctx):
    span, count = v["effective_span"], v["girders"]
    load = v["load_factor"] * v["wind_pressure"] * v["exposed_height"] / 1000.0
    middle, end, shear, bend = _ENDS[v["end_condition"]]
    bt, tt, bb, tb = (
        v["top_flange_width"],
        v["top_flange_thickness"],
        v["bottom_flange_width"],
        v["bottom_flange_thickness"],
    )
    top, bottom = tt * bt**3 / 12.0, tb * bb**3 / 12.0
    total = count * (top + bottom)
    moment = middle * load * span**2
    out = {"wind_load": load, "span_moment": moment, "end_moment": end * load * span**2}
    m_top, m_bottom = moment * top / total, moment * bottom / total
    out |= {
        "top_flange_moment": m_top,
        "bottom_flange_moment": m_bottom,
        "top_flange_stress": m_top * 1e6 / (tt * bt**2 / 6.0),
        "bottom_flange_stress": m_bottom * 1e6 / (tb * bb**2 / 6.0),
        "end_shear": shear * load * span,
        "deflection": bend * load * (span * 1000.0) ** 4 / (v["elastic_modulus"] * total),
        "lateral_inertia": total / 1e4,
    }
    worst = max(out["top_flange_stress"], out["bottom_flange_stress"])
    if v["yield_strength"] is not None:
        out["utilisation"] = worst / (0.6 * v["yield_strength"])
        if out["utilisation"] > 1.0:
            ctx.warn("lateral_stress", "A flange lateral bending stress is above 0.6 times the yield strength.")
    if v["panel_length"] is not None or v["panel_width"] is not None:
        if v["panel_length"] is None or v["panel_width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bracing diagonal needs panel_length and panel_width. No result is returned.",
                hint="Enter both dimensions of the panel, or leave both out.",
            )
        out["diagonal_force"] = out["end_shear"] * hypot(v["panel_length"], v["panel_width"]) / v["panel_width"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind on steel bridge girders during construction, before the deck is cast",
        version="1.0.0",
        summary="Lateral bending of the girder flanges from wind on the bare steel, shared by all girders, with the lateral deflection and the force in the diagonal of a braced end panel.",
        keywords=(
            "construction wind load bridge girder flange lateral bending",
            "wind on erected steel girders before deck placement",
            "top lateral bracing diagonal force wind",
            "lateral deflection noncomposite girders wind",
            "钢桥 施工阶段 风荷载 翼缘侧弯",
            "未浇桥面板 主梁 横向风 侧移",
            "上平联 斜杆 风力",
        ),
        inputs=(
            Param("wind_pressure", "Design wind pressure on the exposed area.", unit="kPa", symbol="P_D", **_POS),
            Param(
                "exposed_height",
                "Height of the steel seen by the wind, with superelevation.",
                unit="mm",
                symbol="h_exp",
                **_POS,
            ),
            Param(
                "effective_span",
                "Lateral span: between bearings, or to the braced panel that gives fixity.",
                unit="m",
                symbol="L_e",
                **_POS,
            ),
            Param(
                "end_condition",
                "Lateral support: simple, propped (one end fixed by a braced panel) or fixed (both ends).",
                kind="choice",
                choices=("simple", "propped", "fixed"),
                default="simple",
                default_reason="No lateral bracing.",
            ),
            Param(
                "girders",
                "Number of girders that share the wind through the cross-frames.",
                unit="1",
                symbol="N_g",
                whole=True,
                hard_min=2.0,
                hard_max=30.0,
            ),
            Param("top_flange_width", "Width of the top flange.", unit="mm", symbol="b_t", **_POS),
            Param("top_flange_thickness", "Thickness of the top flange.", unit="mm", symbol="t_t", **_POS),
            Param("bottom_flange_width", "Width of the bottom flange.", unit="mm", symbol="b_b", **_POS),
            Param("bottom_flange_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_b", **_POS),
            Param(
                "load_factor",
                "Load factor for wind in construction.",
                unit="1",
                symbol="γ_W",
                default=1.25,
                default_reason="Lowest AASHTO value for Strength III in construction.",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Lower yield strength of the flanges.",
                unit="MPa",
                symbol="F_yf",
                required=False,
                **_POS,
            ),
            Param(
                "panel_length",
                "Length of the braced panel along the bridge.",
                unit="m",
                symbol="s_p",
                required=False,
                **_POS,
            ),
            Param(
                "panel_width",
                "Width of the braced panel: the girder spacing.",
                unit="m",
                symbol="S",
                required=False,
                **_POS,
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
        ),
        outputs=(
            Output("top_flange_stress", "Lateral bending stress of the top flange.", "MPa", "f_l,t"),
            Output("bottom_flange_stress", "Lateral bending stress of the bottom flange.", "MPa", "f_l,b"),
            Output("deflection", "Lateral deflection of the bridge.", "mm", "δ"),
            Output("utilisation", "Largest stress over 0.6 times the yield strength.", "1", "U"),
            Output("diagonal_force", "Force in the bracing diagonal of the end panel.", "kN", "P_d"),
            Output("wind_load", "Factored wind load on the bridge.", "kN/m", "W", intermediate=True),
            Output("span_moment", "Largest lateral moment in the span.", "kN*m", "M_s", intermediate=True),
            Output("end_moment", "Lateral moment at a fixed end.", "kN*m", "M_e", intermediate=True),
            Output("end_shear", "Largest lateral shear at an end.", "kN", "V_e", intermediate=True),
            Output("top_flange_moment", "Lateral moment of one top flange.", "kN*m", "M_t", intermediate=True),
            Output("bottom_flange_moment", "Lateral moment of one bottom flange.", "kN*m", "M_b", intermediate=True),
            Output(
                "lateral_inertia",
                "Sum of the lateral moments of inertia of all flanges.",
                "cm^4",
                "ΣI",
                intermediate=True,
            ),
        ),
        formulas=(
            "W = γ_W·P_D·h_exp",
            "Simple: M_s = W·L_e²/8, V_e = W·L_e/2, δ = 5·W·L_e⁴/(384·E·ΣI)",
            "Propped: M_s = 9·W·L_e²/128, M_e = W·L_e²/8, V_e = 5·W·L_e/8",
            "Propped: δ = W·L_e⁴/(185·E·ΣI)",
            "Fixed: M_s = W·L_e²/24, M_e = W·L_e²/12, V_e = W·L_e/2, δ = W·L_e⁴/(384·E·ΣI)",
            "ΣI = N_g·(I_t + I_b), I = t·b³/12",
            "M_t = M_s·I_t/ΣI, M_b = M_s·I_b/ΣI",
            "f_l = 6·M/(t·b²) ≤ 0.6·F_yf",
            "P_d = V_e·√(s_p² + S²)/S",
        ),
        assumptions=(
            "Cross-frames act as struts and spread the wind to the flanges of all girders.",
            "The flanges have one size along the span.",
            "First-order values.",
        ),
        limitations=(
            "Second-order growth of the stress in a compression flange is not included. See mechanical/G-7183.",
            "The wind pressure must come from the bridge specification or from the erection plan.",
            "The axial force of the diagonal from dead load must be added.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "i_girder",
                "10.2.1.3 (pages 66 to 69)",
                "The example gives 0.403 kip/ft, 408 and 725 kip-ft, 9.70 and 10.91 ksi, 58.76 kip and 6.7 in.",
            ),
        ),
        related=(
            "mechanical/G-7183",
            "mechanical/G-7181",
            "mechanical/G-7179",
        ),
        formula=_formula,
    )
)
