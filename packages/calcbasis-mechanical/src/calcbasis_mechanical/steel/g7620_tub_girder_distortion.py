"""mechanical/G-7620 — distortion stresses of a steel tub girder by the beam on elastic foundation analogy, after design example 5 of the FHWA handbook."""

from __future__ import annotations

from math import hypot, tanh

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7620"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    a, b, h, es = v["top_width"], v["bottom_width"], v["web_depth"], v["elastic_modulus"]
    t, total = v["web_thickness"], a + b
    c = hypot(h, 0.5 * (a - b))
    deck = v["concrete_modulus"] * v["deck_thickness"] ** 3 / (12.0 * (1.0 - 0.2**2))
    flange = es * v["bottom_thickness"] ** 3 / (12.0 * (1.0 - 0.3**2))
    plain = t**2 / 6.0
    section = plain
    parts = [v["stiffener_spacing"], v["stiffener_width"], v["stiffener_thickness"]]
    if any(p is None for p in parts) and any(p is not None for p in parts):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a stiffened web needs the spacing, width and thickness. No result is returned.",
            hint="Enter all three stiffener inputs, or none of them.",
        )
    out = {}
    if parts[0] is None:
        web = es * t**3 / (12.0 * (1.0 - 0.3**2))
    else:
        d, bs, ts = parts
        x = 5.6 * d / c
        width = d * tanh(x) / (x * (1.0 - 0.3**2))
        plate, rib = width * t, bs * ts
        axis = (rib * (t + 0.5 * bs) + plate * 0.5 * t) / (rib + plate)
        inertia = ts * bs**3 / 12.0 + rib * (t + 0.5 * bs - axis) ** 2
        inertia += width * t**3 / 12.0 + plate * (0.5 * t - axis) ** 2
        web = es * inertia / d
        out["effective_web_width"], out["stiffener_inertia"] = width, inertia / 1e4
        if v["stiffener_attached"] == "yes":
            section = inertia / (bs + t - axis) / d
    shear = ((2.0 * a + b) * a * b * c / web + b * a**3 / deck) / (
        total * (a**3 / deck + 2.0 * c * (a**2 + a * b + b**2) / web + b**3 / flange)
    )
    distortion = c / web * (2.0 * a * b / total - shear * (2.0 * a + b)) + a**2 / deck * (b / total - shear)
    distortion *= a * b / (24.0 * total)
    beta = (es * v["inertia"] * 1e4 * distortion) ** -0.25
    brace = 2.0 * (1.0 + a / b) / hypot(1.0, total / (2.0 * h)) * distortion
    spacing = v["frame_spacing"]
    q = es * v["brace_area"] / (v["brace_length"] * spacing * distortion) * brace**2
    bottom, top = b * shear / (2.0 * section), a / (2.0 * section) * (b / total - shear)
    out |= {
        "foundation_length": beta * spacing,
        "brace_stiffness_ratio": q,
        "foundation_parameter": beta * 1000.0,
        "compatibility_shear": shear,
        "box_distortion": distortion * 1000.0,
        "brace_distortion": brace * 1000.0,
        "bottom_corner_factor": bottom,
        "top_corner_factor": top,
        "web_rigidity": web / 1e6,
    }
    torque = v["torque_range"] * 1e6
    if v["bending_factor"] is None and v["warping_factor"] is None:
        ctx.warn(
            "read_charts",
            "Read C_t and C_w from the charts for these values of β·L_b and q, then run the calculation again for the stresses.",
        )
    if v["bending_factor"] is not None:
        out["transverse_stress"] = v["bending_factor"] * max(bottom, top) * beta * torque / (2.0 * a)
    if v["warping_factor"] is not None:
        out["warping_stress"] = v["warping_factor"] * v["fibre_distance"] * torque / (v["inertia"] * 1e4 * beta * a)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distortion stresses of a steel tub or box girder: transverse bending and warping (BEF analogy)",
        version="1.0.0",
        summary="Stiffness of the cross-section of a composite tub girder against distortion, the two parameters for reading the design charts, and the transverse bending and warping stress ranges from a torque range.",
        keywords=(
            "box girder distortion stress beam on elastic foundation",
            "tub girder transverse bending stress fatigue",
            "longitudinal warping stress distortion box girder",
            "Wright Abdel-Samad BEF analogy",
            "internal cross frame spacing distortion",
            "箱梁 畸变 应力 弹性地基梁比拟",
            "槽形梁 横向弯曲应力 疲劳",
            "畸变翘曲应力 箱形梁",
        ),
        inputs=(
            Param("top_width", "Distance between the webs at the top.", unit="mm", symbol="a", **_POS),
            Param("bottom_width", "Distance between the webs at the bottom.", unit="mm", symbol="b", **_POS),
            Param("web_depth", "Vertical depth of the web.", unit="mm", symbol="h", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("bottom_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_b", **_POS),
            Param("deck_thickness", "Thickness of the concrete deck.", unit="mm", symbol="t_a", **_POS),
            Param("concrete_modulus", "Modulus of elasticity of the deck concrete.", unit="MPa", symbol="E_c", **_POS),
            Param("inertia", "Moment of inertia of the short-term composite section.", unit="cm^4", symbol="I", **_POS),
            Param(
                "fibre_distance",
                "Distance from the neutral axis to the point checked, normally the bottom flange.",
                unit="mm",
                symbol="y",
                **_POS,
            ),
            Param(
                "torque_range",
                "Range of concentrated torque at mid-panel, with the fatigue load factor.",
                unit="kN*m",
                symbol="T_r",
                **_POS,
            ),
            Param("frame_spacing", "Spacing of the internal cross-frames.", unit="mm", symbol="L_b", **_POS),
            Param("brace_area", "Area of one diagonal of the internal cross-frame.", unit="mm^2", symbol="A_b", **_POS),
            Param("brace_length", "Length of that diagonal.", unit="mm", symbol="L_d", **_POS),
            Param(
                "stiffener_spacing",
                "Spacing of the transverse web stiffeners. Left out: web without stiffeners.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_width", "Width of the one-sided stiffener.", unit="mm", symbol="b_s", required=False, **_POS
            ),
            Param(
                "stiffener_thickness", "Thickness of the stiffener.", unit="mm", symbol="t_s", required=False, **_POS
            ),
            Param(
                "stiffener_attached",
                "Are the stiffeners attached to both flanges? no: the bare web bends at the corners.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Safe side, as in the example.",
            ),
            Param(
                "bending_factor",
                "Chart factor for transverse bending, from β·L_b and q.",
                unit="1",
                symbol="C_t",
                required=False,
                **_POS,
            ),
            Param(
                "warping_factor",
                "Chart factor for warping, from β·L_b and q.",
                unit="1",
                symbol="C_w",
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
            Output("foundation_length", "Chart parameter: β times the cross-frame spacing.", "1", "β·L_b"),
            Output("brace_stiffness_ratio", "Chart parameter: cross-frame stiffness over box stiffness.", "1", "q"),
            Output("transverse_stress", "Range of transverse bending stress at the corner.", "MPa", "σ_t"),
            Output("warping_stress", "Range of longitudinal warping stress.", "MPa", "σ_dw"),
            Output("foundation_parameter", "Stiffness parameter of the analogy.", "1/m", "β", intermediate=True),
            Output(
                "compatibility_shear",
                "Shear at the middle of the bottom flange for unit loads.",
                "1",
                "v",
                intermediate=True,
            ),
            Output(
                "box_distortion",
                "Distortion of the box for a unit load, without cross-frames.",
                "mm^2/kN",
                "δ_1",
                intermediate=True,
            ),
            Output(
                "brace_distortion",
                "Deformation along the diagonal for a unit load.",
                "mm^2/kN",
                "δ_b",
                intermediate=True,
            ),
            Output("bottom_corner_factor", "Stress factor of the bottom corner.", "1/mm", "F_db", intermediate=True),
            Output("top_corner_factor", "Stress factor of the top corner.", "1/mm", "F_dt", intermediate=True),
            Output(
                "web_rigidity", "Transverse bending rigidity of the web, per length.", "kN*m", "D_c", intermediate=True
            ),
            Output("effective_web_width", "Web width that acts with a stiffener.", "mm", "d_o", intermediate=True),
            Output(
                "stiffener_inertia",
                "Moment of inertia of the stiffener with that web strip.",
                "cm^4",
                "I_s",
                intermediate=True,
            ),
        ),
        formulas=(
            "D_a = E_c·t_a³/[12·(1 − 0.2²)], D_b = E·t_b³/[12·(1 − 0.3²)]",
            "D_c = E·I_s/d, or E·t_w³/[12·(1 − 0.3²)] without stiffeners",
            "d_o = d·tanh(5.6·d/c)/[5.6·(d/c)·(1 − 0.3²)]",
            "v = [(2a + b)·a·b·c/D_c + b·a³/D_a]/{(a + b)·[a³/D_a + 2c·(a² + a·b + b²)/D_c + b³/D_b]}",
            "δ_1 = a·b/[24·(a + b)]·{c/D_c·[2a·b/(a + b) − v·(2a + b)] + a²/D_a·[b/(a + b) − v]}",
            "β = [1/(E·I·δ_1)]^(1/4)",
            "δ_b = 2·(1 + a/b)·δ_1/√{1 + [(a + b)/(2h)]²}",
            "q = E·A_b·δ_b²/(L_d·L_b·δ_1)",
            "F_db = b·v/(2S), F_dt = a/(2S)·[b/(a + b) − v]",
            "σ_t = C_t·max(F_db, F_dt)·β·T_r/(2a)",
            "σ_dw = C_w·y·T_r/(I·β·a)",
        ),
        assumptions=(
            "c is the length of the inclined web, √{h² + [(a − b)/2]²}.",
            "S is the section modulus per length at the corner: t_w²/6 for the bare web, or the stiffened web when the stiffeners reach both flanges.",
            "The torque acts between two cross-frames of a continuous girder with equal spacing.",
        ),
        limitations=(
            "C_t and C_w must be read from the charts (DGBGB Figures A6 and A9, reprinted as Figures 15 and 16 of the example). They are not built in.",
            "Add the warping stress to the stress from vertical bending where the flange is in tension. Check the transverse stress on its own, as detail category E.",
            "Taking the torque range from two truck positions at once is on the safe side. Later editions give a more realistic range.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "curved_tub",
                "7.9.1 (pages 86 to 94)",
                "The example gives v = 0.22, δ_1 = 0.36 in²/kip, β = 0.00327 1/in, q = 28.3 and stresses of 2.98 and 0.89 ksi. It rounds v to 0.22 on the way. Without rounding δ_1 = 0.349 in²/kip and q = 27.2.",
            ),
        ),
        related=(
            "mechanical/G-5405",
            "mechanical/G-7618",
            "mechanical/G-7612",
        ),
        formula=_formula,
    )
)
