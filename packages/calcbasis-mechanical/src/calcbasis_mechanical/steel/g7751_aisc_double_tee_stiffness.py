"""mechanical/G-7751 — double-tee moment joint: rotational stiffness, AISC 358-22 section 13.5 step 13."""

from __future__ import annotations

from math import log, pi

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7751"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, shear = 2e5, 77.2e3
    width, stem, flange, beam = v["tee_width"], v["stem_thickness"], v["tee_flange_thickness"], v["beam_flange_width"]
    bolt, heads = v["tension_bolt_diameter"], v["tension_bolts"]
    reach = (v["tension_bolt_gauge"] - v["fillet_distance"] - stem / 2.0) / 2.0
    edge = (v["tee_flange_width"] - v["tension_bolt_gauge"]) / 2.0
    b, a = reach - bolt / 2.0, min(edge, 1.25 * reach) + bolt / 2.0
    if b <= 0.0 or edge <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tension bolts do not fit on the flange of the tee. No result is returned.",
            hint="Check tension_bolt_gauge, tee_flange_width and fillet_distance in mm.",
        )
    pitch = 2.0 * width / heads
    inertia = pitch * flange**3 / 12.0
    soft = 12.0 * modulus * inertia / (shear * pitch * flange)
    beta_a, beta_b = 1.0 + soft / a**2, 1.0 + soft / b**2
    k_flange = (
        12.0
        * heads
        * modulus
        * inertia
        * (a * beta_a + 3.0 * b * beta_b)
        / (b**3 * beta_b * (4.0 * a * beta_a + 3.0 * b * beta_b))
    )
    extra = width - beam
    if abs(extra) < 1e-3 * width:
        k_stem = 2.0 * stem * modulus * width / v["stem_length"]
    else:
        k_stem = stem * modulus * extra**2 / (v["stem_length"] * (extra + beam * log(beam / width)))
    grade = 1.0 if v["shear_bolt_grade"] == "A325" else 0.88
    slip = (
        v["shear_bolts"]
        * grade
        * 0.70
        * v["bolt_tensile_stress"]
        * pi
        * v["shear_bolt_diameter"] ** 2
        / 4.0
        * v["slip_coefficient"]
    )
    k_slip = slip / 0.19
    tension = 1.0 / (1.0 / k_flange + 1.0 / k_stem + 1.0 / k_slip)
    compression = 1.0 / (1.0 / k_stem + 1.0 / k_slip)
    joint = v["beam_depth"] ** 2 * tension * compression / (tension + compression)
    needed = 18.0 * modulus * v["beam_second_moment"] * 1e4 / (v["beam_length"] * 1e3)
    out = {
        "joint_stiffness": joint / 1e9,
        "required_stiffness": needed / 1e9,
        "stiffness_ratio": joint / needed,
        "flange_stiffness": k_flange / 1e3,
        "stem_stiffness": k_stem / 1e3,
        "slip_stiffness": k_slip / 1e3,
        "tension_stiffness": tension / 1e3,
        "compression_stiffness": compression / 1e3,
        "slip_force": slip / 1e3,
    }
    if out["stiffness_ratio"] < 1.0:
        ctx.warn(
            "too_flexible",
            "The joint is not stiff enough to count as fully restrained. Special and intermediate moment frames need that.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double-tee moment joint: rotational stiffness (AISC 358-22)",
        version="1.0.0",
        summary="Initial rotational stiffness of a double-tee joint from the bending of the tee flange, the stretch of the stem and the bolt slip, compared with the limit for a fully restrained joint.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "double tee rotational stiffness",
            "T-stub stiffness",
            "fully restrained connection check 18EI/L",
            "FR connection stiffness",
            "双 T 形连接 转动刚度",
            "刚接 判断 18EI/L",
            "T 形件 刚度",
        ),
        inputs=(
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("beam_flange_width", "Width of the beam flange.", unit="mm", symbol="b_fb", **_POS),
            Param(
                "beam_second_moment",
                "Second moment of area of the beam, strong axis.",
                unit="cm^4",
                symbol="I_b",
                **_POS,
            ),
            Param("beam_length", "Length of the beam between the column centre lines.", unit="m", symbol="L_o", **_POS),
            Param("tee_width", "Width of the tee along the column flange.", unit="mm", symbol="W_T", **_POS),
            Param("stem_thickness", "Thickness of the stem of the tee.", unit="mm", symbol="t_st", **_POS),
            Param("stem_length", "Length of the stem.", unit="mm", symbol="L_stem", **_POS),
            Param("tee_flange_thickness", "Thickness of the flange of the tee.", unit="mm", symbol="t_ft", **_POS),
            Param(
                "tee_flange_width",
                "Width of the flange of the tee, vertical at the column.",
                unit="mm",
                symbol="b_ft",
                **_POS,
            ),
            Param(
                "fillet_distance",
                "From the middle of the stem to the toe of the fillet of the rolled shape.",
                unit="mm",
                symbol="k_1",
                **_POS,
            ),
            Param(
                "tension_bolts",
                "Number of bolts between one tee and the column flange, 4 or 8.",
                unit="1",
                symbol="n_tb",
                whole=True,
                hard_min=4.0,
                hard_max=8.0,
            ),
            Param(
                "tension_bolt_diameter",
                "Diameter of these bolts.",
                unit="mm",
                symbol="d_tb",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "tension_bolt_gauge",
                "Vertical distance of the two bolt rows, above and below the stem.",
                unit="mm",
                symbol="g_tb",
                **_POS,
            ),
            Param(
                "shear_bolts",
                "Number of bolts between one stem and the beam flange.",
                unit="1",
                symbol="n_vb",
                whole=True,
                hard_max=40.0,
                **_POS,
            ),
            Param(
                "shear_bolt_diameter", "Diameter of these bolts.", unit="mm", symbol="d_vb", **_POS, metric_thread=True
            ),
            Param(
                "shear_bolt_grade",
                "Grade of the shear bolts. Take A325 also for F1852 and A490 also for F2280.",
                kind="choice",
                choices=("A325", "A490"),
            ),
            Param(
                "bolt_tensile_stress",
                "Nominal tensile stress of the bolts, from Table J3.2 of AISC 360. For A325 bolts 620 MPa, for A490 bolts 780 MPa.",
                unit="MPa",
                symbol="F_nt",
                **_POS,
            ),
            Param(
                "slip_coefficient",
                "Slip coefficient of the faying surfaces, at least class A.",
                unit="1",
                symbol="μ",
                default=0.3,
                default_reason="Class A surface of AISC 360.",
                hard_min=0.3,
                hard_max=0.6,
            ),
        ),
        outputs=(
            Output("joint_stiffness", "Rotational stiffness of the joint.", "MN*m", "K_i"),
            Output("required_stiffness", "Least stiffness of a fully restrained joint.", "MN*m", "K_req"),
            Output("stiffness_ratio", "Stiffness over the required one. It must reach 1.", "1", "R"),
            Output("slip_force", "Force at which the stem slips.", "kN", "P_slip"),
            Output("tension_stiffness", "Stiffness of the tee in tension.", "kN/mm", "K_ten", intermediate=True),
            Output(
                "compression_stiffness", "Stiffness of the tee in compression.", "kN/mm", "K_comp", intermediate=True
            ),
            Output("flange_stiffness", "Part of the tee flange.", "kN/mm", "K_fl", intermediate=True),
            Output("stem_stiffness", "Part of the stem.", "kN/mm", "K_st", intermediate=True),
            Output("slip_stiffness", "Part of the bolt slip.", "kN/mm", "K_sl", intermediate=True),
        ),
        formulas=(
            "b = (g_tb − k_1 − t_st/2)/2, a = (b_ft − g_tb)/2 ≤ 1.25·b, b' = b − d_tb/2, a' = a + d_tb/2",
            "p = 2·W_T/n_tb, I_ft = p·t_ft³/12",
            "β_a = 1 + 12·E·I_ft/(G·p·t_ft·a'²), β_b = 1 + 12·E·I_ft/(G·p·t_ft·b'²)",
            "K_fl = 12·n_tb·E·I_ft·(a'·β_a + 3·b'·β_b)/(b'³·β_b·(4·a'·β_a + 3·b'·β_b))",
            "K_st = t_st·E·(W_T − b_fb)²/(L_stem·(W_T − b_fb + b_fb·ln(b_fb/W_T)))",
            "P_slip = n_vb·α·0.70·F_nt·A_vb·μ, α = 1.00 (A325), 0.88 (A490), K_sl = P_slip/0.19 mm",
            "K_ten = 1/(1/K_fl + 1/K_st + 1/K_sl), K_comp = 1/(1/K_st + 1/K_sl)",
            "K_i = d²·K_ten·K_comp/(K_ten + K_comp)",
            "K_req = 18·E·I_b/L_o, R = K_i/K_req",
        ),
        assumptions=(
            "E is 200,000 MPa and G is 77,200 MPa.",
            "When the tee is as wide as the beam flange, the limit value of the stem formula is used: 2·t_st·E·W_T/L_stem.",
            "The arms a' and b' are those of the final check of the standard, measured to the edge of the bolt.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "The stiffness of the column and of its panel zone is not part of this value.",
            "The strength of the joint needs its own check in mechanical/G-7750.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 13.5, step 13, equations 13.5-24 to 13.5-35; step 17 for the arms",
                note="Stiffness of the tees and the limit for a fully restrained joint. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Limit of the stem formula for a tee as wide as the beam flange.",
            ),
        ),
        related=(
            "mechanical/G-7750",
            "mechanical/G-7729",
        ),
        formula=_formula,
    )
)
