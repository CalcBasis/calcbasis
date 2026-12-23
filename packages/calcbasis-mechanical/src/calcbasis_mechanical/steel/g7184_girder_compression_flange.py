"""mechanical/G-7184 — compression flange of a noncomposite plate girder, AASHTO LRFD 6.10.8 and 6.10.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import flange_radius, lateral_torsional_stress
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7184"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    b, t, tw, d, dc = (
        v["flange_width"],
        v["flange_thickness"],
        v["web_thickness"],
        v["web_depth"],
        v["web_compression_depth"],
    )
    fy, e = v["yield_strength"], v["elastic_modulus"]
    fyw = v["web_yield_strength"] or fy
    rb, rh, phi = v["load_shedding_factor"], v["hybrid_factor"], v["flexure_factor"]
    length = v["unbraced_length"] * 1000.0
    if dc >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: web_compression_depth is not smaller than web_depth. No result is returned.",
            hint="Enter the part of the web between the elastic neutral axis and the compression flange.",
        )
    fyr = max(min(0.7 * fy, fyw), 0.5 * fy)
    top = rb * rh * fy
    drop = 1.0 - fyr / (rh * fy)
    lam, lam_p, lam_r = b / (2.0 * t), 0.38 * sqrt(e / fy), 0.56 * sqrt(e / fyr)
    if lam > 12.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flange slenderness {lam:.1f} is above 12. No result is returned.",
            hint="Use a thicker flange.",
        )
    if lam > lam_r:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flange slenderness {lam:.1f} is above {lam_r:.1f}. No result is returned.",
            hint="Use a thicker flange. The source does not cover slender flanges.",
        )
    local = top if lam <= lam_p else (1.0 - drop * (lam - lam_p) / (lam_r - lam_p)) * top
    ratio = v["stress_ratio"]
    cb = 1.0 if ratio is None else min(1.75 - 1.05 * ratio + 0.3 * ratio**2, 2.3)
    rt = flange_radius(b, t, dc, tw)
    lp, lr = rt * sqrt(e / fy), pi * rt * sqrt(e / fyr)
    fcr = lateral_torsional_stress(cb, rb, e, length, rt)
    if length <= lp:
        lateral = top
    elif length <= lr:
        lateral = min(cb * (1.0 - drop * (length - lp) / (lr - lp)) * top, top)
    else:
        lateral = min(fcr, top)
    fnc = min(local, lateral)
    k = 9.0 / (dc / d) ** 2
    web = min(0.9 * e * k / (d / tw) ** 2, rh * fy, fyw / 0.7)
    slender = 2.0 * dc / tw > 5.7 * sqrt(e / fy)
    fbu, first = v["flange_stress"], v["lateral_stress"]
    first_order = 1.2 * lp * sqrt(cb * rb * fy / fbu)
    af = 1.0
    if first > 0.0 and length > first_order:
        if fbu >= fcr:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the flange stress is above the elastic buckling stress {fcr:.0f} MPa. No result is returned.",
                hint="Shorten the unbraced length or lower the stress.",
            )
        af = max(0.85 / (1.0 - fbu / fcr), 1.0)
    lat = af * first
    strength = (fbu + lat / 3.0) / (phi * fnc)
    out = {
        "nominal_resistance": fnc,
        "strength_utilisation": strength,
        "utilisation": strength,
        "local_buckling_resistance": local,
        "lateral_buckling_resistance": lateral,
        "amplified_lateral_stress": lat,
        "amplification": af,
        "web_buckling_stress": web,
        "flange_slenderness": lam,
        "compact_limit": lam_p,
        "noncompact_limit": lam_r,
        "moment_factor": cb,
        "effective_radius": rt,
        "plastic_length": lp / 1000.0,
        "elastic_length": lr / 1000.0,
        "first_order_length": first_order / 1000.0,
        "elastic_buckling_stress": fcr,
    }
    checks = [strength]
    if v["stage"] == "construction":
        if first > 0.0:
            out["yield_utilisation"] = (fbu + lat) / (phi * rh * fy)
            checks.append(out["yield_utilisation"])
        if slender:
            out["web_utilisation"] = fbu / (phi * web)
            checks.append(out["web_utilisation"])
    out["utilisation"] = max(checks)
    if out["utilisation"] > 1.0:
        ctx.warn("overstressed", "At least one check of the compression flange is not met.")
    if lat > 0.6 * fy:
        ctx.warn("lateral_limit", "The lateral bending stress is above 0.6 of the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression flange of a bridge girder: local and lateral torsional buckling (AASHTO LRFD)",
        version="1.0.0",
        summary="Resistance of the compression flange of a steel plate girder between two braces, with local buckling, lateral torsional buckling, flange lateral bending and bend-buckling of the web.",
        keywords=(
            "AASHTO 6.10.8.2 compression flange resistance",
            "bridge girder lateral torsional buckling Fnc",
            "constructibility check steel I-girder",
            "web bend-buckling Fcrw",
            "second-order amplification flange lateral bending",
            "桥梁钢板梁 受压翼缘 局部屈曲 侧扭屈曲",
            "钢梁 施工阶段 翼缘验算 AASHTO",
            "腹板弯曲屈曲 桥梁",
        ),
        inputs=(
            Param(
                "stage",
                "construction: also checks yielding and bend-buckling of the web. strength: finished bridge, strength limit state.",
                kind="choice",
                choices=("construction", "strength"),
            ),
            Param("flange_width", "Width of the compression flange.", unit="mm", symbol="b_fc", **_POS),
            Param("flange_thickness", "Thickness of the compression flange.", unit="mm", symbol="t_fc", **_POS),
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_compression_depth",
                "Depth of the web in compression in the elastic range.",
                unit="mm",
                symbol="D_c",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the compression flange.", unit="MPa", symbol="F_yc", **_POS),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Left out: as the flange.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Distance between the braces of the compression flange.",
                unit="m",
                symbol="L_b",
                **_POS,
            ),
            Param(
                "flange_stress",
                "Largest factored compressive bending stress in the unbraced length, without lateral bending.",
                unit="MPa",
                symbol="f_bu",
                **_POS,
            ),
            Param(
                "lateral_stress",
                "First-order lateral bending stress of the flange, positive.",
                unit="MPa",
                symbol="f_l1",
                default=0.0,
                default_reason="No lateral bending.",
                hard_min=0.0,
            ),
            Param(
                "stress_ratio",
                "Smaller over larger end stress f_1/f_2, compression positive. Left out, or with a larger stress inside the panel: C_b = 1.",
                unit="1",
                symbol="f_1/f_2",
                required=False,
                hard_min=-10.0,
                hard_max=1.0,
            ),
            Param(
                "load_shedding_factor",
                "Web load-shedding factor.",
                unit="1",
                symbol="R_b",
                default=1.0,
                default_reason="Always 1 during construction.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Web and flanges of the same steel.",
                hard_max=1.0,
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
                "flexure_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance of the flange.", "MPa", "F_nc"),
            Output("utilisation", "Largest of the checks.", "1", "U"),
            Output("strength_utilisation", "Check of buckling with one third of the lateral bending.", "1", "U_1"),
            Output("yield_utilisation", "Check of yielding at the flange tips, construction only.", "1", "U_2"),
            Output("web_utilisation", "Check of web bend-buckling, construction only.", "1", "U_3"),
            Output("local_buckling_resistance", "Resistance to local buckling.", "MPa", "F_nc,FLB"),
            Output("lateral_buckling_resistance", "Resistance to lateral torsional buckling.", "MPa", "F_nc,LTB"),
            Output("amplified_lateral_stress", "Lateral bending stress with second-order effects.", "MPa", "f_l"),
            Output("amplification", "Amplification factor.", "1", "AF", intermediate=True),
            Output("web_buckling_stress", "Bend-buckling stress of the web.", "MPa", "F_crw", intermediate=True),
            Output("flange_slenderness", "Flange slenderness.", "1", "λ_f", intermediate=True),
            Output("compact_limit", "Limit for a compact flange.", "1", "λ_pf", intermediate=True),
            Output("noncompact_limit", "Limit for a noncompact flange.", "1", "λ_rf", intermediate=True),
            Output("moment_factor", "Moment gradient factor.", "1", "C_b", intermediate=True),
            Output("effective_radius", "Effective radius of gyration of the flange.", "mm", "r_t", intermediate=True),
            Output("plastic_length", "Unbraced length up to which the flange yields.", "m", "L_p", intermediate=True),
            Output("elastic_length", "Unbraced length where elastic buckling starts.", "m", "L_r", intermediate=True),
            Output("first_order_length", "Unbraced length up to which AF = 1.", "m", "L_1", intermediate=True),
            Output(
                "elastic_buckling_stress",
                "Elastic lateral torsional buckling stress.",
                "MPa",
                "F_cr",
                intermediate=True,
            ),
        ),
        formulas=(
            "λ_f = b_fc/(2·t_fc), λ_pf = 0.38·√(E/F_yc), λ_rf = 0.56·√(E/F_yr)",
            "F_yr = min(0.7·F_yc, F_yw) ≥ 0.5·F_yc",
            "FLB: F_nc = R_b·R_h·F_yc·[1 − (1 − F_yr/(R_h·F_yc))·(λ_f − λ_pf)/(λ_rf − λ_pf)]",
            "r_t = b_fc/√(12·(1 + D_c·t_w/(3·b_fc·t_fc)))",
            "L_p = r_t·√(E/F_yc), L_r = π·r_t·√(E/F_yr)",
            "C_b = 1.75 − 1.05·(f_1/f_2) + 0.3·(f_1/f_2)² ≤ 2.3",
            "LTB: F_nc = C_b·R_b·R_h·F_yc·[1 − (1 − F_yr/(R_h·F_yc))·(L_b − L_p)/(L_r − L_p)]",
            "L_b > L_r: F_nc = F_cr = C_b·R_b·π²·E/(L_b/r_t)², all F_nc ≤ R_b·R_h·F_yc",
            "AF = 0.85/(1 − f_bu/F_cr) ≥ 1 for L_b > L_1 = 1.2·L_p·√(C_b·R_b·F_yc/f_bu)",
            "F_crw = 0.9·E·k/(D/t_w)² ≤ R_h·F_yc and F_yw/0.7, k = 9/(D_c/D)²",
            "U_1 = (f_bu + f_l/3)/(φ_f·F_nc), f_l = AF·f_l1",
            "U_2 = (f_bu + f_l)/(φ_f·R_h·F_yc), U_3 = f_bu/(φ_f·F_crw)",
        ),
        assumptions=(
            "Prismatic girder between the braces. The braces are stiff enough, see mechanical/G-7178.",
            "Bend-buckling of the web is checked only for slender webs, 2·D_c/t_w > 5.7·√(E/F_yc).",
            "The web has no longitudinal stiffener.",
        ),
        limitations=(
            "Flange slenderness up to 12 and up to the noncompact limit.",
            "The extra strength of compact webs (Appendix A6 of the standard) is not used.",
            "The tension flange is not checked.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("i_girder", "10.2.1.4.1, 10.2.4 and 10.3.1.1 (AASHTO LRFD 6.10.1.6, 6.10.1.9, 6.10.3.2 and 6.10.8.2)"),
            fhwa("straight_tub", "8.2 (top flanges during construction)"),
            fhwa("curved_tub", "7.7 (moment gradient factor)"),
        ),
        related=(
            "mechanical/G-7183",
            "mechanical/G-7185",
            "mechanical/G-7179",
        ),
        formula=_formula,
    )
)
