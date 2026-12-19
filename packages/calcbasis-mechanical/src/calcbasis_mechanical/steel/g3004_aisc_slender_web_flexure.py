"""mechanical/G-3004 — I-shaped members with slender webs (plate girders), AISC 360 section F5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from .g3003_aisc_noncompact_web_flexure import (
    OUTPUTS,
    common_inputs,
    finish,
    flange_limits,
    kc_factor,
    rt_rect,
    web_ratio_aw,
)

CALC_ID = "mechanical/G-3004"

AISC_F5 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F5, and table B4.1b",
    publisher="AISC",
    license_status="method_cited",
    section="F5, equations F5-1 to F5-10; table B4.1b cases 10, 11 and 15 with notes [a] and [b]",
    note="M_n is the lowest of R_pg·F_y·S_xc, R_pg·F_cr·S_xc for lateral-torsional buckling (F_cr = C_b·[F_y − "
    "0.3F_y·(L_b − L_p)/(L_r − L_p)] ≤ F_y for L_p < L_b ≤ L_r, C_b·π²E/(L_b/r_t)² ≤ F_y above, L_p = "
    "1.1·r_t·√(E/F_y), L_r = π·r_t·√(E/(0.7F_y))), R_pg·F_cr·S_xc for compression flange local buckling "
    "(F5-8, F5-9) and F_y·S_xt when S_xt < S_xc. R_pg = 1 − a_w/(1200 + 300a_w)·(h_c/t_w − 5.7·√(E/F_y)) ≤ 1.0, "
    "a_w from F4-12 not exceeding 10. For slender-web members F_L = 0.7F_y in the built-up flange limit "
    "0.95·√(k_c·E/F_L). φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)


def bending_reduction(aw, hc_tw, e, fy):
    return min(1.0 - aw / (1200.0 + 300.0 * aw) * (hc_tw - 5.7 * math.sqrt(e / fy)), 1.0)


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    sxc, sxt, tw = v["compression_modulus"], v["tension_modulus"], v["web_thickness"]
    hc, bfc, tfc = v["web_compression_depth"], v["compression_flange_width"], v["compression_flange_thickness"]
    root = math.sqrt(e / fy)
    aw = web_ratio_aw(hc, tw, bfc, tfc)
    if aw > 10.0:
        raise CalcError(
            "out_of_scope",
            f"a_w = h_c·t_w/(b_fc·t_fc) = {aw:.2f} exceeds 10, the limit of section F5.",
            hint="Enlarge the compression flange or thicken it.",
        )
    lam_w = hc / tw
    if lam_w <= 5.70 * root:
        ctx.warn(
            "web_not_slender",
            "h_c/t_w ≤ 5.70·√(E/F_y): the web is not slender. Section F5 is conservative here; F4 or F2 applies.",
        )
    rpg = bending_reduction(aw, lam_w, e, fy)
    rt = v["effective_radius"] if v["effective_radius"] is not None else rt_rect(bfc, aw)
    lb, cb = v["unbraced_length"], v["cb"]
    lp = 1.1 * rt * root
    lr = math.pi * rt * math.sqrt(e / (0.7 * fy))
    out = {
        "yield_moment": rpg * fy * sxc / 1e6,
        "rpg": rpg,
        "aw": aw,
        "rt": rt,
        "lp": lp,
        "lr": lr,
        "fl_stress": 0.7 * fy,
        "web_slenderness": lam_w,
        "lambda_rw": 5.70 * root,
    }
    if lb > lp:
        if lb <= lr:
            fcr = cb * (fy - 0.3 * fy * (lb - lp) / (lr - lp))
        else:
            fcr = cb * math.pi**2 * e / (lb / rt) ** 2
        out["ltb_moment"] = rpg * min(fcr, fy) * sxc / 1e6
    kc = kc_factor(v["web_depth"], tw)
    lam_f = bfc / (2.0 * tfc)
    lam_pf, lam_rf = flange_limits(v["flange_type"], e, fy, kc, 0.7 * fy)
    out.update({"flange_slenderness": lam_f, "lambda_pf": lam_pf, "lambda_rf": lam_rf, "kc": kc})
    if lam_f > lam_pf:
        if lam_f <= lam_rf:
            fcr = fy - 0.3 * fy * (lam_f - lam_pf) / (lam_rf - lam_pf)
        else:
            fcr = 0.9 * e * kc / lam_f**2
        out["flb_moment"] = rpg * fcr * sxc / 1e6
    if sxt < sxc:
        out["tfy_moment"] = fy * sxt / 1e6
    mn = min(out[k] for k in ("yield_moment", "ltb_moment", "flb_moment", "tfy_moment") if k in out)
    return finish(out, v, ctx, mn)


register(
    Calculation(
        id=CALC_ID,
        name="Flexure of I-shaped members with slender webs, plate girders (AISC 360 F5)",
        version="1.0.0",
        summary=(
            "Major-axis flexural strength of doubly and singly symmetric I-shaped members with slender webs, "
            "such as plate girders, by AISC 360 section F5: the lowest of compression flange yielding, "
            "lateral-torsional buckling, compression flange local buckling and tension flange yielding, with "
            "the bending strength reduction factor R_pg for web bend-buckling. φ_b = 0.90, Ω_b = 1.67."
        ),
        keywords=(
            "AISC 360 F5",
            "slender web plate girder flexure",
            "bending strength reduction factor Rpg",
            "welded plate girder moment capacity",
            "aw 10",
            "LRFD",
            "ASD",
            "美标",
            "板梁受弯",
            "薄柔腹板",
            "细长腹板",
            "受弯承载力折减系数",
        ),
        inputs=common_inputs(),
        outputs=(
            *OUTPUTS[:8],
            Output("rpg", "R_pg.", "1", "R_pg", intermediate=True),
            Output("aw", "a_w.", "1", "a_w", intermediate=True),
            *OUTPUTS[8:],
        ),
        formulas=(
            "M_n = min(R_pg·F_y·S_xc, R_pg·F_cr·S_xc, F_y·S_xt)",
            "F_cr is the lower of the LTB and FLB values",
            "R_pg = 1 − a_w/(1200 + 300a_w)·(h_c/t_w − 5.7·√(E/F_y)) ≤ 1.0",
            "a_w = h_c·t_w/(b_fc·t_fc) ≤ 10",
            "L_p < L_b ≤ L_r: F_cr = C_b·[F_y − 0.3F_y·(L_b − L_p)/(L_r − L_p)]",
            "L_b > L_r: F_cr = C_b·π²·E/(L_b/r_t)², both ≤ F_y",
            "L_p = 1.1·r_t·√(E/F_y), L_r = π·r_t·√(E/(0.7F_y))",
            "r_t = b_fc/√(12·(1 + a_w/6))",
            "FLB noncompact: F_cr = F_y − 0.3F_y·(λ − λ_pf)/(λ_rf − λ_pf)",
            "FLB slender: F_cr = 0.9·E·k_c/(b_f/(2t_f))²",
            "k_c = 4/√(h/t_w), 0.35 ≤ k_c ≤ 0.76",
            "M_c = 0.90·M_n (LRFD) or M_n/1.67 (ASD)",
        ),
        assumptions=(
            "Bending about the major axis; the web is attached at mid-width of the flanges.",
            "Section properties are entered by the user (G-1206 computes them for plate sections).",
        ),
        limitations=(
            "Sections with a_w > 10 are refused.",
            "Shear, including tension field action, is in G-3401 and G-3402; stiffeners in G-5304.",
        ),
        sources=(AISC_F5,),
        related=("mechanical/G-3003", "mechanical/G-3401", "mechanical/G-5304", "mechanical/G-3013"),
        formula=_formula,
    )
)
