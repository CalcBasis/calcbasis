"""mechanical/G-7642 — equivalent torsion constant of an I-girder for 2D bridge models, after the FHWA superstructure manual 4.5.3.2.2.5.2."""

from __future__ import annotations

from math import radians, sqrt, tan, tanh

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7642"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    e, g = v["elastic_modulus"], v["shear_modulus"]
    j, cw, length = v["torsion_constant"] * 1e4, v["warping_constant"] * 1e6, v["unbraced_length"] * 1000.0
    p = sqrt(g * j / (e * cw))
    x = p * length
    fixed = 1.0 / (1.0 - tanh(x / 2.0) / (x / 2.0))
    free = 1.0 / (1.0 - tanh(x) / x)
    out = {
        "interior_constant": fixed * j / 1e4,
        "end_constant": free * j / 1e4,
        "interior_factor": fixed,
        "end_factor": free,
        "interior_stiffness": g * fixed * j / length / 1e6,
        "end_stiffness": g * free * j / length / 1e6,
        "length_parameter": x,
    }
    connectivity = skew = 0.0
    if v["radius"] is not None:
        if v["cross_frames"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the connectivity index needs cross_frames. No result is returned.",
                hint="Enter the least number of intermediate cross-frames in a span.",
            )
        connectivity = 15000.0 / (v["radius"] / 0.3048 * (v["cross_frames"] + 1.0))
        out["connectivity_index"] = connectivity
        if connectivity >= 20.0:
            ctx.warn(
                "too_few_cross_frames",
                "The connectivity index is 20 or more. The equivalent constant is not reliable there: use a 3D model.",
            )
    if v["skew_angle"] is not None:
        if v["girder_width"] is None or v["span"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the skew index needs girder_width and span. No result is returned.",
                hint="Enter the distance between the outer girders and the span on the centreline.",
            )
        skew = v["girder_width"] * tan(radians(v["skew_angle"])) / v["span"]
        out["skew_index"] = skew
    if connectivity > 1.0 or skew > 0.3:
        ctx.warn(
            "warping_required", "AASHTO LRFD wants the warping stiffness of the girders in a 2D model of this bridge."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent torsion constant of an I-girder for grid models of curved or skewed bridges",
        version="1.0.0",
        summary="Torsion constant that gives a 2D grid model the warping stiffness of an I-girder between cross-frames and at the girder end, with the connectivity and skew indices that say when it is needed.",
        keywords=(
            "equivalent torsion constant J_eq grid analysis I-girder",
            "warping stiffness 2D grid model curved bridge",
            "bridge connectivity index skew index",
            "warping fixed segment between cross-frames torsional stiffness",
            "工字梁 等效扭转常数 梁格法",
            "弯桥 斜桥 梁格模型 翘曲刚度",
            "连接指数 斜交指数 钢桥",
        ),
        inputs=(
            Param("torsion_constant", "St. Venant torsion constant of the girder.", unit="cm^4", symbol="J", **_POS),
            Param("warping_constant", "Warping constant of the steel girder alone.", unit="cm^6", symbol="C_w", **_POS),
            Param(
                "unbraced_length",
                "Full distance between cross-frames, also if the model splits it.",
                unit="m",
                symbol="L_b",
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
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=77000.0,
                default_reason="Steel, 0.385·E with E = 200,000 MPa.",
                **_POS,
            ),
            Param("radius", "Smallest radius of the bridge centreline.", unit="m", symbol="R", required=False, **_POS),
            Param(
                "cross_frames",
                "Least number of intermediate cross-frames in a span.",
                unit="1",
                symbol="n_cf",
                required=False,
                whole=True,
                hard_min=0,
            ),
            Param(
                "skew_angle",
                "Largest skew of a bearing line, from a line across the span.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "girder_width", "Distance between the outer girders.", unit="m", symbol="w_g", required=False, **_POS
            ),
            Param("span", "Span on the centreline.", unit="m", symbol="L_s", required=False, **_POS),
        ),
        outputs=(
            Output("interior_constant", "Equivalent torsion constant between two cross-frames.", "cm^4", "J_int"),
            Output(
                "end_constant",
                "Equivalent torsion constant between the girder end and the first cross-frame.",
                "cm^4",
                "J_end",
            ),
            Output("connectivity_index", "Connectivity index of a curved bridge.", "1", "I_C"),
            Output("skew_index", "Skew index.", "1", "I_S"),
            Output("interior_factor", "J_int divided by J.", "1", "k_int"),
            Output("end_factor", "J_end divided by J.", "1", "k_end"),
            Output("interior_stiffness", "Torsional stiffness between two cross-frames.", "kN*m", "K_int"),
            Output("end_stiffness", "Torsional stiffness of the end part.", "kN*m", "K_end"),
            Output("length_parameter", "Length parameter.", "1", "x_b", intermediate=True),
        ),
        formulas=(
            "x_b = L_b·√(G·J/(E·C_w))",
            "J_int = J/[1 − tanh(x_b/2)/(x_b/2)]",
            "J_end = J/[1 − tanh(x_b)/x_b]",
            "K = G·J_eq/L_b",
            "I_C = 15,000/[R·(n_cf + 1)], R in ft",
            "I_S = w_g·tan θ/L_s",
        ),
        assumptions=(
            "Flanges cannot warp at intermediate cross-frames and are free to warp at the girder end.",
            "At least two girders are joined and the connectivity index is below 20.",
            "The first line is the manual's equation, written with tanh. It is the same value.",
        ),
        limitations=(
            "Use a new value for each unbraced length and each change of section.",
            "Lateral bending of the flanges does not come out of a 2D model.",
            "The manual also names a bridge type constant, 1 for simple and 2 for continuous spans, but its printed equation does not contain it. It is left out here, which gives the same or a larger index.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "4.5.3.2.2.5.2 (pages 4.85 to 4.89)", ""),),
        related=(
            "mechanical/G-3510",
            "mechanical/G-7643",
        ),
        formula=_formula,
    )
)
