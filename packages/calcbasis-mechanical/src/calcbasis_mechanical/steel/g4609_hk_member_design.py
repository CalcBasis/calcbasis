"""mechanical/G-4609 — member buckling strengths to the Hong Kong Code of Practice for the Structural Use of Steel 2011."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4609"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Appendix 8.4: Robertson constant α of each strut curve.
ROBERTSON = {"a0": 1.8, "a": 2.0, "b": 3.5, "c": 5.5, "d": 8.0}
ALPHA_LT = 7.0  # (A8.11)
WELDED_REDUCTION = 20.0  # 8.7.6, MPa

HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011, Buildings Department, Hong Kong",
    license_status="method_cited",
    note="8.7.5 Pc = Ag·pc; 8.7.6 strut curves a0 to d, py reduced by 20 N/mm² for welded I, H or box sections; "
    "appendix 8.4 (A8.30) to (A8.35): (pE − pc)(py − pc) = η·pE·pc, pE = π²E/λ², φ = (py + (η + 1)pE)/2, "
    "η = α(λ − λ0)/1000 ≥ 0, λ0 = 0.2√(π²E/py), α = 1.8, 2.0, 3.5, 5.5, 8.0. 8.3.5.2 mLT·Mx ≤ Mb, Mb = pb·Sx "
    "(class 1 and 2) or pb·Zx (class 3); 8.3.5.3 λLT = u·v·λ·√βw, v = 1/(1 + 0.05(λ/x)²)^0.25, u = 0.9 rolled or 1.0 "
    "welded and x = D/T conservatively; table 8.4b mLT = 0.2 + (0.15M2 + 0.5M3 + 0.15M4)/Mmax ≥ 0.44; appendix "
    "8.1 (A8.1) to (A8.11): ηLT = αLT(λLT − λL0)/1000 for rolled sections, piecewise (A8.6) to (A8.9) for welded "
    "sections, λL0 = 0.4√(π²E/py), αLT = 7.0. Appendix 8.3 (A8.21) to (A8.29): shear buckling strength qw of webs, "
    "pv = 0.6pyw, λw = √(pv/qe). 8.9.1 (8.78) and 8.9.2 (8.79) to (8.81) for compression with moments, Mcx = pyZx, Mcy = pyZy; table 8.9 end-moment m from 1.00 at β = 1 to 0.60 at β = 0 and 0.40 at β = −1 (linear in each half, read from the table and its 0.6 + 0.4β, 0.6 + 0.2β pattern; pages 154 to 156 checked as images). E = 205000 N/mm² (3.1.6). Read on the PDF published free by the Buildings "
    "Department; formula pages 170 to 173 checked as images.",
)


def _perry_root(py: float, pe: float, eta: float) -> float:
    phi = (py + (eta + 1.0) * pe) / 2.0
    return pe * py / (phi + math.sqrt(phi**2 - pe * py))


def _need(v, names, check):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"The {check} check needs {', '.join(missing)}.",
                        hint="Give the inputs named for this check.")  # fmt: skip


def _compression(v, ctx, out):
    _need(v, ("effective_length", "radius_of_gyration"), "compression")
    welded = v["fabrication"] == "welded"
    py = v["design_strength"] - (WELDED_REDUCTION if welded else 0.0)
    e = v["elastic_modulus"]
    lam = v["effective_length"] / v["radius_of_gyration"]
    lam0 = 0.2 * math.sqrt(math.pi**2 * e / py)
    eta = max(0.0, ROBERTSON[v["buckling_curve"]] * (lam - lam0) / 1000.0)
    pe = math.pi**2 * e / lam**2
    pc = _perry_root(py, pe, eta)
    out.update(design_strength_used=py, slenderness=lam, limit_slenderness=lam0, perry_factor=eta,
               euler_strength=pe, compressive_strength=pc)  # fmt: skip
    if v["area"] is not None:
        out["compression_resistance"] = v["area"] * pc / 1000.0
        if v["axial_force"] is not None:
            out["utilization"] = v["axial_force"] / out["compression_resistance"]
    if lam > 250:
        ctx.warn("slender_member", f"λ = {lam:.0f} is beyond the 250 covered by table 8.8.")


def _ltb(v, ctx, out):
    _need(v, ("effective_length", "radius_of_gyration"), "lateral-torsional buckling")
    welded = v["fabrication"] == "welded"
    py, e = v["design_strength"], v["elastic_modulus"]
    lam = v["effective_length"] / v["radius_of_gyration"]
    x = v["torsional_index"]
    if x is None:
        _need(v, ("depth", "flange_thickness"), "lateral-torsional buckling (x = D/T)")
        x = v["depth"] / v["flange_thickness"]
    u = v["buckling_parameter"] if v["buckling_parameter"] is not None else (1.0 if welded else 0.9)
    nu = 1.0 / (1.0 + 0.05 * (lam / x) ** 2) ** 0.25
    lam_lt = u * nu * lam * math.sqrt(v["beta_w"])
    lam_l0 = 0.4 * math.sqrt(math.pi**2 * e / py)
    if not welded:
        eta = max(0.0, ALPHA_LT * (lam_lt - lam_l0) / 1000.0)
    elif lam_lt <= lam_l0:
        eta = 0.0
    elif lam_lt <= 2 * lam_l0:
        eta = 2 * ALPHA_LT * (lam_lt - lam_l0) / 1000.0
    elif lam_lt <= 3 * lam_l0:
        eta = 2 * ALPHA_LT * lam_l0 / 1000.0
    else:
        eta = ALPHA_LT * (lam_lt - lam_l0) / 1000.0
    pe = math.pi**2 * e / lam_lt**2
    pb = _perry_root(py, pe, eta)
    out.update(slenderness=lam, torsional_index=x, slenderness_factor=nu, equivalent_slenderness=lam_lt,
               limit_slenderness=lam_l0, perry_factor=eta, euler_strength=pe, bending_strength=pb)  # fmt: skip
    m2, m3, m4, mmax = v["moment_quarter_1"], v["moment_mid"], v["moment_quarter_3"], v["moment_max"]
    m_lt = 1.0
    if mmax is not None and None not in (m2, m3, m4):
        m_lt = max(0.44, 0.2 + (0.15 * abs(m2) + 0.5 * abs(m3) + 0.15 * abs(m4)) / abs(mmax))
    out["moment_factor"] = m_lt
    if v["section_modulus"] is not None:
        mb = pb * v["section_modulus"] / 1e6
        out["moment_resistance"] = mb
        if mmax is not None:
            out["utilization"] = m_lt * abs(mmax) / mb


def _shear(v, ctx, out):
    _need(v, ("web_depth", "web_thickness"), "shear buckling")
    d, t = v["web_depth"], v["web_thickness"]
    a = v["stiffener_spacing"]
    ratio = a / d if a is not None else None
    slender = 1000.0 / (d / t)
    if ratio is not None and ratio <= 1.0:
        qe = (0.75 + 1.0 / ratio**2) * slender**2
    else:
        qe = (1.0 + (0.75 / ratio**2 if ratio is not None else 0.0)) * slender**2
    pv = 0.6 * v["design_strength"]
    lam_w = math.sqrt(pv / qe)
    if v["fabrication"] == "welded":
        if lam_w <= 0.8:
            qw = pv
        elif lam_w < 1.25:
            qw = (13.48 - 5.6 * lam_w) / 9.0 * pv
        else:
            qw = 0.9 * pv / lam_w
    else:
        qw = pv if lam_w <= 0.9 else 0.9 * pv / lam_w
    out.update(shear_strength=pv, elastic_shear_buckling=qe, web_slenderness=lam_w, shear_buckling_strength=qw,
               shear_resistance=d * t * qw / 1000.0)  # fmt: skip
    if v["shear_force"] is not None:
        out["utilization"] = v["shear_force"] / out["shear_resistance"]


def end_moment_factor(beta: float) -> float:
    """Table 8.9, segment with end moments only: m = 0.6 + 0.4β (β ≥ 0), 0.6 + 0.2β (β < 0)."""
    return 0.6 + (0.4 if beta >= 0 else 0.2) * beta


def _combined(v, ctx, out):
    _need(v, ("axial_force", "area", "modulus_x", "modulus_y", "resistance_sway", "resistance_nonsway",
              "resistance_y", "buckling_moment_resistance"), "combined")  # fmt: skip
    py = v["design_strength"]
    fc = v["axial_force"]
    mcx = py * v["modulus_x"] / 1e6
    mcy = py * v["modulus_y"] / 1e6
    mx1 = v["moment_x"] if v["moment_x"] is not None else 0.0
    my1 = v["moment_y"] if v["moment_y"] is not None else 0.0
    amp = v["amplification"]
    mx, my = amp * mx1, amp * my1
    m_x, m_y = end_moment_factor(v["beta_x"]), end_moment_factor(v["beta_y"])
    m_lt = v["m_lt"]
    section = fc * 1000.0 / (v["area"] * py) + mx / mcx + my / mcy
    eq79 = fc / v["resistance_sway"] + m_x * mx1 / mcx + m_y * my1 / mcy if v["frame"] == "sway" else None
    eq80 = fc / v["resistance_nonsway"] + m_x * mx / mcx + m_y * my / mcy
    eq81 = fc / v["resistance_y"] + m_lt * mx / v["buckling_moment_resistance"] + m_y * my1 / mcy
    checks = [section, eq80, eq81] + ([eq79] if eq79 is not None else [])
    out.update(moment_capacity_x=mcx, moment_capacity_y=mcy, moment_factor_x=m_x, moment_factor_y=m_y,
               section_ratio=section, sway_ratio=eq79, nonsway_ratio=eq80, lateral_torsional_ratio=eq81,
               utilization=max(checks))  # fmt: skip


def _formula(v, ctx):
    out = {k: None for k in OUTPUT_NAMES}
    checks = {"compression": _compression, "lateral_torsional": _ltb, "shear_buckling": _shear, "combined": _combined}
    checks[v["check"]](v, ctx, out)
    if out["utilization"] is not None and out["utilization"] > 1.0:
        ctx.warn("resistance_exceeded", f"Utilization {out['utilization']:.3f} is above 1.")
    return out


OUTPUTS = (
    Output("compressive_strength", "pc (A8.31).", "MPa", "p_c"),
    Output("bending_strength", "pb (A8.2).", "MPa", "p_b"),
    Output("shear_buckling_strength", "qw (A8.21) to (A8.25).", "MPa", "q_w"),
    Output("compression_resistance", "Pc = Ag·pc.", "kN", "P_c"),
    Output("moment_resistance", "Mb = pb·Sx.", "kN*m", "M_b"),
    Output("shear_resistance", "Vw = d·t·qw.", "kN", "V_w"),
    Output("utilization", "Design action over resistance (mLT·Mx/Mb for bending).", "", "U"),
    Output("section_ratio", "Fc/(Ag·py) + Mx/Mcx + My/Mcy (8.78).", "", "r_s"),
    Output("sway_ratio", "Fc/Pc + mx·M̄x/Mcx + my·M̄y/Mcy (8.79), sway frames.", "", "r_79"),
    Output("nonsway_ratio", "Fc/P̄c + mx·Mx/Mcx + my·My/Mcy (8.80).", "", "r_80"),
    Output("lateral_torsional_ratio", "Fc/Pcy + mLT·MLT/Mb + my·M̄y/Mcy (8.81).", "", "r_81"),
    Output("moment_capacity_x", "Mcx = py·Zx.", "kN*m", "M_cx", intermediate=True),
    Output("moment_capacity_y", "Mcy = py·Zy.", "kN*m", "M_cy", intermediate=True),
    Output("moment_factor_x", "mx from table 8.9.", "", "m_x", intermediate=True),
    Output("moment_factor_y", "my from table 8.9.", "", "m_y", intermediate=True),
    Output("design_strength_used", "py used (welded sections in compression: py − 20).", "MPa", "p_y'",
           intermediate=True),
    Output("slenderness", "λ = L_E/r.", "", "λ", intermediate=True),
    Output("limit_slenderness", "λ0 or λL0.", "", "λ_0", intermediate=True),
    Output("perry_factor", "η or ηLT.", "", "η", intermediate=True),
    Output("euler_strength", "pE.", "MPa", "p_E", intermediate=True),
    Output("torsional_index", "x.", "", "x", intermediate=True),
    Output("slenderness_factor", "v (8.27).", "", "v", intermediate=True),
    Output("equivalent_slenderness", "λLT (8.25).", "", "λ_LT", intermediate=True),
    Output("moment_factor", "mLT, table 8.4b or 1.0.", "", "m_LT", intermediate=True),
    Output("shear_strength", "pv = 0.6py.", "MPa", "p_v", intermediate=True),
    Output("elastic_shear_buckling", "qe (A8.28), (A8.29).", "MPa", "q_e", intermediate=True),
    Output("web_slenderness", "λw (A8.27).", "", "λ_w", intermediate=True),
)  # fmt: skip
OUTPUT_NAMES = tuple(o.name for o in OUTPUTS)


def _opt(name, desc, unit=None, symbol=None, **kw):
    extra = {"unit": unit} if unit else {}
    return Param(name, desc, symbol=symbol, required=False, **extra, **(kw or _POS))


register(
    Calculation(
        id=CALC_ID,
        name="Member buckling strengths to the Hong Kong steel code 2011",
        version="1.1.0",
        summary=(
            "Compressive strength pc on strut curves a0 to d, bending strength pb for lateral-torsional buckling with "
            "the equivalent slenderness λLT and mLT, web shear buckling strength qw, and the interaction checks for "
            "compression with moments (8.78 to 8.81), by the Hong Kong Code of Practice for the Structural Use of Steel "
            "2011."
        ),
        keywords=(
            "Hong Kong steel code",
            "CoP steel 2011 compressive strength pc",
            "Hong Kong lateral torsional buckling pb",
            "香港钢结构规范",
            "香港 钢结构作业守则 构件设计",
            "香港 屈曲强度 pc pb",
        ),
        inputs=(
            Param(
                "check",
                "Strength to compute.",
                kind="choice",
                choices=("compression", "lateral_torsional", "shear_buckling", "combined"),
                symbol="check",
            ),
            Param("design_strength", "Design strength py (pyw for the web).", unit="MPa", symbol="p_y", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                required=False,
                default=205000.0,
                default_reason="Value of the code.",
                **_POS,
            ),
            Param(
                "fabrication",
                "Rolled or welded section.",
                kind="choice",
                choices=("rolled", "welded"),
                symbol="fab",
                required=False,
                default="rolled",
                default_reason="Hot-rolled section.",
            ),
            Param(
                "buckling_curve",
                "Strut curve from table 8.7 (compression).",
                kind="choice",
                choices=tuple(ROBERTSON),
                symbol="curve",
                required=False,
                default="b",
                default_reason="Curve b, common for rolled sections about the minor axis.",
            ),
            _opt("effective_length", "Effective length L_E (compression or lateral-torsional buckling).", "mm", "L_E"),
            _opt("radius_of_gyration", "Radius of gyration r (r_y for lateral-torsional buckling).", "mm", "r"),
            _opt("area", "Gross area Ag, for Pc.", "mm**2", "A_g"),
            _opt("axial_force", "Design axial compression.", "kN", "F_c", hard_min=0.0),
            _opt("depth", "Section depth D, for x = D/T.", "mm", "D"),
            _opt("flange_thickness", "Flange thickness T, for x = D/T.", "mm", "T"),
            _opt("torsional_index", "Torsional index x from appendix 8.2 (else D/T).", None, "x"),
            _opt("buckling_parameter", "Buckling parameter u (else 0.9 rolled, 1.0 welded).", None, "u"),
            Param(
                "beta_w",
                "βw: 1.0 for class 1 and 2, Zx/Sx for class 3.",
                symbol="β_w",
                required=False,
                default=1.0,
                default_reason="Class 1 or 2 section.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _opt("section_modulus", "Sx (class 1, 2) or Zx (class 3), for Mb.", "mm**3", "S_x"),
            _opt("moment_max", "Largest moment Mx in the segment.", "kN*m", "M_max", hard_min=0.0),
            _opt("moment_quarter_1", "M2 at the first quarter point (table 8.4b).", "kN*m", "M_2", hard_min=0.0),
            _opt("moment_mid", "M3 at mid-length.", "kN*m", "M_3", hard_min=0.0),
            _opt("moment_quarter_3", "M4 at the third quarter point.", "kN*m", "M_4", hard_min=0.0),
            _opt("web_depth", "Web depth d (shear buckling).", "mm", "d"),
            _opt("web_thickness", "Web thickness t.", "mm", "t"),
            _opt("stiffener_spacing", "Transverse stiffener spacing a; empty for an unstiffened web.", "mm", "a"),
            _opt("shear_force", "Design shear force.", "kN", "F_v", hard_min=0.0),
            Param(
                "frame",
                "Sway or non-sway frame (6.3), for the combined check.",
                kind="choice",
                choices=("sway", "non_sway"),
                symbol="frame",
                required=False,
                default="non_sway",
                default_reason="Braced frame: equations 8.80 and 8.81 suffice.",
            ),
            _opt("modulus_x", "Elastic modulus Zx (combined).", "mm**3", "Z_x"),
            _opt("modulus_y", "Elastic modulus Zy (combined).", "mm**3", "Z_y"),
            _opt("moment_x", "Largest first-order moment M̄x (combined).", "kN*m", "M̄_x", hard_min=0.0),
            _opt("moment_y", "Largest first-order moment M̄y (combined).", "kN*m", "M̄_y", hard_min=0.0),
            Param(
                "amplification",
                "P-Δ-δ amplification on the moments, from (8.82) or (8.83); 1 after a second-order analysis.",
                symbol="δ",
                required=False,
                default=1.0,
                default_reason="Moments from a second-order analysis.",
                hard_min=1.0,
            ),
            _opt("resistance_sway", "Pc, smaller sway-mode compression resistance (8.79).", "kN", "P_c"),
            _opt("resistance_nonsway", "P̄c, non-sway compression resistance (8.80).", "kN", "P̄_c"),
            _opt("resistance_y", "Pcy, compression resistance about the y-axis (8.81).", "kN", "P_cy"),
            _opt("buckling_moment_resistance", "Mb from 8.3.5.2 (8.81).", "kN*m", "M_b"),
            Param(
                "beta_x",
                "End moment ratio β for mx (table 8.9).",
                symbol="β_x",
                required=False,
                default=1.0,
                default_reason="Uniform moment, m = 1.",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "beta_y",
                "End moment ratio β for my (table 8.9).",
                symbol="β_y",
                required=False,
                default=1.0,
                default_reason="Uniform moment, m = 1.",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "m_lt",
                "mLT for the combined check (table 8.4).",
                symbol="m_LT",
                required=False,
                default=1.0,
                default_reason="Conservative value of 8.3.5.2.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),  # fmt: skip
        outputs=OUTPUTS,
        formulas=(
            "p_c = p_E·p_y/(φ + √(φ² − p_E·p_y)),   φ = (p_y + (η + 1)p_E)/2,   p_E = π²E/λ²",
            "η = α(λ − λ_0)/1000,   λ_0 = 0.2√(π²E/p_y),   α = 1.8, 2.0, 3.5, 5.5, 8.0",
            "λ_LT = u·v·λ·√β_w,   v = 1/(1 + 0.05(λ/x)²)^0.25",
            "η_LT = 7.0(λ_LT − λ_L0)/1000 (rolled),   λ_L0 = 0.4√(π²E/p_y)",
            "m_LT = 0.2 + (0.15M_2 + 0.5M_3 + 0.15M_4)/M_max ≥ 0.44,   m_LT·M_x ≤ p_b·S_x",
            "λ_w = √(p_v/q_e),   q_e = (0.75 + 1/(a/d)²)(1000t/d)² for a/d ≤ 1",
            "F_c/(A_g·p_y) + M_x/M_cx + M_y/M_cy ≤ 1",
            "F_c/P̄_c + m_x·M_x/M_cx + m_y·M_y/M_cy ≤ 1",
            "F_c/P_cy + m_LT·M_LT/M_b + m_y·M̄_y/M_cy ≤ 1",
            "sway:  F_c/P_c + m_x·M̄_x/M_cx + m_y·M̄_y/M_cy ≤ 1",
            "m = 0.6 + 0.4β (β ≥ 0),   0.6 + 0.2β (β < 0)",
        ),
        assumptions=(
            "Sections are I, H or channel sections with equal flanges for lateral-torsional buckling.",
            "Without moments at the quarter points mLT is taken as 1.0, the conservative value of 8.3.5.2.",
        ),
        limitations=(
            "Class 4 sections (effective area and modulus), the choice of strut curve from table 8.7, effective "
            "lengths, tension with moment (8.8), the amplification factors themselves (8.82, 8.83), the general-case m of table 8.9 and torsional buckling (8.10) are not covered; "
            "tension field action in plate girders is not covered.",
        ),
        sources=(HK,),
        related=("mechanical/G-2302", "mechanical/G-3104"),
        formula=_formula,
    )
)
