"""mechanical/G-5405 — box girder flange in compression with torsion, FHWA handbook after AASHTO LRFD 6.11.8.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-5405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_K_DIVISOR = {1: 0.125, 2: 1.120}


def _formula(v, ctx):
    w, t, fy, e = v["panel_width"], v["thickness"], v["yield_strength"], v["elastic_modulus"]
    n = int(v["stiffener_count"])
    inertia, torque, area = v["stiffener_inertia"], v["torque"], v["enclosed_area"]
    if (n > 0) != (inertia is not None):
        raise CalcError(
            "missing_input" if n else "invalid_value",
            f"{CALC_ID}: stiffener_inertia goes with stiffener_count of 1 or 2. No result is returned.",
            hint="Enter both, or leave the inertia out for a flange without stiffeners.",
        )
    if torque and area is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: enclosed_area is needed with a torque. No result is returned.",
            hint="Enter the area inside the mid-planes of the plates.",
        )
    fv = abs(torque) * 1e6 / (2.0 * area * 1e6 * t) if torque else 0.0
    f_vr = 0.75 * v["shear_factor"] * fy / sqrt(3.0)
    if fv > f_vr:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the torsional shear stress {fv:.0f} MPa is above the limit {f_vr:.0f} MPa. No result is returned.",
            hint="Use a thicker flange or a larger box.",
        )
    slenderness = w / t
    stiff = inertia * 1e4 / (w * t**3) if n else 0.0
    k_calc = (stiff / _K_DIVISOR[n]) ** (1.0 / 3.0) if n else 4.0
    if k_calc < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stiffener gives k = {k_calc:.2f}, below 1. No result is returned.",
            hint="Use a stiffer stiffener, or leave it out and enter the full width between the webs.",
        )
    k = min(k_calc, 4.0)
    ks = min((5.34 + 2.84 * stiff ** (1.0 / 3.0)) / (n + 1) ** 2, 5.34)
    delta = sqrt(1.0 - 3.0 * (fv / fy) ** 2)
    fyr = min((delta - v["residual_ratio"]) * fy, v["web_yield_strength"] or fy)
    lam_p = 0.57 * sqrt(e * k / (fy * delta))
    lam_r = 0.95 * sqrt(e * k / fyr)
    rb, rh = v["load_shedding_factor"], v["hybrid_factor"]
    if slenderness <= lam_p:
        fcb, zone = rb * rh * fy * delta, 1.0
    elif slenderness <= lam_r:
        ratio = (slenderness - lam_p) / (lam_r - lam_p)
        fcb, zone = rb * rh * fy * (delta - (delta - (delta - v["residual_ratio"]) / rh) * ratio), 2.0
    else:
        fcb, zone = 0.9 * e * rb * k / slenderness**2, 3.0
    shear_limit = 1.12 * sqrt(e * ks / fy)
    fcv = 0.58 * fy
    if fv > 0.0 and slenderness > shear_limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: b/t = {slenderness:.0f} is above {shear_limit:.0f}, so shear buckling governs. No result is returned.",
            hint="Use a thicker flange or more stiffeners. The source does not work out this range.",
        )
    fnc = fcb * sqrt(1.0 - (fv / (v["shear_factor"] * fcv)) ** 2)
    design = v["flexure_factor"] * fnc
    out = {
        "design_resistance": design,
        "nominal_resistance": fnc,
        "torsional_shear_stress": fv,
        "governing_range": zone,
        "compression_resistance": fcb,
        "slenderness": slenderness,
        "compact_limit": lam_p,
        "noncompact_limit": lam_r,
        "buckling_coefficient": k,
        "shear_buckling_coefficient": ks,
        "torsion_factor": delta,
        "torsional_shear_limit": f_vr,
    }
    if v["flange_stress"] is not None:
        out["utilisation"] = v["flange_stress"] / design
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The flange stress is above the design resistance.")
    if zone == 3.0:
        ctx.warn("slender_flange", "The flange is slender: elastic buckling governs. A stiffener would help.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Box and tub girder compression flange with torsion (AASHTO LRFD)",
        version="1.0.1",
        summary=(
            "Flexural resistance of the bottom flange of a steel box or tub girder in compression, with or without "
            "longitudinal stiffeners, reduced for the shear stress from torsion."
        ),
        keywords=(
            "box girder bottom flange compression resistance",
            "tub girder flange buckling",
            "AASHTO 6.11.8.2 box flange",
            "St. Venant torsional shear stress in box flange",
            "longitudinal flange stiffener plate buckling coefficient",
            "箱形梁 受压翼缘 扭转",
            "钢箱梁 底板 屈曲 承载力",
            "槽形钢梁 底板 纵向加劲肋 AASHTO",
        ),
        inputs=(
            Param(
                "panel_width",
                "Largest flange width between a web and a stiffener, or between stiffeners. Without stiffeners, between the webs.",
                unit="mm",
                symbol="w",
                **_POS,
            ),
            Param("thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("yield_strength", "Yield strength of the flange.", unit="MPa", symbol="F_yc", **_POS),
            Param(
                "stiffener_count",
                "Equally spaced longitudinal stiffeners on the flange.",
                unit="1",
                symbol="n",
                default=0.0,
                default_reason="No stiffeners.",
                whole=True,
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "stiffener_inertia",
                "Moment of inertia of one stiffener about its base at the flange.",
                unit="cm^4",
                symbol="I_s",
                required=False,
                **_POS,
            ),
            Param("torque", "Factored torque.", unit="kN*m", symbol="T", required=False),
            Param(
                "enclosed_area",
                "Area enclosed by the mid-planes of the box walls.",
                unit="m^2",
                symbol="A_o",
                required=False,
                **_POS,
            ),
            Param(
                "flange_stress",
                "Factored compressive bending stress in the flange.",
                unit="MPa",
                symbol="f_bu",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "load_shedding_factor",
                "Web load-shedding factor.",
                unit="1",
                symbol="R_b",
                default=1.0,
                default_reason="Webs that do not buckle in bending, and all checks during construction.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Webs and flanges of the same steel.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the webs. Left out: as the flange.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param(
                "residual_ratio",
                "Residual stress over the yield strength, in the noncompact limit.",
                unit="1",
                symbol="r",
                default=0.3,
                default_reason="Value in the curved girder example. The straight girder example has 0.4.",
                hard_min=0.3,
                hard_max=0.4,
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
                "flexure_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for shear.",
                unit="1",
                symbol="φ_v",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design resistance of the flange as a stress.", "MPa", "φ_f·F_nc"),
            Output("nominal_resistance", "Nominal resistance with torsion.", "MPa", "F_nc"),
            Output("utilisation", "Flange stress over the design resistance.", "1", "U"),
            Output("torsional_shear_stress", "Shear stress from torsion.", "MPa", "f_v"),
            Output("governing_range", "1 = yielding, 2 = inelastic buckling, 3 = elastic buckling.", "1"),
            Output("compression_resistance", "Resistance to compression alone.", "MPa", "F_cb", intermediate=True),
            Output("slenderness", "Width over thickness.", "1", "λ_f", intermediate=True),
            Output("compact_limit", "Slenderness up to which the flange yields.", "1", "λ_p", intermediate=True),
            Output("noncompact_limit", "Slenderness where elastic buckling starts.", "1", "λ_r", intermediate=True),
            Output("buckling_coefficient", "Buckling coefficient for compression.", "1", "k", intermediate=True),
            Output("shear_buckling_coefficient", "Buckling coefficient for shear.", "1", "k_s", intermediate=True),
            Output("torsion_factor", "Reduction for torsional shear.", "1", "Δ", intermediate=True),
            Output("torsional_shear_limit", "Limit of the torsional shear stress.", "MPa", "F_vr", intermediate=True),
        ),
        formulas=(
            "f_v = T/(2·A_o·t_f) ≤ F_vr = 0.75·φ_v·F_yc/√3, Δ = √(1 − 3·(f_v/F_yc)²)",
            "k = 4 (n = 0), [8·I_s/(w·t_f³)]^(1/3) (n = 1), [I_s/(1.12·w·t_f³)]^(1/3) (n = 2), ≤ 4",
            "k_s = [5.34 + 2.84·(I_s/(w·t_f³))^(1/3)]/(n + 1)² ≤ 5.34",
            "λ_f = w/t_f, λ_p = 0.57·√(E·k/(F_yc·Δ)), λ_r = 0.95·√(E·k/F_yr)",
            "F_yr = (Δ − r)·F_yc ≤ F_yw",
            "λ_f ≤ λ_p: F_cb = R_b·R_h·F_yc·Δ",
            "λ_f ≤ λ_r: F_cb = R_b·R_h·F_yc·[Δ − (Δ − (Δ − r)/R_h)·(λ_f − λ_p)/(λ_r − λ_p)]",
            "λ_f > λ_r: F_cb = 0.9·E·R_b·k/λ_f²",
            "F_nc = F_cb·√(1 − (f_v/(φ_v·F_cv))²), F_cv = 0.58·F_yc for λ_f ≤ 1.12·√(E·k_s/F_yc)",
        ),
        assumptions=(
            "The flange is fully effective: its width is at most one fifth of the effective span.",
            "The stiffeners have the same yield strength as the flange and divide it into equal panels.",
            "The residual stress ratio r counts in F_yr and in the line between λ_p and λ_r. The straight girder example has 0.4 in "
            "F_yr but 0.3 in the line, which ends above the elastic curve; the page does not follow it there.",
            "For two stiffeners k comes from the stiffness that the standard requires, I_s = 1.12·k³·w·t_f³.",
        ),
        limitations=(
            "Up to two longitudinal stiffeners. Local buckling of the stiffeners is not checked.",
            "With torsion, flanges where shear buckling governs are refused.",
            "Bending of the flange across the box and distortion stresses are not included.",
            "The handbook follows the AASHTO LRFD editions of 2010 to 2015. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("curved_tub", "7.7.1.2.1, 7.10.1.2 and 7.10.3 (equations of AASHTO LRFD 6.11.8.2 and 6.11.11.2)"),
            fhwa("straight_tub", "8.6.1.3 and 8.10.1 (stiffened and slender unstiffened flange)"),
        ),
        related=("mechanical/G-7180", "mechanical/G-3509"),
        formula=_formula,
    )
)
