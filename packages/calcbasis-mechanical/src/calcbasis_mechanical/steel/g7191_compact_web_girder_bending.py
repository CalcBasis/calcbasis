"""mechanical/G-7191 — bending of girders with a compact or noncompact web, AASHTO LRFD Appendix A6 in the FHWA handbook."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import flange_radius, moment_gradient, onset_stress
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7191"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, dc, dcp = v["web_depth"], v["web_thickness"], v["web_compression_depth"], v["plastic_web_compression_depth"]
    bc, tc, bt, tt = (
        v[k] for k in ("flange_width", "flange_thickness", "tension_flange_width", "tension_flange_thickness")
    )
    fyc, fyt, e = v["yield_strength"], v["tension_yield_strength"] or v["yield_strength"], v["elastic_modulus"]
    fyw, rh = v["web_yield_strength"] or fyc, v["hybrid_factor"]
    mp, myc, myt = v["plastic_moment"], v["yield_moment_compression"], v["yield_moment_tension"]

    def refuse(text, hint="Use mechanical/G-7184, which covers slender webs."):
        raise CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)

    if max(dc, dcp) > d:
        refuse("the web in compression is deeper than the web.", "Check the elastic and the plastic neutral axis.")
    slenderness, limit = 2.0 * dc / tw, 5.7 * sqrt(e / fyc)
    if slenderness > limit:
        refuse(f"the web is slender (2·D_c/t_w = {slenderness:.1f}, limit {limit:.1f}).")
    if tc * bc**3 < 0.3 * tt * bt**3:
        refuse("the compression flange has less than 0.3 of the lateral inertia of the tension flange.")
    plastic_limit = sqrt(e / fyc) / (0.54 * mp / (rh * min(myc, myt)) - 0.09) ** 2
    compact = min(plastic_limit, limit * dcp / dc)
    shape_c, shape_t = mp / myc, mp / myt
    if 2.0 * dcp / tw <= compact:
        rpc, rpt = shape_c, shape_t
    else:
        lower = min(compact * dc / dcp, limit)
        part = (slenderness - lower) / (limit - lower) if limit > lower else 0.0
        part = max(part, 0.0)
        rpc = min((1.0 - (1.0 - rh / shape_c) * part) * shape_c, shape_c)
        rpt = min((1.0 - (1.0 - rh / shape_t) * part) * shape_t, shape_t)
    sxc, sxt = myc / fyc * 1e6, myt / fyt * 1e6
    top = rpc * myc
    fyr = onset_stress(fyc, fyw, rh * fyt * sxt / sxc)
    floor = fyr * sxc / 1e6
    flange, flange_p = bc / (2.0 * tc), 0.38 * sqrt(e / fyc)
    kc = 0.76 if v["section_type"] == "rolled" else min(max(4.0 / sqrt(d / tw), 0.35), 0.76)
    flange_r = 0.95 * sqrt(kc * e / fyr)
    if flange > flange_r:
        refuse(f"the compression flange is slender ({flange:.1f}, limit {flange_r:.1f}).", "Use a thicker flange.")
    local = top
    if flange > flange_p:
        local = min((1.0 - (1.0 - floor / top) * (flange - flange_p) / (flange_r - flange_p)) * top, top)
    radius = flange_radius(bc, tc, dc, tw)
    h = d + 0.5 * (tc + tt)
    torsion = (d * tw**3 + bc * tc**3 * (1.0 - 0.63 * tc / bc) + bt * tt**3 * (1.0 - 0.63 * tt / bt)) / 3.0
    x = torsion / (sxc * h)
    lp = radius * sqrt(e / fyc)
    lr = 1.95 * radius * e / fyr * sqrt(x) * sqrt(1.0 + sqrt(1.0 + 6.76 * (fyr / (e * x)) ** 2))
    length = v["unbraced_length"] * 1000.0
    cb = 1.0 if v["moment_ratio"] is None else moment_gradient(v["moment_ratio"])
    if length <= lp:
        lateral = top
    elif length <= lr:
        lateral = min(cb * (1.0 - (1.0 - floor / top) * (length - lp) / (lr - lp)) * top, top)
    else:
        ratio = (length / radius) ** 2
        lateral = min(cb * pi**2 * e / ratio * sqrt(1.0 + 0.078 * x * ratio) * sxc / 1e6, top)
    mnc, mnt = min(local, lateral), rpt * myt
    out = {
        "compression_resistance": mnc,
        "tension_resistance": mnt,
        "local_buckling_moment": local,
        "lateral_buckling_moment": lateral,
        "plastification_compression": rpc,
        "plastification_tension": rpt,
        "gradient_factor": cb,
        "compact_length": lp / 1000.0,
        "noncompact_length": lr / 1000.0,
        "radius_of_gyration": radius,
        "torsion_constant": torsion / 1e4,
        "onset_stress": fyr,
        "web_slenderness": slenderness,
        "compact_web_limit": compact,
    }
    if v["moment"] is not None:
        phi = v["bending_factor"]
        first = (v["moment"] + v["lateral_stress"] * sxc / 3e6) / (phi * mnc)
        out["utilisation"] = max(first, v["moment"] / (phi * mnt))
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the design resistance.")
    if v["lateral_stress"] > 0.6 * fyc:
        ctx.warn("lateral_stress_limit", "The lateral bending stress is above 0.6 of the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a bridge girder with a compact or noncompact web (AASHTO LRFD Appendix A6)",
        version="1.0.0",
        summary="Moment resistance of an I-girder in negative bending or without a composite deck, when its web is compact or noncompact, with web plastification, flange local buckling and lateral torsional buckling.",
        keywords=(
            "AASHTO Appendix A6 flexural resistance",
            "web plastification factor R_pc",
            "noncompact web I-girder negative bending",
            "bridge beam pier section moment resistance",
            "钢桥 负弯矩截面 受弯承载力",
            "腹板塑性系数 附录 A6",
            "非紧凑腹板 工字梁 支点截面",
        ),
        inputs=(
            Param("section_type", "How the beam is made.", kind="choice", choices=("built_up", "rolled")),
            Param("web_depth", "Web depth between the flanges.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("flange_width", "Width of the compression flange.", unit="mm", symbol="b_fc", **_POS),
            Param("flange_thickness", "Thickness of the compression flange.", unit="mm", symbol="t_fc", **_POS),
            Param("tension_flange_width", "Width of the tension flange.", unit="mm", symbol="b_ft", **_POS),
            Param("tension_flange_thickness", "Thickness of the tension flange.", unit="mm", symbol="t_ft", **_POS),
            Param("web_compression_depth", "Elastic depth of the web in compression.", unit="mm", symbol="D_c", **_POS),
            Param(
                "plastic_web_compression_depth",
                "Depth of the web in compression at the plastic moment.",
                unit="mm",
                symbol="D_cp",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength of the compression flange.",
                unit="MPa",
                symbol="F_yc",
                hard_max=485.0,
                **_POS,
            ),
            Param(
                "tension_yield_strength",
                "Yield strength of the tension flange. Without it, that of the compression flange.",
                unit="MPa",
                symbol="F_yt",
                required=False,
                hard_max=485.0,
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Without it, that of the compression flange.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                hard_max=485.0,
                **_POS,
            ),
            Param(
                "plastic_moment",
                "Plastic moment of the section, with the deck reinforcement.",
                unit="kN*m",
                symbol="M_p",
                **_POS,
            ),
            Param(
                "yield_moment_compression",
                "Yield moment for the compression flange.",
                unit="kN*m",
                symbol="M_yc",
                **_POS,
            ),
            Param("yield_moment_tension", "Yield moment for the tension flange.", unit="kN*m", symbol="M_yt", **_POS),
            Param(
                "unbraced_length",
                "Distance between the braces of the compression flange.",
                unit="m",
                symbol="L_b",
                **_POS,
            ),
            Param(
                "moment_ratio",
                "Smaller over larger end moment of the unbraced length. Negative when the moment changes sign. Without it C_b = 1.",
                unit="1",
                symbol="M_1/M_2",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param("moment", "Factored bending moment.", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
            Param(
                "lateral_stress",
                "Lateral bending stress in the compression flange.",
                unit="MPa",
                symbol="f_l",
                default=0.0,
                default_reason="No lateral bending.",
                hard_min=0.0,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Web and flanges of the same strength.",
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
                "bending_factor",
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
            Output("compression_resistance", "Nominal moment resistance of the compression flange.", "kN*m", "M_nc"),
            Output("tension_resistance", "Nominal moment resistance of the tension flange.", "kN*m", "M_nt"),
            Output("utilisation", "Largest ratio of moment to design resistance.", "1", "U"),
            Output("local_buckling_moment", "Resistance to flange local buckling.", "kN*m", "M_nc,FLB"),
            Output("lateral_buckling_moment", "Resistance to lateral torsional buckling.", "kN*m", "M_nc,LTB"),
            Output(
                "plastification_compression",
                "Web plastification factor, compression flange.",
                "1",
                "R_pc",
                intermediate=True,
            ),
            Output(
                "plastification_tension", "Web plastification factor, tension flange.", "1", "R_pt", intermediate=True
            ),
            Output("gradient_factor", "Moment gradient factor.", "1", "C_b", intermediate=True),
            Output("compact_length", "Unbraced length for the full resistance.", "m", "L_p", intermediate=True),
            Output(
                "noncompact_length", "Unbraced length where elastic buckling starts.", "m", "L_r", intermediate=True
            ),
            Output("radius_of_gyration", "Effective radius of gyration.", "mm", "r_t", intermediate=True),
            Output("torsion_constant", "St. Venant torsion constant.", "cm^4", "J", intermediate=True),
            Output("onset_stress", "Stress at the onset of yielding.", "MPa", "F_yr", intermediate=True),
            Output("web_slenderness", "Web slenderness.", "1", "λ_w", intermediate=True),
            Output("compact_web_limit", "Limit of a compact web, for 2·D_cp/t_w.", "1", "λ_pw,p", intermediate=True),
        ),
        formulas=(
            "λ_w = 2·D_c/t_w ≤ λ_rw = 5.7·√(E/F_yc)",
            "λ_pw,p = √(E/F_yc)/(0.54·M_p/(R_h·M_y) − 0.09)² ≤ λ_rw·D_cp/D_c",
            "2·D_cp/t_w ≤ λ_pw,p: R_pc = M_p/M_yc, R_pt = M_p/M_yt",
            "Otherwise R_p = [1 − (1 − R_h·M_y/M_p)·(λ_w − λ_pw)/(λ_rw − λ_pw)]·M_p/M_y",
            "λ_pw = λ_pw,p·D_c/D_cp ≤ λ_rw",
            "F_yr = min(0.7·F_yc, R_h·F_yt·S_xt/S_xc, F_yw) ≥ 0.5·F_yc",
            "FLB: M_nc = [1 − (1 − ρ)·(λ_f − λ_pf)/(λ_rf − λ_pf)]·R_pc·M_yc",
            "ρ = F_yr·S_xc/(R_pc·M_yc), λ_f = b_fc/(2·t_fc)",
            "λ_pf = 0.38·√(E/F_yc), λ_rf = 0.95·√(k_c·E/F_yr)",
            "k_c = 4/√(D/t_w), from 0.35 to 0.76. Rolled beams: 0.76",
            "L_p = r_t·√(E/F_yc), x = J/(S_xc·h), h = D + (t_fc + t_ft)/2",
            "L_r = 1.95·r_t·(E/F_yr)·√x·√(1 + √(1 + 6.76·(F_yr/(E·x))²))",
            "LTB: M_nc = C_b·[1 − (1 − ρ)·(L_b − L_p)/(L_r − L_p)]·R_pc·M_yc",
            "L_b > L_r: M_nc = S_xc·C_b·π²·E/(L_b/r_t)²·√(1 + 0.078·x·(L_b/r_t)²)",
            "C_b = 1.75 − 1.05·(M_1/M_2) + 0.3·(M_1/M_2)² ≤ 2.3",
            "J = [D·t_w³ + Σ b_f·t_f³·(1 − 0.63·t_f/b_f)]/3",
            "U = max((M_u + f_l·S_xc/3)/(φ_f·M_nc), M_u/(φ_f·R_pt·M_yt))",
        ),
        assumptions=(
            "The bridge is straight. Girders that are kinked or curved in plan are not covered.",
            "The tension flange is held by the deck.",
            "The section is constant over the unbraced length.",
            "The moment M_1 is that of the brace with the smaller moment, or 2·M_mid − M_2 when the moment curve bulges between the braces.",
        ),
        limitations=(
            "Webs with 2·D_c/t_w above λ_rw, slender flanges and yield strengths above 485 MPa are refused.",
            "The plastic and the yield moments must be worked out first, with the deck reinforcement.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "two_span",
                "7.4.1 to 7.4.4 (Appendix A6)",
                "The example prints R_pc = 1.113 with 47.82 where its own limit is 63.5.",
            ),
            fhwa(
                "wide_flange", "8.2.1 (Appendix A6)", "The example uses 0.1 in place of 0.09 in the compact web limit."
            ),
            fhwa("behavior", "5.3.5 (equations 5.3.5-1 to 5.3.5-27) and Table 5"),
        ),
        related=(
            "mechanical/G-7184",
            "mechanical/G-7192",
            "mechanical/G-7188",
        ),
        formula=_formula,
    )
)
