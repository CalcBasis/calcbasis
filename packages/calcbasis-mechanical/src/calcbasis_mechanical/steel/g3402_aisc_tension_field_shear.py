"""mechanical/G-3402 — shear strength of stiffened I-shape webs with tension field action, AISC 360 section G2.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g3404_aisc_hss_shear import web_coefficient

CALC_ID = "mechanical/G-3402"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_G22 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter G, section G2.2 (shear "
    "strength of interior web panels with a/h ≤ 3 considering tension field action)",
    publisher="AISC",
    license_status="method_cited",
    note="For h/t_w ≤ 1.10·√(k_v·E/F_y): V_n = 0.6·F_y·A_w. Otherwise V_n = 0.6·F_y·A_w·[C_v2 + (1 − "
    "C_v2)/(1.15·√(1 + (a/h)²))] when 2·A_w/(A_fc + A_ft) ≤ 2.5, h/b_fc ≤ 6.0 and h/b_ft ≤ 6.0, and V_n "
    "= 0.6·F_y·A_w·[C_v2 + (1 − C_v2)/(1.15·(a/h + √(1 + (a/h)²)))] if not. k_v = 5 + 5/(a/h)². φ_v = "
    "0.90, Ω_v = 1.67. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, e, ratio, spacing = (
        v["yield_strength"],
        v["elastic_modulus"],
        v["web_slenderness"],
        v["stiffener_spacing_ratio"],
    )
    kv = 5.0 + 5.0 / spacing**2
    cv2 = web_coefficient(ratio, e, fy, kv)
    web_area = v["depth"] * v["web_thickness"]
    yield_shear = 0.6 * fy * web_area / 1000.0
    if ratio <= 1.10 * math.sqrt(kv * e / fy):
        nominal = yield_shear
    elif v["flange_proportions"] == "within_limits":
        nominal = yield_shear * (cv2 + (1.0 - cv2) / (1.15 * math.sqrt(1.0 + spacing**2)))
    else:
        nominal = yield_shear * (cv2 + (1.0 - cv2) / (1.15 * (spacing + math.sqrt(1.0 + spacing**2))))
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "cv2": cv2,
        "kv": kv,
        "buckling_strength": yield_shear * cv2,
    }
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
        name="Web shear strength with tension field action (AISC 360 G2.2)",
        version="1.1.0",
        summary=(
            "Shear strength of an interior web panel of a stiffened I-shaped girder by AISC 360 section G2.2, "
            "counting the post-buckling strength from tension field action. It applies to panels with transverse "
            "stiffeners at a/h of 3 or less. The web buckling part is 0.6·F_y·A_w·C_v2 and the tension field adds "
            "a share of the remainder that depends on a/h and on whether the flanges are stout enough to anchor it."
        ),
        keywords=(
            "AISC 360",
            "G2.2",
            "tension field action",
            "plate girder shear",
            "stiffened web",
            "Cv2",
            "post-buckling",
            "LRFD",
            "ASD",
            "美标",
            "拉力场",
            "腹板屈曲后强度",
            "腹板受剪",
            "板梁",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress of the web. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("depth", "Overall depth of the section.", unit="mm", symbol="d", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_slenderness", "h/t_w: clear web depth over the web thickness.", symbol="h/t_w", **_POS),
            Param(
                "stiffener_spacing_ratio",
                "a/h: clear distance between transverse stiffeners over the clear web depth.",
                symbol="a/h",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "flange_proportions",
                "within_limits: 2·A_w/(A_fc + A_ft) ≤ 2.5, h/b_fc ≤ 6.0 and h/b_ft ≤ 6.0, so the full tension field "
                "develops. outside_limits: any of the three is exceeded, and the reduced formula applies.",
                kind="choice",
                choices=("within_limits", "outside_limits"),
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
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_v·V_n (LRFD) or V_n/Ω_v (ASD).", "kN", "V_c"),
            Output("nominal_strength", "Nominal shear strength with tension field action.", "kN", "V_n"),
            Output("utilization", "required_strength / available strength (when the shear is given).", "1"),
            Output("cv2", "Web shear buckling coefficient.", "1", "C_v2", intermediate=True),
            Output("kv", "Web plate shear buckling coefficient, 5 + 5/(a/h)².", "1", "k_v", intermediate=True),
            Output(
                "buckling_strength",
                "0.6·F_y·A_w·C_v2, the strength without the tension field.",
                "kN",
                intermediate=True,
            ),
        ),
        formulas=(
            "A_w = d·t_w,   k_v = 5 + 5/(a/h)²",
            "h/t_w ≤ 1.10·√(k_v·E/F_y): V_n = 0.6·F_y·A_w",
            "flanges within limits: V_n = 0.6·F_y·A_w·[C_v2 + (1 − C_v2)/(1.15·√(1 + (a/h)²))]",
            "otherwise: V_n = 0.6·F_y·A_w·[C_v2 + (1 − C_v2)/(1.15·(a/h + √(1 + (a/h)²)))]",
            "1.10·√(k_v·E/F_y) < h/t_w ≤ 1.37·√(k_v·E/F_y): C_v2 = 1.10·√(k_v·E/F_y)/(h/t_w)",
            "h/t_w > 1.37·√(k_v·E/F_y): C_v2 = 1.51·k_v·E/((h/t_w)²·F_y)",
            "φ_v = 0.90 (LRFD),   Ω_v = 1.67 (ASD)",
        ),
        assumptions=(
            "Interior panel with transverse stiffeners on both sides that meet the requirements of section G2.4.",
        ),
        limitations=(
            "End panels are not covered. Section G2.1 (G-3401) applies to them, or section G2.3, which gives "
            "part of the tension field strength when the flanges have equal areas and the end stiffener is "
            "strong enough.",
            "Panels with a/h above 3 are refused.",
        ),
        sources=(AISC_G22,),
        related=("mechanical/G-3401", "mechanical/G-3404", "mechanical/G-1402"),
        formula=_formula,
    )
)
