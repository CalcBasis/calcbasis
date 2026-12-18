"""mechanical/G-3510 — I-section beam in non-uniform torsion combined with bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3510"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

THEORY = Source(
    title="Non-uniform torsion of thin-walled open sections (Vlasov, Thin-Walled Elastic Beams; Timoshenko & "
    "Gere, Theory of Elastic Stability; Seaburg & Carter, AISC Design Guide 9, method cited)",
    license_status="public_domain",
    note="Closed-form solutions of G·J·φ′ − E·I_w·φ‴ = T for a member with fork supports (twist prevented, "
    "warping free) at both ends: a torque at midspan gives the bimoment B = (T·a/2)·tanh(L/(2a)) there, and a "
    "uniform torque gives B = m·a²·(1 − 1/cosh(L/(2a))). The warping stress at the flange tips is "
    "6·B/(t_f·b²·h_0). The expressions were derived from the differential equation for this calculation and "
    "checked against their short-beam and long-beam limits.",
)


def section(depth: float, width: float, flange: float, web: float) -> dict[str, float]:
    """Torsion and bending properties of a doubly symmetric I-section from its plates."""
    h0 = depth - flange
    return {
        "h0": h0,
        "torsion_constant": (2.0 * width * flange**3 + h0 * web**3) / 3.0,
        "warping_constant": flange * width**3 * h0**2 / 24.0,
        "inertia": (width * depth**3 - (width - web) * (depth - 2.0 * flange) ** 3) / 12.0,
    }


def torsion_response(span: float, a: float, torque: float, uniform: float) -> dict[str, float]:
    """Bimoment at midspan, St Venant torque at the supports, warping torque at midspan and at the supports,
    and G·J times the twist at midspan, for a torque at midspan and a uniform torque per unit length."""
    u = span / (2.0 * a)
    sech = 1.0 / math.cosh(u)
    return {
        "bimoment": torque * a / 2.0 * math.tanh(u) + uniform * a**2 * (1.0 - sech),
        "st_venant_end": torque / 2.0 * (1.0 - sech) + uniform * (span / 2.0 - a * math.tanh(u)),
        "warping_mid": torque / 2.0,
        "warping_end": torque / 2.0 * sech + uniform * a * math.tanh(u),
        "gj_twist": torque / 2.0 * (span / 2.0 - a * math.tanh(u)) + uniform * (span**2 / 8.0 - a**2 * (1.0 - sech)),
    }


def _formula(v, ctx):
    depth, width, flange, web = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * flange >= depth or web >= width:
        raise CalcError(
            "invalid_value",
            "The plate sizes do not make an I-section.",
            hint="The depth must exceed twice the flange thickness and the flange must be wider than the web.",
        )
    torque = v["point_torque"] * 1.0e6  # N*mm
    uniform = v["uniform_torque"] * 1.0e3  # N*mm per mm
    if torque == 0.0 and uniform == 0.0:
        raise CalcError(
            "invalid_value",
            "Both torques are zero.",
            hint="Give a torque at midspan, a uniform torque, or both.",
        )
    s = section(depth, width, flange, web)
    e, g = v["elastic_modulus"], v["shear_modulus"]
    span = v["span"] * 1.0e3
    a = math.sqrt(e * s["warping_constant"] / (g * s["torsion_constant"]))
    r = torsion_response(span, a, torque, uniform)
    warping_stress = 6.0 * r["bimoment"] / (flange * width**2 * s["h0"])
    bending_stress = v["bending_moment"] * 1.0e6 * depth / (2.0 * s["inertia"])
    st_venant = r["st_venant_end"] * max(flange, web) / s["torsion_constant"]
    flange_shear = max(r["warping_mid"], r["warping_end"]) / s["h0"]
    twist = math.degrees(r["gj_twist"] / (g * s["torsion_constant"]))
    if twist > 5.0:
        ctx.warn(
            "twist_large",
            f"The twist at midspan is {twist:.1f}°. The theory assumes a small twist, and a beam that turns this "
            "much is rarely serviceable: reduce the eccentricity, restrain the beam or use a closed section.",
        )
    return {
        "warping_stress": warping_stress,
        "bending_stress": bending_stress,
        "combined_stress": warping_stress + bending_stress,
        "st_venant_shear_stress": st_venant,
        "warping_shear_stress": 1.5 * flange_shear / (width * flange),
        "twist": twist,
        "characteristic_length": a,
        "length_ratio": span / a,
        "bimoment": r["bimoment"] / 1.0e9,
        "flange_moment": r["bimoment"] / s["h0"] / 1.0e6,
        "torsion_constant": s["torsion_constant"],
        "warping_constant": s["warping_constant"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="I-section beam in torsion with warping, combined with bending",
        version="1.0.0",
        summary=(
            "Stresses and twist of a doubly symmetric I-section beam with fork supports under a torque at "
            "midspan, a uniform torque or both, from the thin-walled theory of non-uniform torsion. Returns "
            "the warping normal stress at the flange tips, the bending stress from a moment at midspan and "
            "their sum, the St Venant and warping shear stresses, the twist at midspan and the bimoment."
        ),
        keywords=(
            "warping torsion",
            "non-uniform torsion",
            "bimoment",
            "I-beam torsion",
            "warping normal stress",
            "combined bending and torsion",
            "eccentric load on beam",
            "约束扭转",
            "翘曲正应力",
            "双力矩",
            "弯扭构件",
            "工字梁受扭",
            "薄壁杆件",
        ),
        inputs=(
            Param("span", "Span between the fork supports.", unit="m", symbol="L", **_POS),
            Param("depth", "Overall depth of the section.", unit="mm", symbol="h", **_POS),
            Param("flange_width", "Flange width.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus. No default, because the value differs between standards.",
                unit="MPa",
                symbol="G",
                **_POS,
            ),
            Param(
                "point_torque",
                "Torque applied at midspan, for example a point load times its eccentricity.",
                unit="kN*m",
                symbol="T",
                hard_min=0.0,
                default=0.0,
                default_reason="No torque at midspan.",
            ),
            Param(
                "uniform_torque",
                "Torque per metre of span, in kN·m per metre (entered in kN), for example a line load times "
                "its eccentricity.",
                unit="kN",
                symbol="m_t",
                hard_min=0.0,
                default=0.0,
                default_reason="No uniform torque.",
            ),
            Param(
                "bending_moment",
                "Bending moment about the strong axis at midspan acting with the torque.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
                default=0.0,
                default_reason="Torsion only.",
            ),
        ),
        outputs=(
            Output("warping_stress", "Warping normal stress at the flange tips at midspan.", "MPa", "σ_w"),
            Output("bending_stress", "Bending stress at the extreme fibre at midspan.", "MPa", "σ_b"),
            Output("combined_stress", "Sum of the two normal stresses at a flange tip.", "MPa", "σ"),
            Output("st_venant_shear_stress", "Largest St Venant shear stress, at the supports.", "MPa", "τ_t"),
            Output("warping_shear_stress", "Largest warping shear stress in the flanges.", "MPa", "τ_w"),
            Output("twist", "Angle of twist at midspan.", "deg", "φ"),
            Output("characteristic_length", "a = √(E·I_w/(G·J)).", "mm", "a", intermediate=True),
            Output("length_ratio", "Span over the characteristic length.", "1", "L/a", intermediate=True),
            Output("bimoment", "Bimoment at midspan.", "kN*m**2", "B", intermediate=True),
            Output(
                "flange_moment",
                "Lateral bending moment in each flange at midspan, B/h_0.",
                "kN*m",
                "M_f",
                intermediate=True,
            ),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "J", intermediate=True),
            Output("warping_constant", "Warping constant.", "mm**6", "I_w", intermediate=True),
        ),
        formulas=(
            "a = √(E·I_w/(G·J))",
            "B = (T·a/2)·tanh(L/(2a)) + m_t·a²·(1 − 1/cosh(L/(2a)))",
            "σ_w = 6·B/(t_f·b²·h_0)",
            "σ = M_x/W_x + σ_w",
            "φ = [T/2·(L/2 − a·tanh(L/(2a))) + m_t·(L²/8 − a²·(1 − 1/cosh(L/(2a))))]/(G·J)",
            "J = (2·b·t_f³ + h_0·t_w³)/3",
            "I_w = t_f·b³·h_0²/24",
        ),
        assumptions=(
            "Both ends are fork supports: twist is prevented and the flanges are free to warp.",
            "Doubly symmetric I-section of three rectangles; fillets are ignored, which lowers J a little.",
            "Elastic behaviour, small twist; h_0 is the distance between flange centroids.",
            "The warping and bending stresses are added at the flange tip where both have the same sign.",
        ),
        limitations=(
            "Other end conditions (warping fixed, cantilever) and torques away from midspan are not covered.",
            "Channels, angles and unsymmetric sections need their own sectorial properties.",
            "No resistance check is made. The interaction of torsion with lateral-torsional buckling "
            "amplifies the twist and is not included.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-3506", "mechanical/G-3507", "mechanical/G-1211", "mechanical/G-3503"),
        formula=_formula,
    )
)
