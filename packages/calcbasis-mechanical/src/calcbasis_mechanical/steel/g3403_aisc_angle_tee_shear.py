"""mechanical/G-3403 — shear strength of single angles and tee stems, AISC 360 section G3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g3404_aisc_hss_shear import web_coefficient

CALC_ID = "mechanical/G-3403"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_G3 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, section G3 (single angles and tees)",
    publisher="AISC",
    license_status="method_cited",
    note="V_n = 0.6·F_y·b·t·C_v2, with C_v2 from section G2.2 for h/t_w = b/t and k_v = 1.2. φ_v = 0.90, "
    "Ω_v = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    b, t, fy, e = v["leg_width"], v["thickness"], v["yield_strength"], v["elastic_modulus"]
    cv2 = web_coefficient(b / t, e, fy, kv=1.2)
    nominal = 0.6 * fy * b * t * cv2 / 1000.0
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "cv2": cv2,
        "shear_area": b * t,
        "slenderness": b / t,
    }
    if cv2 < 1.0:
        ctx.warn("leg_shear_buckling", f"C_v2 = {cv2:.3f}: the leg or stem buckles in shear before it yields.")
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
        name="Shear strength of single angles and tee stems (AISC 360 G3)",
        version="1.0.0",
        summary=(
            "Shear strength of a single-angle leg or a tee stem by AISC 360 section G3: V_n = 0.6·F_y·b·t·C_v2, "
            "where b is the width of the leg resisting the shear (or the depth of the tee stem), t its "
            "thickness, and C_v2 the shear buckling coefficient of section G2.2 for b/t with k_v = 1.2. "
            "φ_v = 0.90 and Ω_v = 1.67."
        ),
        keywords=(
            "AISC 360",
            "G3",
            "single angle shear",
            "tee stem shear",
            "angle leg shear",
            "Cv2",
            "kv 1.2",
            "LRFD",
            "ASD",
            "美标",
            "单角钢受剪",
            "T 形截面受剪",
            "受剪承载力",
        ),
        inputs=(
            Param(
                "leg_width",
                "Width of the angle leg that resists the shear, or the full depth of the tee stem.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Thickness of that leg or stem.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 36 ksi (250 MPa) for ASTM A36 angles. No default: "
                "it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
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
                "Required shear strength on the same basis (V_u for LRFD, V_a for ASD). Optional.",
                unit="kN",
                symbol="V_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_v·V_n (LRFD) or V_n/Ω_v (ASD).", "kN", "V_c"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "V_n"),
            Output("utilization", "V_r/V_c, when the required strength is given.", "1"),
            Output("cv2", "Shear buckling coefficient C_v2.", "1", "C_v2", intermediate=True),
            Output("shear_area", "b·t.", "mm**2", intermediate=True),
            Output("slenderness", "b/t.", "1", "b/t", intermediate=True),
        ),
        formulas=(
            "V_n = 0.6·F_y·b·t·C_v2",
            "C_v2 = 1.0 for b/t ≤ 1.10·√(k_v·E/F_y), with k_v = 1.2",
            "C_v2 = 1.10·√(k_v·E/F_y)/(b/t) for b/t ≤ 1.37·√(k_v·E/F_y)",
            "C_v2 = 1.51·k_v·E/((b/t)²·F_y) for larger b/t",
        ),
        assumptions=(
            "The shear acts along the leg or stem considered and passes through the shear centre; twisting of "
            "the angle is restrained or checked separately.",
        ),
        limitations=(
            "Torsion from a load away from the shear centre and block shear at connections are not covered.",
            "Shear in the flange of a tee is not covered here; see G-3405.",
        ),
        sources=(AISC_G3,),
        related=("mechanical/G-3401", "mechanical/G-3404", "mechanical/G-3405"),
        formula=_formula,
    )
)
