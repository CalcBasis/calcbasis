"""mechanical/G-7203 — GB/T 50018 strength and stability of cold-formed members in compression and bending (5.5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7203"
CHECKS = ("strength", "in_plane", "out_of_plane", "biaxial", "flexural_torsional")
END_CONDITIONS = ("pinned_free_warping", "fixed_restrained_warping", "pinned_restrained_warping")
# table 5.2.4: (α, β) without battens, with battens (None where the table gives none)
ALPHA_BETA = {
    "pinned_free_warping": ((1.00, 1.00), None),
    "fixed_restrained_warping": ((1.00, 0.50), (0.80, 1.00)),
    "pinned_restrained_warping": ((0.72, 0.50), (0.80, 1.00)),
}
GAMMA_R = {"other": 1.165, "Q390": 1.125}
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB/T 50018-2025, Standard for design of cold-formed steel structures (冷弯型钢结构技术标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.2.2, 5.2.4, 5.5.1 to 5.5.6, expressions (5.2.4-1) to (5.2.4-4), (5.5.1) to (5.5.6-2), table 5.2.4",
    note="Strength N/A_en ± M_x/W_enx ± M_y/W_eny ≤ f (5.5.1). In-plane stability N/(φA_e) + β_m·M/((1 − "
    "φN/N'_E)W_e) ≤ f, N'_E = π²EA/(γ_Rλ²), γ_R = 1.125 for Q390 and 1.165 for other steels (5.5.2-1, -2); out of plane N/(φ_yA_e) + ηM_x/(φ_bx·W_ex) ≤ f, η = 0.7 "
    "closed and 1.0 other sections (5.5.2-3); β_m = 0.6 + 0.4M_2/M_1 without sway or transverse load, else 1.0 "
    "(5.5.3). Singly symmetric open sections bent in the symmetry plane: φ from the flexural-torsional "
    "slenderness λ_ω = λ_x√((s² + a²)/(2s²) + √(((s² + a²)/(2s²))² − (a² − α(e_0 − e_x)²)/s²)) (5.5.4-1), a² = "
    "e_0² + i_x² + i_y² + 2e_x(U_y/(2I_y) − e_0 − ξ_2e_a) (5.5.4-2), U_y = ∫x(x² + y²)dA (5.5.4-3), e_x = "
    "±β_m·M/N, negative on the shear centre side; s² = λ_x²(I_ω/l_ω² + 0.039I_t)/A (5.2.4-2), l_ω = β·l; out "
    "of plane check not needed when l_0x ≤ l_0y and e_x + e_0/2 ≤ 0; when the shear centre side is in "
    "compression also |N/A_e − β_my·M_y/((1 − N/N'_Ey)W'_ey)| ≤ f (5.5.4-5). Table 5.2.4 (α, β): pinned with "
    "free warping 1.00, 1.00; fixed with restrained warping 1.00, 0.50 (with battens 0.80, 1.00); pinned with "
    "restrained warping 0.72, 0.50 (0.80, 1.00). Bending about the axis of symmetry adds B/W_ω (5.5.5-1, -2). "
    "Biaxial bending of doubly symmetric sections (5.5.6-1, -2). Method cited; text not reproduced. "
    "Checked against the text of GB/T 50018-2025 on 2026-12-23.",
)


def _need(v, *names):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"The check {v['check']} needs {', '.join(missing)}.",
            hint=f"Enter {', '.join(missing)}.",
        )


def euler_parameter(e: float, a: float, lam: float, gamma_r: float = 1.165) -> float:
    """N'_E = π²EA/(γ_Rλ²), N."""
    return math.pi**2 * e * a / (gamma_r * lam**2)


def _amplifier(n, phi, ne, label):
    d = 1.0 - phi * n / ne
    if d <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"φN ≥ N'_{label}: the amplification term has no meaning.",
            hint="The member is too slender for this axial force; reduce the load or the slenderness.",
        )
    return d


def _bimoment_stress(v):
    if not v["bimoment"]:
        return 0.0
    _need(v, "sectorial_modulus")
    return v["bimoment"] * 1e9 / v["sectorial_modulus"]


def _beta_m(v, ratio_key, beta_key):
    r = v[ratio_key]
    return 0.6 + 0.4 * r if r is not None else v[beta_key]


def _formula(v, ctx):
    check, f, e = v["check"], v["design_strength"], v["elastic_modulus"]
    n = v["axial_force"] * 1e3
    mx = (v["moment_x"] or 0.0) * 1e6
    my = (v["moment_y"] or 0.0) * 1e6
    out = {}
    if check == "strength":
        _need(v, "net_effective_area")
        s = n / v["net_effective_area"]
        if mx:
            _need(v, "net_effective_modulus_x")
            s += mx / v["net_effective_modulus_x"]
        if my:
            _need(v, "net_effective_modulus_y")
            s += my / v["net_effective_modulus_y"]
        out["stress"] = s
    elif check == "in_plane":
        _need(v, "effective_area", "area", "effective_modulus_x", "stability_factor_x", "slenderness_x")
        bm = _beta_m(v, "end_moment_ratio_x", "beta_mx")
        ne = euler_parameter(e, v["area"], v["slenderness_x"], GAMMA_R[v["steel"]])
        phi = v["stability_factor_x"]
        d = _amplifier(n, phi, ne, "Ex")
        out.update(beta_mx=bm, euler_parameter_x=ne / 1e3)
        out["stress"] = n / (phi * v["effective_area"]) + bm * mx / (d * v["effective_modulus_x"]) + _bimoment_stress(v)
    elif check == "out_of_plane":
        _need(v, "effective_area", "effective_modulus_x", "stability_factor_y", "ltb_factor_x")
        eta = 0.7 if v["closed_section"] == "yes" else 1.0
        out["stress"] = (n / (v["stability_factor_y"] * v["effective_area"])
                         + eta * mx / (v["ltb_factor_x"] * v["effective_modulus_x"]) + _bimoment_stress(v))  # fmt: skip
    elif check == "biaxial":
        _biaxial(v, out, n, mx, my, e)
    else:
        _flexural_torsional(v, ctx, out, n, my, e)
        if "stress" not in out:
            return out
    out["utilization"] = out["stress"] / f
    if out["utilization"] > 1.0:
        ctx.warn("check_fails", f"The check {check} is at {out['utilization']:.2f} of f.")
    return out


def _biaxial(v, out, n, mx, my, e):
    """(5.5.6-1) and (5.5.6-2)."""
    _need(v, "effective_area", "area", "effective_modulus_x", "effective_modulus_y", "stability_factor_x",
          "stability_factor_y", "slenderness_x", "slenderness_y", "ltb_factor_x", "ltb_factor_y")  # fmt: skip
    eta = 0.7 if v["closed_section"] == "yes" else 1.0
    ae, wex, wey = v["effective_area"], v["effective_modulus_x"], v["effective_modulus_y"]
    px, py = v["stability_factor_x"], v["stability_factor_y"]
    bmx = _beta_m(v, "end_moment_ratio_x", "beta_mx")
    bmy = _beta_m(v, "end_moment_ratio_y", "beta_my")
    nex = euler_parameter(e, v["area"], v["slenderness_x"], GAMMA_R[v["steel"]])
    ney = euler_parameter(e, v["area"], v["slenderness_y"], GAMMA_R[v["steel"]])
    dx = _amplifier(n, px, nex, "Ex")
    dy = _amplifier(n, py, ney, "Ey")
    sx = n / (px * ae) + bmx * mx / (dx * wex) + eta * my / (v["ltb_factor_y"] * wey)
    sy = n / (py * ae) + eta * mx / (v["ltb_factor_x"] * wex) + bmy * my / (dy * wey)
    out.update(beta_mx=bmx, beta_my=bmy, euler_parameter_x=nex / 1e3, euler_parameter_y=ney / 1e3,
               stress_x=sx, stress_y=sy, stress=max(sx, sy))  # fmt: skip


def _flexural_torsional(v, ctx, out, n, my, e):
    """5.5.4: λ_ω by (5.5.4-1) to (5.2.4-2), then (5.2.2) with the user's φ_ω, and (5.5.4-5)."""
    _need(v, "area", "slenderness_x", "warping_constant", "torsion_constant", "member_length", "shear_centre_offset",
          "radius_x", "radius_y")  # fmt: skip
    a = v["area"]
    ab = ALPHA_BETA[v["end_condition"]][1 if v["battens"] == "yes" else 0]
    if ab is None:
        raise CalcError(
            "out_of_scope",
            "Table 5.2.4 gives no α, β for members with battens and free warping at pinned ends.",
            hint="Choose another end condition or battens = no.",
        )
    alpha, beta = ab
    l_w = beta * v["member_length"]
    lx = v["slenderness_x"]
    s2 = lx**2 / a * (v["warping_constant"] / l_w**2 + 0.039 * v["torsion_constant"])
    bmy = _beta_m(v, "end_moment_ratio_y", "beta_my")
    e0 = v["shear_centre_offset"]
    ex = bmy * my / n
    if v["eccentricity_side"] == "shear_centre":
        ex = -ex
    if ex and v["inertia_y"] is None:
        _need(v, "inertia_y")
    uy_term = v["section_integral"] / (2.0 * v["inertia_y"]) if ex else 0.0
    a2 = e0**2 + v["radius_x"] ** 2 + v["radius_y"] ** 2 + 2.0 * ex * (uy_term - e0 - v["load_position_factor"]
                                                                      * v["load_offset"])  # fmt: skip
    p = (s2 + a2) / (2.0 * s2)
    disc = p**2 - (a2 - alpha * (e0 - ex) ** 2) / s2
    if disc < 0.0 or a2 <= 0.0:
        raise CalcError(
            "invalid_value",
            "The section data give no real flexural-torsional slenderness in (5.5.4-1).",
            hint="Check the signs of e_0, e_x and e_a and the value of U_y.",
        )
    lam_w = lx * math.sqrt(p + math.sqrt(disc))
    out.update(beta_my=bmy, alpha=alpha, beta=beta, torsional_length=l_w, s_squared=s2, a_squared=a2,
               equivalent_eccentricity=ex, flexural_torsional_slenderness=lam_w)  # fmt: skip
    if ex + e0 / 2.0 <= 0.0:
        ctx.warn(
            "out_of_plane_check_waived",
            "e_x + e_0/2 ≤ 0: when l_0x ≤ l_0y the out-of-plane check of 5.5.4 is not needed.",
        )
    stresses = []
    if v["stability_factor_omega"] is None:
        ctx.warn("phi_needed", f"Read φ for λ_ω = {lam_w:.1f} from table B.1 and enter stability_factor_omega.")
    else:
        _need(v, "effective_area")
        s = n / (v["stability_factor_omega"] * v["effective_area"])
        out["stress_torsional"] = s
        stresses.append(s)
    if v["eccentricity_side"] == "shear_centre" and v["small_effective_modulus_y"] is not None:
        _need(v, "effective_area", "slenderness_y")
        ney = euler_parameter(e, a, v["slenderness_y"], GAMMA_R[v["steel"]])
        d = 1.0 - n / ney
        if d <= 0.0:
            raise CalcError(
                "out_of_scope",
                "N ≥ N'_Ey: the amplification term of (5.5.4-5) has no meaning.",
                hint="Reduce the load or the slenderness.",
            )
        s = abs(n / v["effective_area"] - bmy * my / (d * v["small_effective_modulus_y"]))
        out.update(euler_parameter_y=ney / 1e3, stress_tension_side=s)
        stresses.append(s)
    if stresses:
        out["stress"] = max(stresses)


def _length(name, desc, sym, required=False, **kw):
    return Param(name, desc, unit="mm", symbol=sym, required=required, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed members in compression and bending (GB/T 50018)",
        version="1.1.0",
        summary=(
            "Checks a cold-formed thin-wall steel member under axial compression and bending by GB/T 50018-2025 5.5: "
            "strength on the net effective section, in-plane and out-of-plane stability with N'_E = "
            "π²EA/(γ_Rλ²) and β_m by 5.5.3, biaxial bending of doubly symmetric sections, the bimoment term for "
            "singly symmetric sections bent about the axis of symmetry, and the flexural-torsional slenderness λ_ω "
            "of singly symmetric open sections bent in the symmetry plane (5.5.4, with α and β of table 5.2.4). "
            "The stability factors φ (table B.1) and φ_b (B.2) are entered by the user."
        ),
        keywords=(
            "cold-formed beam-column GB 50018",
            "GB/T 50018-2025 beam-column",
            "冷弯薄壁型钢 压弯构件 稳定",
            "冷弯型钢 弯扭屈曲 换算长细比 压弯",
            "国标冷弯 偏心受压 平面内 平面外",
        ),
        inputs=(
            Param("check", "Which check of 5.5 to make.", kind="choice", choices=CHECKS),
            Param("axial_force", "Design axial compression N.", unit="kN", symbol="N", **_POS),
            Param(
                "moment_x",
                "Design moment M_x (the moment M of 5.5.2; the largest in the member or segment).",
                unit="kN*m",
                symbol="M_x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_y",
                "Design moment M_y (in the symmetry plane for 5.5.4; weak-axis moment for 5.5.6).",
                unit="kN*m",
                symbol="M_y",
                required=False,
                hard_min=0.0,
            ),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus E.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value of GB/T 50018 table 4.2.8",
                **_POS,
            ),
            Param(
                "steel",
                "Q390 (γ_R = 1.125) or another grade (γ_R = 1.165), for N'_E.",
                kind="choice",
                choices=tuple(GAMMA_R),
                default="other",
                default_reason="Q235, Q355 and the coated grades; it also gives the smaller N'_E",
            ),
            Param("area", "Gross area A.", unit="mm**2", symbol="A", required=False, **_POS),
            Param("effective_area", "Effective area A_e (5.6).", unit="mm**2", symbol="A_e", required=False, **_POS),
            Param(
                "net_effective_area", "Net effective area A_en.", unit="mm**2", symbol="A_en", required=False, **_POS
            ),
            Param(
                "effective_modulus_x",
                "Effective section modulus W_ex for the most compressed fibre (W_e of 5.5.2).",
                unit="mm**3",
                symbol="W_ex",
                required=False,
                **_POS,
            ),
            Param(
                "effective_modulus_y",
                "Effective section modulus W_ey for the most compressed fibre.",
                unit="mm**3",
                symbol="W_ey",
                required=False,
                **_POS,
            ),
            Param(
                "small_effective_modulus_y",
                "Smaller effective section modulus W'_ey, for (5.5.4-5).",
                unit="mm**3",
                symbol="W'_ey",
                required=False,
                **_POS,
            ),
            Param(
                "net_effective_modulus_x",
                "Net effective section modulus W_enx.",
                unit="mm**3",
                symbol="W_enx",
                required=False,
                **_POS,
            ),
            Param(
                "net_effective_modulus_y",
                "Net effective section modulus W_eny.",
                unit="mm**3",
                symbol="W_eny",
                required=False,
                **_POS,
            ),
            Param("slenderness_x", "Slenderness λ_x (λ of 5.5.2 for in-plane).", symbol="λ_x", required=False, **_POS),
            Param("slenderness_y", "Slenderness λ_y.", symbol="λ_y", required=False, **_POS),
            Param(
                "stability_factor_x",
                "Axial stability factor φ_x (φ of 5.5.2-1) from table B.1. For (5.5.5-1) read it for λ_ω of (5.2.4-1).",
                symbol="φ_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "stability_factor_y",
                "Axial stability factor φ_y from table B.1 (slenderness by 5.2.3-2).",
                symbol="φ_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "stability_factor_omega",
                "Axial stability factor for λ_ω from table B.1 (5.5.4).",
                symbol="φ_ω",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "ltb_factor_x",
                "Beam stability factor φ_bx (B.2; 1.0 for closed sections).",
                symbol="φ_bx",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "ltb_factor_y",
                "Beam stability factor φ_by for bending in the plane of least stiffness (5.5.6, B.2.3).",
                symbol="φ_by",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "beta_mx",
                "Equivalent moment factor β_mx (1.0 with sway or transverse load).",
                symbol="β_mx",
                default=1.0,
                default_reason="the value of 5.5.3 items 2 and 3",
                hard_min=0.0,
            ),
            Param(
                "beta_my",
                "Equivalent moment factor β_my.",
                symbol="β_my",
                default=1.0,
                default_reason="the value of 5.5.3 items 2 and 3",
                hard_min=0.0,
            ),
            Param(
                "end_moment_ratio_x",
                "M_2/M_1 for M_x without sway or transverse load: positive single, negative double curvature. "
                "Replaces β_mx.",
                symbol="M_2/M_1",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "end_moment_ratio_y",
                "M_2/M_1 for M_y, as for M_x. Replaces β_my.",
                symbol="M_2/M_1,y",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "closed_section",
                "Closed section (η = 0.7) or other (η = 1.0).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="η = 1.0, the larger value",
            ),
            Param(
                "bimoment",
                "Bimoment B, for bending about the axis of symmetry (5.5.5).",
                unit="kN*m**2",
                symbol="B",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "sectorial_modulus",
                "Sectorial modulus W_ω at the checked point.",
                unit="mm**4",
                symbol="W_ω",
                required=False,
                **_POS,
            ),
            Param(
                "end_condition",
                "End support of table 5.2.4 (5.5.4).",
                kind="choice",
                choices=END_CONDITIONS,
                default="pinned_free_warping",
                default_reason="item 1 of table 5.2.4, the usual case",
            ),
            Param(
                "battens",
                "Member with battens (5.2.5): l is then the largest batten spacing a.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a single member",
            ),
            _length("member_length", "Length l for l_ω = β·l (or batten spacing a).", "l", **_POS),
            Param("warping_constant", "Warping constant I_ω.", unit="mm**6", symbol="I_ω", required=False, **_POS),
            Param("torsion_constant", "Torsion constant I_t.", unit="mm**4", symbol="I_t", required=False, **_POS),
            Param("inertia_y", "Second moment of area I_y.", unit="mm**4", symbol="I_y", required=False, **_POS),
            _length(
                "shear_centre_offset",
                "Shear centre coordinate e_0 on the axis of symmetry (magnitude).",
                "e_0",
                hard_min=0.0,
            ),  # fmt: skip
            _length("radius_x", "Radius of gyration i_x.", "i_x", **_POS),
            _length("radius_y", "Radius of gyration i_y.", "i_y", **_POS),
            Param(
                "section_integral",
                "U_y = ∫x(x² + y²)dA (5.5.4-3), sign as in the code's axes.",
                unit="mm**5",
                symbol="U_y",
                default=0.0,
                default_reason="zero for the axial term only; enter it when M_y is not zero",
            ),
            Param(
                "eccentricity_side",
                "Side of the equivalent eccentricity e_x = β_m·M/N: towards the shear centre (negative) or away.",
                kind="choice",
                choices=("shear_centre", "opposite"),
                default="opposite",
                default_reason="e_x positive, the case without the check (5.5.4-5)",
            ),
            Param(
                "load_position_factor",
                "ξ_2 of table B.2.1 for transverse load position.",
                symbol="ξ_2",
                default=0.0,
                default_reason="eccentric compression or load at the shear centre",
                hard_min=0.0,
            ),
            Param(
                "load_offset",
                "e_a, transverse load point to shear centre: negative towards, positive away.",
                unit="mm",
                symbol="e_a",
                default=0.0,
                default_reason="eccentric compression or load at the shear centre",
            ),
        ),
        outputs=(
            Output("utilization", "Largest stress of the check divided by f.", "1"),
            Output("stress", "Largest left side of the check.", "MPa", "σ"),
            Output("stress_x", "Left side of (5.5.6-1).", "MPa"),
            Output("stress_y", "Left side of (5.5.6-2).", "MPa"),
            Output("stress_torsional", "N/(φ_ω·A_e), (5.2.2) with λ_ω.", "MPa"),
            Output("stress_tension_side", "Left side of (5.5.4-5).", "MPa"),
            Output("beta_mx", "β_mx used.", "1", "β_mx"),
            Output("beta_my", "β_my used.", "1", "β_my"),
            Output("euler_parameter_x", "N'_Ex = π²EA/(γ_Rλ_x²).", "kN", "N'_Ex"),
            Output("euler_parameter_y", "N'_Ey = π²EA/(γ_Rλ_y²).", "kN", "N'_Ey"),
            Output("flexural_torsional_slenderness", "λ_ω (5.5.4-1).", "1", "λ_ω"),
            Output("equivalent_eccentricity", "e_x = ±β_m·M/N.", "mm", "e_x"),
            Output("a_squared", "a² (5.5.4-2).", "mm**2", "a²"),
            Output("s_squared", "s² (5.2.4-2).", "mm**2", "s²"),
            Output("torsional_length", "l_ω = β·l.", "mm", "l_ω"),
            Output("alpha", "α of table 5.2.4.", "1", "α"),
            Output("beta", "β of table 5.2.4.", "1", "β"),
        ),
        formulas=(
            "N/A_en + M_x/W_enx + M_y/W_eny ≤ f",
            "N/(φA_e) + β_m·M/((1 − φN/N'_E)W_e) ≤ f,   N'_E = π²EA/(γ_Rλ²)",
            "N/(φ_y·A_e) + η·M_x/(φ_bx·W_ex) (+ B/W_ω) ≤ f",
            "β_m = 0.6 + 0.4M_2/M_1 (no sway, no transverse load),   else 1.0",
            "N/(φ_x·A_e) + β_mx·M_x/((1 − φ_xN/N'_Ex)W_ex) + η·M_y/(φ_by·W_ey) ≤ f",
            "N/(φ_y·A_e) + η·M_x/(φ_bx·W_ex) + β_my·M_y/((1 − φ_yN/N'_Ey)W_ey) ≤ f",
            "λ_ω = λ_x√((s² + a²)/(2s²) + √(((s² + a²)/(2s²))² − (a² − α(e_0 − e_x)²)/s²))",
            "a² = e_0² + i_x² + i_y² + 2e_x(U_y/(2I_y) − e_0 − ξ_2·e_a),   e_x = ±β_m·M/N",
            "s² = λ_x²(I_ω/l_ω² + 0.039I_t)/A,   l_ω = β·l;   N/(φ_ω·A_e) ≤ f",
            "|N/A_e − β_my·M_y/((1 − N/N'_Ey)W'_ey)| ≤ f",
        ),
        assumptions=(
            "Forces and moments are entered as magnitudes and their stresses added, the ± of (5.5.1) taken as the "
            "most unfavourable sign.",
            "The stability factors φ of table B.1 and φ_b of B.2 (G-7202) are entered by the user; "
            "effective areas and moduli come from 5.6 (G-7201).",
            "In-plane checks (5.5.2-1, 5.5.5-1) use φ_x, λ_x and M_x; for a singly symmetric section bent about its "
            "axis of symmetry enter that axis as x and add the bimoment B.",
            "The out-of-plane check (5.5.2-3) and (5.5.5-2) use η = 1.0 for open sections; (5.5.5-2) prints no η.",
            "In 5.5.4 the axis of symmetry is x, as in figure 5.2.4, and the moment in the symmetry plane is M_y; "
            "(5.5.4-5) is checked when the eccentricity is on the shear centre side and W'_ey is given.",
            "As in 5.2.4, φ_ω is read for the larger of λ_ω and the slenderness by (5.2.3-2); the user enters it.",
        ),
        limitations=(
            "Laced and battened members (5.5.7 to 5.5.9) are checked as a whole only; the chord checks are not made.",
            "U_y and the section properties are inputs; they are not computed from the section shape.",
        ),
        sources=(GB_50018,),
        related=("mechanical/G-7201", "mechanical/G-7202", "mechanical/G-7205"),
        formula=_formula,
    )
)
