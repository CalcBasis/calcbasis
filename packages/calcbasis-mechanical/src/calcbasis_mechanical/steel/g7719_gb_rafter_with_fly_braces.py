"""mechanical/G-7719 — critical moment of a rafter held by fly braces, GB 51022 clause 7.1.6."""

from __future__ import annotations

from math import cos, radians, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7719"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    e_mod, shear = v["elastic_modulus"], v["elastic_modulus"] / (2.0 * (1.0 + v["poisson_ratio"]))
    tilt, beta, span = radians(v["brace_angle"]), v["joint_ratio"], v["purlin_span"]
    length = v["brace_length"]
    if length is None:
        length = beta * span / cos(tilt)
    flexibility = (
        (1.0 - 2.0 * beta) * span / (2.0 * e_mod * v["purlin_area"]),
        (v["purlin_offset"] + v["flange_distance"])
        * (3.0 - 4.0 * beta)
        / (6.0 * e_mod * v["purlin_inertia"])
        * beta
        * span**2
        * tan(tilt),
        length**2 / (beta * span * e_mod * v["brace_area"] * cos(tilt)),
    )
    stiffness = 1.0 / (v["brace_spacing"] * sum(flexibility))
    iy, ratio = (
        v["weak_inertia"],
        0.45 * v["flange_distance"] * (v["braced_flange_inertia"] - v["purlin_flange_inertia"]),
    )
    monosymmetry = ratio / iy
    arm = v["shear_center_distance"]
    if arm <= monosymmetry:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the braced flange is so heavy that the formula has no answer. No result is returned.",
            hint="Check the two flange inertias and the distance of the shear centre.",
        )
    warping = v["warping_constant"]
    if warping is None:
        both = v["braced_flange_inertia"] * v["purlin_flange_inertia"]
        warping = both / (v["braced_flange_inertia"] + v["purlin_flange_inertia"]) * v["flange_distance"] ** 2
    root = sqrt(stiffness * (e_mod * iy * arm**2 + e_mod * warping))
    moment = (shear * v["torsion_constant"] + 2.0 * v["brace_offset"] * root) / (2.0 * (arm - monosymmetry))
    bare = shear * v["torsion_constant"] / (2.0 * (arm - monosymmetry))
    out = {
        "critical_moment": moment / 1e6,
        "critical_moment_without_brace_stiffness": bare / 1e6,
        "support_stiffness": stiffness,
        "monosymmetry": monosymmetry,
        "warping_used": warping / 1e6,
    }
    if v["moment"] is not None:
        out["moment_ratio"] = v["moment"] * 1e6 / moment
        if out["moment_ratio"] > 1.0:
            ctx.warn("above_critical_moment", "The moment is above the elastic critical moment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical moment of a rafter held by fly braces (GB 51022)",
        version="1.0.0",
        summary="Elastic critical moment of a portal frame rafter with its inner flange in compression, held by pairs of fly braces to the purlins, with the stiffness of purlins and braces, GB 51022-2015 clause 7.1.6.",
        keywords=(
            "GB 51022 7.1.6",
            "rafter lateral torsional buckling fly braces",
            "fly brace stiffness",
            "inner flange in compression rafter",
            "purlin and fly brace restraint",
            "隅撑支撑梁",
            "斜梁平面外稳定",
            "弹性屈曲临界弯矩 隅撑",
            "下翼缘受压 斜梁",
            "隅撑刚度",
        ),
        inputs=(
            Param(
                "weak_inertia",
                "Moment of inertia of the rafter about its weak axis, deep end.",
                unit="mm**4",
                symbol="I_y",
                **_POS,
            ),
            Param(
                "braced_flange_inertia",
                "Weak-axis moment of inertia of the flange held by the braces.",
                unit="mm**4",
                symbol="I_1",
                **_POS,
            ),
            Param(
                "purlin_flange_inertia",
                "Weak-axis moment of inertia of the flange at the purlins.",
                unit="mm**4",
                symbol="I_2",
                **_POS,
            ),
            Param("torsion_constant", "Torsion constant of the rafter, deep end.", unit="mm**4", symbol="J", **_POS),
            Param(
                "warping_constant",
                "Warping constant. Leave out to use the value of two flanges.",
                unit="mm**6",
                symbol="I_ω",
                required=False,
                **_POS,
            ),
            Param(
                "flange_distance",
                "Distance between the middle planes of the flanges, deep end.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param(
                "purlin_offset",
                "Distance from the purlin axis to the middle of the flange below it.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param(
                "brace_offset",
                "Height from the lower joint of the brace to the purlin axis.",
                unit="mm",
                symbol="e",
                **_POS,
            ),
            Param(
                "shear_center_distance",
                "Distance from the shear centre of the rafter to the purlin axis.",
                unit="mm",
                symbol="e_1",
                **_POS,
            ),
            Param("purlin_span", "Span of the purlins.", unit="mm", symbol="l_p", **_POS),
            Param("purlin_inertia", "Strong-axis moment of inertia of the purlin.", unit="mm**4", symbol="I_p", **_POS),
            Param("purlin_area", "Area of the purlin.", unit="mm**2", symbol="A_p", **_POS),
            Param(
                "joint_ratio",
                "Distance from the rafter to the joint of brace and purlin, over the purlin span.",
                unit="1",
                symbol="β",
                hard_max=0.5,
                **_POS,
            ),
            Param("brace_angle", "Angle between brace and purlin.", unit="deg", symbol="α", hard_max=89.0, **_POS),
            Param("brace_area", "Area of one brace.", unit="mm**2", symbol="A_k", **_POS),
            Param(
                "brace_length",
                "Length of the brace. Leave out to find it from the joint and the angle.",
                unit="mm",
                symbol="l_k",
                required=False,
                **_POS,
            ),
            Param("brace_spacing", "Spacing of the fly braces along the rafter.", unit="mm", symbol="l_kk", **_POS),
            Param(
                "moment",
                "Largest moment with the inner flange in compression.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value of GB 50017 for steel.",
                **_POS,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                unit="1",
                symbol="ν",
                default=0.3,
                default_reason="Steel.",
                hard_max=0.5,
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_moment", "Elastic critical moment of the rafter with its braces.", "kN*m", "M_cr"),
            Output("moment_ratio", "Moment over critical moment.", "1", "M/M_cr"),
            Output(
                "critical_moment_without_brace_stiffness",
                "Part from the torsional stiffness of the rafter alone.",
                "kN*m",
                "M_J",
            ),
            Output(
                "support_stiffness",
                "Lateral stiffness of the braces per length of rafter.",
                "MPa",
                "k_b",
                intermediate=True,
            ),
            Output("monosymmetry", "Shift for unequal flanges.", "mm", "β_x", intermediate=True),
            Output("warping_used", "Warping constant used.", "cm**6", "I_ω", intermediate=True),
        ),
        formulas=(
            "M_cr = (G·J + 2·e·√(k_b·(E·I_y·e_1² + E·I_ω)))/(2·(e_1 − β_x))",
            "1/(k_b·l_kk) = δ_1 + δ_2 + δ_3",
            "δ_1 = (1 − 2·β)·l_p/(2·E·A_p)",
            "δ_2 = (a + h)·(3 − 4·β)·β·l_p²·tan(α)/(6·E·I_p)",
            "δ_3 = l_k²/(β·l_p·E·A_k·cos(α))",
            "β_x = 0.45·h·(I_1 − I_2)/I_y",
            "I_ω = I_1·I_2·h²/(I_1 + I_2) when not entered",
            "l_k = β·l_p/cos(α) when not entered",
        ),
        assumptions=(
            "Braces on both sides of the rafter, joined to the purlin at or above its axis.",
            "The warping constant of two flanges is standard statics of a thin-walled I-section.",
        ),
        limitations=(
            "The stability factor that turns the critical moment into a design strength follows clause 7.1.4 of the code.",
            "The braces also need the strength check of G-7209.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames (门式刚架轻型房屋钢结构技术规范)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="7.1.6, formulas (7.1.6-3) to (7.1.6-5)",
                note="Elastic critical moment of a rafter held by fly braces. Method cited; text not reproduced. Text read from yuanlin8.com and the formulas from the images of a public online copy on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-7209",
            "mechanical/G-7208",
            "mechanical/G-3205",
        ),
        formula=_formula,
    )
)
