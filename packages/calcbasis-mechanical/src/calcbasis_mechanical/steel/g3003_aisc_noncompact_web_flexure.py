"""mechanical/G-3003 — I-shaped members with compact or noncompact webs, AISC 360 section F4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3003"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F4, and table B4.1b",
    publisher="AISC",
    license_status="method_cited",
    section="F4, equations F4-1 to F4-17; table B4.1b cases 10, 11, 15 and 16 with notes [a] and [b]",
    note="M_n is the lowest of compression flange yielding R_pc·M_yc, lateral-torsional buckling (F4-2, F4-3 with "
    "F_cr from F4-5, L_p = 1.1·r_t·√(E/F_y), L_r from F4-8, J = 0 when I_yc/I_y ≤ 0.23), compression flange "
    "local buckling (F4-13, F4-14) and tension flange yielding R_pt·M_yt when S_xt < S_xc. F_L = 0.7F_y when "
    "S_xt/S_xc ≥ 0.7, otherwise F_y·S_xt/S_xc ≥ 0.5F_y. R_pc and R_pt from F4-9 and F4-16, or 1.0 when "
    "I_yc/I_y ≤ 0.23; M_p = F_y·Z_x ≤ 1.6F_y·S_x. r_t from F4-11 with a_w = h_c·t_w/(b_fc·t_fc). Web limits: "
    "3.76 and 5.70·√(E/F_y) for doubly symmetric sections; for singly symmetric sections λ_p = (h_c/h_p)·"
    "√(E/F_y)/(0.54M_p/M_y − 0.09)² ≤ λ_r. Flange limits 0.38·√(E/F_y) and 1.0·√(E/F_y) (rolled) or "
    "0.95·√(k_c·E/F_L) (built-up), k_c = 4/√(h/t_w) within 0.35 to 0.76. φ_b = 0.90, Ω_b = 1.67. "
    "Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)

SHAPED = Param(
    "symmetry",
    "doubly: doubly symmetric section (web limits 3.76 and 5.70·√(E/F_y)). singly: singly symmetric section "
    "(web λ_p from h_c/h_p and M_p/M_y).",
    kind="choice",
    choices=("doubly", "singly"),
)
FLANGE = Param(
    "flange_type",
    "rolled: flange of a rolled shape (λ_r = 1.0·√(E/F_y)). built_up: flange of a built-up section "
    "(λ_r = 0.95·√(k_c·E/F_L)).",
    kind="choice",
    choices=("rolled", "built_up"),
)


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **{**_POS, **k})


def common_inputs():
    """Inputs shared by F4 and F5."""
    return (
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
        _p("compression_modulus", "Elastic section modulus referred to the compression flange.", "mm**3", "S_xc"),
        _p("tension_modulus", "Elastic section modulus referred to the tension flange.", "mm**3", "S_xt"),
        _p("compression_flange_width", "Width of the compression flange.", "mm", "b_fc"),
        _p("compression_flange_thickness", "Thickness of the compression flange.", "mm", "t_fc"),
        _p("web_thickness", "Web thickness.", "mm", "t_w"),
        _p(
            "web_compression_depth",
            "h_c: twice the distance from the centroid to the inside face of the compression flange (less the "
            "fillet for rolled shapes; to the weld or fastener line for built-up sections).",
            "mm",
            "h_c",
        ),
        _p(
            "web_depth",
            "h: clear web depth as defined in section B4.1b (used for k_c of built-up flanges).",
            "mm",
            "h",
        ),
        _p("unbraced_length", "Laterally unbraced length of the compression flange.", "mm", "L_b"),
        Param(
            "cb",
            "Lateral-torsional buckling modification factor (G-3013).",
            symbol="C_b",
            default=1.0,
            default_reason="uniform moment, the conservative value",
            hard_min=1.0,
            hard_max=3.0,
        ),
        FLANGE,
        Param(
            "design_basis",
            "LRFD: φ_b·M_n. ASD: M_n/Ω_b. No default: it must match the loads.",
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
            "effective_radius",
            "r_t, when the compression flange is not a plain rectangle (channel cap or cover plate). Optional; "
            "otherwise F4-11 is used.",
            unit="mm",
            symbol="r_t",
            required=False,
            **_POS,
        ),
        Param(
            "required_moment",
            "Required flexural strength on the same basis. Optional.",
            unit="kN*m",
            symbol="M_r",
            required=False,
            **_POS,
        ),
    )


def kc_factor(h, tw):
    return min(0.76, max(0.35, 4.0 / math.sqrt(h / tw)))


def web_ratio_aw(hc, tw, bfc, tfc):
    return hc * tw / (bfc * tfc)


def rt_rect(bfc, aw):
    return bfc / math.sqrt(12.0 * (1.0 + aw / 6.0))


def flange_limits(flange_type, e, fy, kc, fl):
    root = math.sqrt(e / fy)
    lam_r = 1.0 * root if flange_type == "rolled" else 0.95 * math.sqrt(kc * e / fl)
    return 0.38 * root, lam_r


def finish(out, v, ctx, mn_nmm):
    """Convert, apply φ or Ω, utilization and governing limit state."""
    states = {k: out[k] for k in ("yield_moment", "ltb_moment", "flb_moment", "tfy_moment") if k in out}
    gov = min(states, key=states.get)
    out["nominal_moment"] = mn_nmm
    out["governing"] = float(("yield_moment", "ltb_moment", "flb_moment", "tfy_moment").index(gov) + 1)
    out["available_moment"] = 0.90 * mn_nmm if v["design_basis"] == "LRFD" else mn_nmm / 1.67
    if v["required_moment"] is not None:
        out["utilization"] = v["required_moment"] / out["available_moment"]
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn("strength_exceeded", f"The required moment is {out['utilization']:.2f} times the strength.")
    return out


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    sxc, sxt, tw = v["compression_modulus"], v["tension_modulus"], v["web_thickness"]
    hc, bfc, tfc = v["web_compression_depth"], v["compression_flange_width"], v["compression_flange_thickness"]
    root = math.sqrt(e / fy)
    mp = min(fy * v["plastic_modulus"], 1.6 * fy * min(sxc, sxt))
    my = fy * min(sxc, sxt)
    lam_rw = 5.70 * root
    if v["symmetry"] == "doubly":
        lam_pw = 3.76 * root
    else:
        if v["web_plastic_depth"] is None:
            raise CalcError(
                "invalid_value",
                "A singly symmetric section needs h_p for the compact web limit.",
                hint="Enter web_plastic_depth: twice the distance from the plastic neutral axis to the compression "
                "flange (as h_c is to the centroid).",
            )
        lam_pw = min((hc / v["web_plastic_depth"]) * root / (0.54 * mp / my - 0.09) ** 2, lam_rw)
    lam_w = hc / tw
    if lam_w > lam_rw:
        raise CalcError(
            "out_of_scope",
            f"h_c/t_w = {lam_w:.1f} exceeds λ_rw = {lam_rw:.1f}: the web is slender and section F5 applies.",
            hint="Use G-3004 (AISC 360 F5) for slender webs.",
        )
    myc, myt = fy * sxc, fy * sxt
    ratio_y = v["flange_inertia"] / v["minor_inertia"]
    if ratio_y > 1.0:
        raise CalcError(
            "invalid_value",
            "I_yc cannot exceed I_y.",
            hint="I_yc is the compression flange alone about the y-axis; I_y is the whole section.",
        )

    def rp(myield):
        if ratio_y <= 0.23:
            return 1.0
        if lam_w <= lam_pw:
            return mp / myield
        return min(mp / myield - (mp / myield - 1.0) * (lam_w - lam_pw) / (lam_rw - lam_pw), mp / myield)

    rpc = rp(myc)
    fl = 0.7 * fy if sxt / sxc >= 0.7 else max(fy * sxt / sxc, 0.5 * fy)
    aw = web_ratio_aw(hc, tw, bfc, tfc)
    rt = v["effective_radius"] if v["effective_radius"] is not None else rt_rect(bfc, aw)
    j = 0.0 if ratio_y <= 0.23 else v["torsion_constant"]
    ho = v["flange_centroid_distance"]
    lb, cb = v["unbraced_length"], v["cb"]
    lp = 1.1 * rt * root
    jt = j / (sxc * ho)
    lr = 1.95 * rt * e / fl * math.sqrt(jt + math.sqrt(jt**2 + 6.76 * (fl / e) ** 2))
    out = {
        "yield_moment": rpc * myc / 1e6,
        "rpc": rpc,
        "fl_stress": fl,
        "rt": rt,
        "lp": lp,
        "lr": lr,
        "web_slenderness": lam_w,
        "lambda_pw": lam_pw,
        "lambda_rw": lam_rw,
    }
    if lb > lp:
        if lb <= lr:
            m = cb * (rpc * myc - (rpc * myc - fl * sxc) * (lb - lp) / (lr - lp))
        else:
            fcr = cb * math.pi**2 * e / (lb / rt) ** 2 * math.sqrt(1.0 + 0.078 * jt * (lb / rt) ** 2)
            m = fcr * sxc
        out["ltb_moment"] = min(m, rpc * myc) / 1e6
    kc = kc_factor(v["web_depth"], tw)
    lam_f = bfc / (2.0 * tfc)
    lam_pf, lam_rf = flange_limits(v["flange_type"], e, fy, kc, fl)
    out.update({"flange_slenderness": lam_f, "lambda_pf": lam_pf, "lambda_rf": lam_rf, "kc": kc})
    if lam_f > lam_pf:
        if lam_f <= lam_rf:
            m = rpc * myc - (rpc * myc - fl * sxc) * (lam_f - lam_pf) / (lam_rf - lam_pf)
        else:
            m = 0.9 * e * kc * sxc / lam_f**2
        out["flb_moment"] = m / 1e6
    if sxt < sxc:
        out["rpt"] = rp(myt)
        out["tfy_moment"] = out["rpt"] * myt / 1e6
    mn = min(out[k] for k in ("yield_moment", "ltb_moment", "flb_moment", "tfy_moment") if k in out)
    return finish(out, v, ctx, mn)


OUTPUTS = (
    Output("available_moment", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
    Output("nominal_moment", "Nominal flexural strength, the lowest limit state.", "kN*m", "M_n"),
    Output("utilization", "M_r/M_c, when the required moment is given.", "1"),
    Output(
        "governing",
        "Governing limit state: 1 compression flange yielding, 2 lateral-torsional buckling, 3 flange local "
        "buckling, 4 tension flange yielding.",
        "1",
    ),
    Output("yield_moment", "Compression flange yielding.", "kN*m", intermediate=True),
    Output("ltb_moment", "Lateral-torsional buckling, when L_b > L_p.", "kN*m", intermediate=True),
    Output(
        "flb_moment", "Compression flange local buckling, when the flange is not compact.", "kN*m", intermediate=True
    ),
    Output("tfy_moment", "Tension flange yielding, when S_xt < S_xc.", "kN*m", intermediate=True),
    Output("rt", "Effective radius of gyration r_t.", "mm", "r_t", intermediate=True),
    Output("lp", "L_p.", "mm", "L_p", intermediate=True),
    Output("lr", "L_r.", "mm", "L_r", intermediate=True),
    Output("fl_stress", "F_L.", "MPa", "F_L", intermediate=True),
    Output("web_slenderness", "h_c/t_w.", "1", "h_c/t_w", intermediate=True),
    Output("lambda_rw", "λ_rw.", "1", "λ_rw", intermediate=True),
    Output("flange_slenderness", "b_fc/(2t_fc).", "1", "λ_f", intermediate=True),
    Output("lambda_pf", "λ_pf.", "1", "λ_pf", intermediate=True),
    Output("lambda_rf", "λ_rf.", "1", "λ_rf", intermediate=True),
    Output("kc", "k_c.", "1", "k_c", intermediate=True),
)

register(
    Calculation(
        id=CALC_ID,
        name="Flexure of I-shaped members with compact or noncompact webs (AISC 360 F4)",
        version="1.0.0",
        summary=(
            "Major-axis flexural strength of doubly symmetric I-shaped members with noncompact webs and singly "
            "symmetric I-shaped members with compact or noncompact webs, by AISC 360 section F4: the lowest of "
            "compression flange yielding, lateral-torsional buckling, compression flange local buckling and "
            "tension flange yielding, with the web plastification factors R_pc and R_pt. φ_b = 0.90, "
            "Ω_b = 1.67."
        ),
        keywords=(
            "AISC 360 F4",
            "noncompact web I-beam flexure",
            "singly symmetric I-shaped beam",
            "web plastification factor Rpc Rpt",
            "built-up girder bending strength",
            "lateral-torsional buckling rt",
            "LRFD",
            "ASD",
            "美标",
            "非厚实腹板",
            "单轴对称工字形梁",
            "受弯承载力",
            "腹板塑性发展系数",
        ),
        inputs=(
            *common_inputs(),
            SHAPED,
            _p("plastic_modulus", "Plastic section modulus about the major axis.", "mm**3", "Z_x"),
            _p("minor_inertia", "Moment of inertia of the whole section about the y-axis.", "mm**4", "I_y"),
            _p("flange_inertia", "Moment of inertia of the compression flange about the y-axis.", "mm**4", "I_yc"),
            Param(
                "torsion_constant",
                "Torsional constant J (taken as 0 when I_yc/I_y ≤ 0.23).",
                unit="mm**4",
                symbol="J",
                hard_min=0.0,
            ),
            _p("flange_centroid_distance", "Distance between the flange centroids.", "mm", "h_o"),
            Param(
                "web_plastic_depth",
                "h_p: twice the distance from the plastic neutral axis to the inside face of the compression "
                "flange. Needed for singly symmetric sections.",
                unit="mm",
                symbol="h_p",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            *OUTPUTS[:8],
            Output("rpc", "R_pc.", "1", "R_pc", intermediate=True),
            Output("rpt", "R_pt, when S_xt < S_xc.", "1", "R_pt", intermediate=True),
            *OUTPUTS[8:12],
            Output("lambda_pw", "λ_pw.", "1", "λ_pw", intermediate=True),
            *OUTPUTS[12:],
        ),
        formulas=(
            "M_n = min(R_pc·M_yc, M_LTB, M_FLB, R_pt·M_yt)",
            "M_yc = F_y·S_xc, M_yt = F_y·S_xt",
            "L_p < L_b ≤ L_r: M_n = C_b·[R_pc·M_yc − (R_pc·M_yc − F_L·S_xc)·r_L]",
            "r_L = (L_b − L_p)/(L_r − L_p), and M_n ≤ R_pc·M_yc",
            "LTB: L_b > L_r: F_cr·S_xc ≤ R_pc·M_yc",
            "F_cr = C_b·π²·E/(L_b/r_t)²·√(1 + 0.078·J/(S_xc·h_o)·(L_b/r_t)²)",
            "L_p = 1.1·r_t·√(E/F_y)",
            "L_r = 1.95·r_t·(E/F_L)·√(j + √(j² + 6.76·(F_L/E)²))",
            "j = J/(S_xc·h_o)",
            "F_L = 0.7F_y (S_xt/S_xc ≥ 0.7), else F_y·S_xt/S_xc ≥ 0.5F_y",
            "R_pc = M_p/M_yc − (M_p/M_yc − 1)·(λ − λ_pw)/(λ_rw − λ_pw) ≤ M_p/M_yc",
            "R_pc = 1.0 when I_yc/I_y ≤ 0.23",
            "r_t = b_fc/√(12·(1 + a_w/6)), a_w = h_c·t_w/(b_fc·t_fc)",
            "FLB noncompact: R_pc·M_yc − (R_pc·M_yc − F_L·S_xc)·r_f",
            "r_f = (λ − λ_pf)/(λ_rf − λ_pf)",
            "FLB slender: 0.9·E·k_c·S_xc/λ², k_c = 4/√(h/t_w), 0.35 ≤ k_c ≤ 0.76",
            "M_c = 0.90·M_n (LRFD) or M_n/1.67 (ASD)",
        ),
        assumptions=(
            "Bending about the major axis; the web is attached at mid-width of the flanges.",
            "Section properties are entered by the user (G-1206 and G-1208 compute them for plate sections).",
            "M_y for the singly symmetric web limit and S_x in M_p ≤ 1.6F_y·S_x are taken with the smaller of "
            "S_xc and S_xt.",
        ),
        limitations=(
            "Slender webs are refused; use G-3004 (section F5).",
            "Compact-web doubly symmetric sections are covered by G-3001 and G-3002 (section F2, F3).",
            "Holes in the tension flange (section F13) are not considered; see G-3012.",
        ),
        sources=(AISC_F4,),
        related=("mechanical/G-3001", "mechanical/G-3004", "mechanical/G-1402", "mechanical/G-3013"),
        formula=_formula,
    )
)
