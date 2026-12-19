"""mechanical/G-3106 — equivalent compression flange method for beams with restraints, EN 1993-1-1 6.3.2.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2202_en_flexural_buckling import IMPERFECTION, reduction_factor

CALC_ID = "mechanical/G-3106"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_6324 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1, 6.3.2.4 (Simplified assessment "
    "methods for beams with restraints in buildings)",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.2.4(1)B to (3)B, equations 6.59 and 6.60, Table 6.6",
    note="Not susceptible to lateral-torsional buckling when λ̄_f = k_c·L_c/(i_f,z·λ1) ≤ λ̄_c0·M_c,Rd/M_y,Ed, with "
    "M_c,Rd = W_y·f_y/γ_M1, λ1 = π√(E/f_y) = 93.9ε, i_f,z the radius of gyration of the compression flange plus 1/3 "
    "of the compressed web area about the minor axis, k_c from Table 6.6 (1/(1.33 − 0.33ψ) for a linear moment). "
    "λ̄_c0 = λ̄_LT,0 + 0.1 recommended (NOTE 2B). Otherwise M_b,Rd = k_fl·χ·M_c,Rd ≤ M_c,Rd, χ from curve d for welded "
    "sections with h/t_f ≤ 44ε and curve c for all others, k_fl = 1.10 recommended (NOTE B). Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; "
    "clause numbers differ in the 2022 edition.",
)


def flange_radius(bf: float, tf: float, hwc: float, tw: float) -> float:
    """i_f,z of the compression flange plus a third of the compressed web, about the web axis (mm)."""
    aw = hwc * tw / 3.0
    inertia = tf * bf**3 / 12.0 + aw * tw**2 / 12.0
    return math.sqrt(inertia / (bf * tf + aw))


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    eps = math.sqrt(235.0 / fy)
    if v["flange_radius"] is not None:
        i_fz = v["flange_radius"]
    else:
        need = [n for n in ("flange_width", "web_compressed_depth", "web_thickness") if v[n] is None]
        if need:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give flange_radius, or {', '.join(need)} with the flange dimensions. No result is "
                "returned.",
                hint="i_f,z uses the compression flange plus 1/3 of the compressed part of the web.",
            )
        i_fz = flange_radius(v["flange_width"], v["flange_thickness"], v["web_compressed_depth"], v["web_thickness"])
    kc = v["kc"]
    if v["moment_ratio"] is not None:
        kc = 1.0 / (1.33 - 0.33 * v["moment_ratio"])
    lam1 = math.pi * math.sqrt(e / fy)
    lam_f = kc * v["restraint_spacing"] * 1000.0 / (i_fz * lam1)
    mc = v["section_modulus"] * fy / v["gamma_m1"] / 1.0e6
    limit = v["limit_slenderness"] * mc / v["design_moment"]
    out = {
        "flange_slenderness": lam_f,
        "slenderness_limit": limit,
        "moment_resistance": mc,
        "flange_radius_used": i_fz,
        "kc_used": kc,
        "lambda_1": lam1,
    }
    if lam_f <= limit * (1 + 1e-12):
        out["buckling_moment"] = mc
        out["utilization"] = v["design_moment"] / mc
        return out
    welded = v["fabrication"] == "welded"
    curve = "d" if welded and v["depth"] / v["flange_thickness"] <= 44.0 * eps else "c"
    if welded and curve == "c":
        ctx.warn("curve_c_used", "Welded section with h/t_f > 44ε: curve c is used.")
    _, chi = reduction_factor(lam_f, IMPERFECTION[curve])
    mb = min(v["modification_factor"] * chi * mc, mc)
    out.update({"reduction_factor": chi, "buckling_moment": mb, "utilization": v["design_moment"] / mb})
    out["curve_alpha"] = IMPERFECTION[curve]
    ctx.warn(
        "ltb_check_needed",
        f"λ̄_f = {lam_f:.3f} exceeds the limit {limit:.3f}: the flange method gives M_b,Rd = k_fl·χ·M_c,Rd "
        f"(curve {curve}).",
    )
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("moment_exceeded", f"M_y,Ed exceeds M_b,Rd = {mb:.1f} kN·m.")
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent compression flange method for restrained beams (EN 1993-1-1 6.3.2.4)",
        version="1.0.0",
        summary=(
            "Simplified lateral-torsional buckling check of a beam whose compression flange is restrained at "
            "intervals L_c, by EN 1993-1-1 6.3.2.4: the slenderness of the equivalent compression flange (flange "
            "plus a third of the compressed web) against λ̄_c0·M_c,Rd/M_y,Ed, and, if it is exceeded, the buckling "
            "moment k_fl·χ·M_c,Rd with curve c or d."
        ),
        keywords=(
            "EN 1993-1-1 6.3.2.4",
            "equivalent compression flange",
            "restrained beam lateral torsional buckling",
            "lambda f",
            "kfl 1.10",
            "kc Table 6.6",
            "欧标",
            "等效受压翼缘",
            "侧向约束梁",
            "梁整体稳定简化",
            "侧扭屈曲简化验算",
        ),
        inputs=(
            _p("design_moment", "Largest design moment M_y,Ed within the restraint spacing.", "kN*m", "M_y,Ed", **_POS),
            _p(
                "restraint_spacing",
                "Distance L_c between lateral restraints of the compression flange.",
                "m",
                "L_c",
                **_POS,
            ),
            _p(
                "section_modulus",
                "W_y for the compression flange (W_pl, W_el or W_eff by class).",
                "mm**3",
                "W_y",
                **_POS,
            ),
            _p("yield_strength", "Yield strength f_y.", "MPa", "f_y", **_POS),
            _p("flange_thickness", "Compression flange thickness t_f.", "mm", "t_f", **_POS),
            _p("depth", "Overall depth h (for the curve choice).", "mm", "h", **_POS),
            Param("fabrication", "rolled or welded.", kind="choice", choices=("rolled", "welded")),
            _p(
                "flange_radius",
                "i_f,z if known; otherwise give the flange and web dimensions.",
                "mm",
                "i_f,z",
                required=False,
                **_POS,
            ),
            _p("flange_width", "Compression flange width b_f.", "mm", "b_f", required=False, **_POS),
            _p(
                "web_compressed_depth", "Depth of the compressed part of the web.", "mm", "h_wc", required=False, **_POS
            ),
            _p("web_thickness", "Web thickness t_w.", "mm", "t_w", required=False, **_POS),
            Param(
                "kc",
                "Correction factor k_c of Table 6.6 (0.94, 0.90, 0.91, 0.86, 0.77 or 0.82 for the curved and "
                "triangular shapes).",
                unit="1",
                symbol="k_c",
                default=1.0,
                default_reason="uniform moment, the safe value",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "moment_ratio",
                "ψ of a linear moment between restraints, −1 to 1; when given, k_c = 1/(1.33 − 0.33ψ).",
                unit="1",
                symbol="ψ",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "limit_slenderness",
                "λ̄_c0.",
                unit="1",
                symbol="λ̄_c0",
                default=0.5,
                default_reason="λ̄_LT,0 + 0.1 with the 0.4 recommended in 6.3.2.3 (NOTE 2B)",
                **_POS,
            ),
            Param(
                "modification_factor",
                "k_fl.",
                unit="1",
                symbol="k_fl",
                default=1.10,
                default_reason="value recommended in NOTE B to 6.3.2.4(2)B",
                **_POS,
            ),
            Param(
                "gamma_m1", "γ_M1.", unit="1", symbol="γ_M1", default=1.0, default_reason="recommended value", **_POS
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="design value for steel in EN 1993-1-1 clause 3.2.6",
                **_POS,
            ),
        ),
        outputs=(
            Output("flange_slenderness", "λ̄_f of the equivalent compression flange (6.59).", "1", "λ̄_f"),
            Output("slenderness_limit", "λ̄_c0·M_c,Rd/M_y,Ed.", "1"),
            Output(
                "buckling_moment", "M_c,Rd when within the limit, else k_fl·χ·M_c,Rd ≤ M_c,Rd (6.60).", "kN*m", "M_b,Rd"
            ),
            Output("utilization", "M_y,Ed/M_b,Rd.", "1"),
            Output("moment_resistance", "M_c,Rd = W_y·f_y/γ_M1.", "kN*m", "M_c,Rd"),
            Output("reduction_factor", "χ of the equivalent flange, when needed.", "1", "χ"),
            Output("flange_radius_used", "i_f,z.", "mm", "i_f,z", intermediate=True),
            Output("kc_used", "k_c.", "1", "k_c", intermediate=True),
            Output("lambda_1", "λ1 = π√(E/f_y).", "1", "λ_1", intermediate=True),
            Output("curve_alpha", "Imperfection factor of curve c (0.49) or d (0.76).", "1", "α", intermediate=True),
        ),
        formulas=(
            "λ̄_f = k_c·L_c/(i_f,z·λ1) ≤ λ̄_c0·M_c,Rd/M_y,Ed,   M_c,Rd = W_y·f_y/γ_M1",
            "λ1 = π√(E/f_y) = 93.9ε;   linear moment: k_c = 1/(1.33 − 0.33ψ)",
            "otherwise: M_b,Rd = k_fl·χ·M_c,Rd ≤ M_c,Rd,   χ from curve d (welded, h/t_f ≤ 44ε) or c",
            "i_f,z = √(I_f,z/(A_f + A_w,c/3))",
        ),
        assumptions=(
            "i_f,z from dimensions: I = t_f·b_f³/12 + (A_w,c/3)·t_w²/12 about the web axis, A_w,c = h_wc·t_w.",
            "Classes 1 to 3; for class 4 sections NOTE 1B gives i_f,z from effective areas, not done here.",
        ),
        limitations=(
            "Clause marked B: for buildings. Recommended λ̄_c0 and k_fl may be changed by the national annex.",
            "Follows EN 1993-1-1:2005; clause numbers differ in the 2022 edition.",
        ),
        sources=(EN_6324,),
        related=("mechanical/G-3104", "mechanical/G-3105", "mechanical/G-3107", "mechanical/G-2202"),
        formula=_formula,
    )
)
