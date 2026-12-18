"""mechanical/G-3405 — shear strength of I-shapes and tees loaded in the weak axis, AISC 360 section G6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g3404_aisc_hss_shear import web_coefficient

CALC_ID = "mechanical/G-3405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_G6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, section G6 (weak-axis shear in "
    "doubly symmetric and singly symmetric shapes)",
    publisher="AISC",
    license_status="method_cited",
    note="For each shear-resisting element V_n = 0.6·F_y·b_f·t_f·C_v2, with C_v2 from section G2.2 using "
    "h/t_w = b_f/(2·t_f) for I-shapes and tees and k_v = 1.2. φ_v = 0.90, Ω_v = 1.67. Method cited; text not "
    "reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    fy, e, width, thickness = v["yield_strength"], v["elastic_modulus"], v["flange_width"], v["flange_thickness"]
    count = 2 if v["shape"] == "i_shape" else 1
    ratio = width / (2.0 * thickness)
    cv2 = web_coefficient(ratio, e, fy, 1.2)
    nominal = count * 0.6 * fy * width * thickness * cv2 / 1000.0
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "cv2": cv2,
        "flange_slenderness": ratio,
    }
    if cv2 < 1.0:
        ctx.warn("flange_shear_buckling", f"The flange outstand buckles in shear before it yields: C_v2 = {cv2:.3f}.")
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required shear is {out['utilization']:.2f} times the available shear strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weak-axis shear strength of I-shapes and tees (AISC 360 G6)",
        version="1.0.0",
        summary=(
            "Shear strength of an I-shaped member or a tee loaded across its weak axis, by AISC 360 section G6. "
            "The flanges carry the shear, so the shear area is the flange width times its thickness, counted for "
            "each flange. Flange outstands of rolled shapes are stocky enough that shear yielding governs."
        ),
        keywords=(
            "AISC 360",
            "G6",
            "weak-axis shear",
            "minor axis shear",
            "flange shear",
            "I-shape",
            "tee",
            "LRFD",
            "ASD",
            "美标",
            "弱轴受剪",
            "翼缘受剪",
            "抗剪强度",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("flange_width", "Full width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param(
                "shape",
                "i_shape: two flanges resist the shear. tee: one flange.",
                kind="choice",
                choices=("i_shape", "tee"),
            ),
            Param(
                "design_basis",
                "LRFD: φ_v·V_n, to compare with factored loads. ASD: V_n/Ω_v, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_strength",
                "Required weak-axis shear strength on the same basis (V_u for LRFD, V_a for ASD). Optional.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_v·V_n (LRFD) or V_n/Ω_v (ASD).", "kN", "V_c"),
            Output("nominal_strength", "Nominal weak-axis shear strength, all flanges.", "kN", "V_n"),
            Output("utilization", "required_strength / available strength (when the shear is given).", "1"),
            Output("cv2", "Shear buckling coefficient of the flange outstand.", "1", "C_v2", intermediate=True),
            Output("flange_slenderness", "b_f/(2·t_f).", "1", "b_f/2t_f", intermediate=True),
        ),
        formulas=(
            "V_n = n·0.6·F_y·b_f·t_f·C_v2,   n = 2 for an I-shape, 1 for a tee",
            "C_v2 from section G2.2 with h/t_w = b_f/(2·t_f) and k_v = 1.2",
            "b_f/(2·t_f) ≤ 1.10·√(k_v·E/F_y): C_v2 = 1.0",
            "φ_v = 0.90 (LRFD),   Ω_v = 1.67 (ASD)",
        ),
        assumptions=("The load passes through the shear centre, so the member does not twist.",),
        limitations=(
            "Channels loaded in the weak axis are not through the shear centre unless restrained; torsion is not "
            "checked here.",
            "HSS and box sections are covered by G-3404.",
        ),
        sources=(AISC_G6,),
        related=("mechanical/G-3401", "mechanical/G-3404", "mechanical/G-3005"),
        formula=_formula,
    )
)
