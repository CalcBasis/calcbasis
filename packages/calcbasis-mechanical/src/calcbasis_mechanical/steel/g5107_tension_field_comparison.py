"""mechanical/G-5107 — web shear with post-buckling strength: elastic buckling, Basler (AISC), Höglund (EN), GB."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3404_aisc_hss_shear import web_coefficient
from .g5101_en_web_shear_buckling_resistance import en_shear_factor, web_factor
from .g5105_gb_post_buckling_shear import ETA, shear_slenderness, ultimate_shear_factor

CALC_ID = "mechanical/G-5107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

COMPARISON = Source(
    title="Comparison of post-buckling shear models on a common basis",
    license_status="own_derivation",
    note="Every model is expressed as V/(h_w·t_w·f_y/√3), nominal (no partial factors). Elastic: τ_cr = "
    "k_τ·π²·E/(12(1 − ν²))·(t/h)² with k_τ of EN 1993-1-5 (A.5). Basler tension field: AISC 360-16 G2.2 "
    "(as G-3402), with 0.6·F_y in place of F_y/√3. Höglund rotated stress field: EN 1993-1-5 5.3 Table 5.1 "
    "(as G-5101), web contribution only. GB 50017 6.4.1 (as G-5105), with f_v replaced by f_y/√3.",
)
EN_ETA = Source(
    title="EN 1993-1-5:2006 Eurocode 3 — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="5.1(2) Note 2",
    note="η = 1.20 is recommended for steel grades up to and including S460, 1.00 for higher grades.",
)


def _formula(v, ctx):
    hw, tw, a, fy, e = (
        v["web_depth"],
        v["web_thickness"],
        v["stiffener_spacing"],
        v["yield_strength"],
        v["elastic_modulus"],
    )
    ratio_ah = a / hw
    if ratio_ah < 0.5:
        raise CalcError("out_of_scope", "a/h_w below 0.5 is outside these models.", hint="Use a wider panel.")
    tau_y = fy / math.sqrt(3.0)
    k_tau = en_shear_factor(hw, a)
    tau_cr = k_tau * math.pi**2 * e / (12.0 * (1.0 - 0.3**2)) * (tw / hw) ** 2
    elastic = min(tau_cr / tau_y, 1.0)
    # AISC G2.2 (Basler)
    kv = 5.0 + 5.0 / ratio_ah**2 if ratio_ah <= 3.0 else 5.34
    hr = hw / tw
    cv2 = web_coefficient(hr, e, fy, kv)
    if hr <= 1.10 * math.sqrt(kv * e / fy):
        basler = 1.0
    elif ratio_ah <= 3.0:
        basler = cv2 + (1.0 - cv2) / (1.15 * math.sqrt(1.0 + ratio_ah**2))
    else:
        basler = cv2
        ctx.warn("no_tension_field_aisc", "a/h > 3: AISC G2.2 allows no tension field; C_v2 alone is used.")
    basler *= 0.6 / (1.0 / math.sqrt(3.0))
    # EN 1993-1-5 (Höglund)
    eta = v["eta"]
    eps = math.sqrt(235.0 / fy)
    lam_w = hw / (37.4 * tw * eps * math.sqrt(k_tau))
    hoeglund = web_factor(lam_w, eta, v["end_post"] == "rigid")
    # GB 50017 6.4.1
    lam_s = shear_slenderness(hw, tw, a, ETA["simply_supported"], eps)
    gb = ultimate_shear_factor(lam_s)
    models = {"elastic": elastic, "basler": basler, "hoeglund": hoeglund, "gb": gb}
    unit = tau_y * hw * tw * 1e-3
    lowest = min(("basler", "hoeglund", "gb"), key=lambda k: models[k])
    if hw / tw > 250:
        ctx.warn("very_slender_web", f"h_w/t_w = {hw / tw:.0f} exceeds 250, the GB limit for post-buckling design.")
    return {
        "elastic_ratio": elastic,
        "basler_ratio": basler,
        "hoeglund_ratio": hoeglund,
        "gb_ratio": gb,
        "elastic_shear": elastic * unit,
        "basler_shear": basler * unit,
        "hoeglund_shear": hoeglund * unit,
        "gb_shear": gb * unit,
        "lowest_model": {"basler": 1, "hoeglund": 2, "gb": 3}[lowest],
        "spread": max(basler, hoeglund, gb) / min(basler, hoeglund, gb),
        "shear_buckling_factor": k_tau,
        "critical_shear_stress": tau_cr,
        "en_slenderness": lam_w,
        "gb_slenderness": lam_s,
        "cv2": cv2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tension field models compared: Basler, Höglund and GB 50017",
        version="1.0.0",
        summary=(
            "Shear capacity of one stiffened web panel by four models on a common nominal basis, "
            "V/(h_w·t_w·f_y/√3): elastic buckling only, Basler's tension field as in AISC 360 G2.2, Höglund's "
            "rotated stress field as in EN 1993-1-5 5.3, and the post-buckling formula of GB 50017 6.4.1. Shows "
            "how much post-buckling strength each code allows and which is lowest for the panel."
        ),
        keywords=(
            "tension field comparison",
            "Basler",
            "Hoglund rotated stress field",
            "post-buckling shear",
            "plate girder web",
            "拉力场 对比",
            "屈曲后强度 比较",
            "Basler Höglund",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the web between flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("stiffener_spacing", "Clear spacing of the transverse stiffeners.", unit="mm", symbol="a", **_POS),
            Param("yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=210000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "eta",
                "Factor η of EN 1993-1-5.",
                unit="1",
                symbol="η",
                required=False,
                default=1.2,
                default_reason="Recommended for grades up to S460 (EN 1993-1-5 5.1(2)); use 1.0 above.",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "end_post",
                "End post for the EN model: rigid or non_rigid.",
                kind="choice",
                choices=("rigid", "non_rigid"),
                required=False,
                default="non_rigid",
                default_reason="Interior panels away from a rigid end post.",
            ),
        ),  # fmt: skip
        outputs=(
            Output("elastic_ratio", "τ_cr/τ_y, capped at 1.", "1", "ρ_el"),
            Output("basler_ratio", "AISC G2.2 nominal shear over h_w·t_w·f_y/√3.", "1", "ρ_B"),
            Output("hoeglund_ratio", "EN χ_w (web contribution).", "1", "χ_w"),
            Output("gb_ratio", "GB V_u/(h_w·t_w·f_v).", "1", "ρ_GB"),
            Output("elastic_shear", "Shear at elastic buckling.", "kN", "V_cr"),
            Output("basler_shear", "Nominal shear by Basler/AISC.", "kN", "V_B"),
            Output("hoeglund_shear", "Nominal web shear by Höglund/EN.", "kN", "V_bw"),
            Output("gb_shear", "Nominal shear by GB 50017.", "kN", "V_u"),
            Output("lowest_model", "Lowest post-buckling model: 1 Basler, 2 Höglund, 3 GB.", "1", "min"),
            Output("spread", "Highest over lowest post-buckling model.", "1", "max/min"),
            Output("shear_buckling_factor", "k_τ.", "1", "k_τ", intermediate=True),
            Output("critical_shear_stress", "τ_cr.", "MPa", "τ_cr", intermediate=True),
            Output("en_slenderness", "λ̄_w.", "1", "λ̄_w", intermediate=True),
            Output("gb_slenderness", "λ_n,s.", "1", "λ_n,s", intermediate=True),
            Output("cv2", "AISC C_v2.", "1", "C_v2", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "τ_cr = k_τ·π²·E/(12(1 − ν²))·(t_w/h_w)²",
            "ρ_B = (0.6·√3)·[C_v2 + (1 − C_v2)/(1.15·√(1 + (a/h)²))]",
            "χ_w = 0.83/λ̄_w  or  1.37/(0.7 + λ̄_w),   λ̄_w = h_w/(37.4·t_w·ε·√k_τ)",
            "ρ_GB = 1 − 0.5(λ_n,s − 0.8)  or  1/λ_n,s^1.2",
        ),
        assumptions=(
            "Nominal values without partial factors; flanges proportioned so the full AISC tension field applies; "
            "flange contribution of EN 5.4 ignored; GB simply supported beam (η = 1.11).",
        ),
        limitations=(
            "A comparison aid, not a design check: use G-3402, G-5101 or G-5105 for the code check. Rockey's "
            "Cardiff model is not included.",
        ),
        sources=(COMPARISON, EN_ETA),
        related=("mechanical/G-3402", "mechanical/G-5101", "mechanical/G-5105", "mechanical/G-5002"),
        formula=_formula,
    )
)
