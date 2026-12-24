"""mechanical/G-7202 — GB/T 50018 strength and overall stability of cold-formed members in bending (5.3, B.2.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7202"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB/T 50018-2025, Standard for design of cold-formed steel structures (冷弯型钢结构技术标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.3.1 to 5.3.4, 5.3.11, B.2.1, expressions (5.3.1-1) to (5.3.4-2), (5.3.7-5), (5.3.11), (B.2.1-1) to "
    "(B.2.1-5), table B.2.1",
    note="Strength M/W_enx (+ M_y/W_eny) (+ B/W_ω) ≤ f; shear τ = V·S/(I·t) ≤ f_v; mean "
    "web shear stress τ ≤ f_v and τ ≤ τ_cr = 8550/(h/t)·√(f_y/235) for h/t < 100√(235/f_y), τ ≤ τ_cr = 855000/(h/t)² "
    "above; moment and shear at one section (M/M_u)² + (V/V_v)² ≤ 1, M_u = W_e·f; stability M/(φ_bx·W_ex) "
    "(+ M_y/W_ey) (+ B/W_ω) ≤ f. Simply supported beams bent about the symmetry axis x: φ_bx = 4320Ah/(λ_y²W_x)"
    "·ξ_1(√(η² + ζ) + η)·(235/f_y), η = 2ξ_2e_a/h, ζ = 4I_ω/(h²I_y) + 0.156(I_t/I_y)(l_0/h)², l_0 = μ_b·l, "
    "λ_y = l_0/i_y; φ_bx > 0.7 is replaced by 1.091 − 0.274/φ_bx. Table B.2.1 (no lateral restraint μ_b = 1.00 / "
    "one at midspan 0.50 / at least two at equal spacing 0.33): uniform load ξ_1 = 1.13/1.35/1.37, ξ_2 = "
    "0.46/0.14/0.06; central point load 1.35/1.83/1.68, 0.55/0/0.08; equal end moments, single curvature "
    "1.00/1.00/1.00; end moments M and M/2, single curvature 1.32/1.31/1.31; one end moment 1.83/1.77/1.75; end "
    "moments M and M/2, double curvature 2.39/2.13/2.03; equal end moments, double curvature 2.24/1.89/1.77; "
    "ξ_2 = 0 for the moment cases. e_a is negative when the load points towards the shear centre and positive "
    "when it points away. B = 0 and no stability check is needed when decking fixed to the compression flange "
    "prevents its lateral movement and twist. Method cited; text not reproduced. "
    "Checked against the text of GB/T 50018-2025 on 2026-12-23.",
)

OWN = Source(
    title="CalcBasis note: web shear capacity and upper limit of the beam stability factor",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="V_v is taken as the smaller of τ_cr and f_v times h·t. 1.091 − 0.274/φ_bx exceeds 1 when φ_bx > 3.01. A stability factor above 1 would make the stability "
    "check less severe than the strength check on the same modulus, so φ'_bx is not taken above 1.0.",
)

CASES = (
    "uniform_load",
    "central_point_load",
    "equal_end_moments",
    "end_moments_half_single_curvature",
    "one_end_moment",
    "end_moments_half_double_curvature",
    "equal_end_moments_double_curvature",
)
BRACING = ("none", "midspan", "two_or_more")
MU = {"none": 1.00, "midspan": 0.50, "two_or_more": 0.33}
XI = {  # case: ((ξ1, ξ2) for none, midspan, two_or_more)
    "uniform_load": ((1.13, 0.46), (1.35, 0.14), (1.37, 0.06)),
    "central_point_load": ((1.35, 0.55), (1.83, 0.0), (1.68, 0.08)),
    "equal_end_moments": ((1.00, 0.0), (1.00, 0.0), (1.00, 0.0)),
    "end_moments_half_single_curvature": ((1.32, 0.0), (1.31, 0.0), (1.31, 0.0)),
    "one_end_moment": ((1.83, 0.0), (1.77, 0.0), (1.75, 0.0)),
    "end_moments_half_double_curvature": ((2.39, 0.0), (2.13, 0.0), (2.03, 0.0)),
    "equal_end_moments_double_curvature": ((2.24, 0.0), (1.89, 0.0), (1.77, 0.0)),
}


def beam_stability_factor(a, h, iy, iw, it, wx, l0, xi1, xi2, ea, fy):
    """φ_bx by (B.2.1-1) to (B.2.1-3), before the replacement above 0.7."""
    lam = l0 / math.sqrt(iy / a)
    eta = 2.0 * xi2 * ea / h
    zeta = 4.0 * iw / (h**2 * iy) + 0.156 * it / iy * (l0 / h) ** 2
    return 4320.0 * a * h / (lam**2 * wx) * xi1 * (math.sqrt(eta**2 + zeta) + eta) * 235.0 / fy, lam, eta, zeta


def web_critical_shear(slenderness: float, fy: float) -> float:
    """τ_cr of 5.3.2, MPa; slenderness = h/t of one web."""
    if slenderness < 100.0 * math.sqrt(235.0 / fy):
        return 8550.0 / slenderness * math.sqrt(fy / 235.0)
    return 855000.0 / slenderness**2


def _formula(v, ctx):
    a, h, iy, iw, it, wx = (
        v["area"],
        v["depth"],
        v["inertia_y"],
        v["warping_constant"],
        v["torsion_constant"],
        v["modulus_x"],
    )
    fy, f = v["yield_strength"], v["design_strength"]
    bracing = v["lateral_bracing"]
    mu = MU[bracing]
    xi1, xi2 = XI[v["load_case"]][BRACING.index(bracing)]
    l0 = mu * v["span"] * 1000.0
    ea = v["load_offset"]
    phi, lam, eta, zeta = beam_stability_factor(a, h, iy, iw, it, wx, l0, xi1, xi2, ea, fy)
    if eta**2 + zeta <= 0 or phi <= 0:
        raise CalcError(
            "invalid_value",
            "The load offset gives no positive stability factor.",
            hint="Check the sign and size of e_a (negative when the load points towards the shear centre).",
        )
    phi_used = min(1.091 - 0.274 / phi, 1.0) if phi > 0.7 else phi
    m = v["moment"] * 1.0e6
    wex = v.get("effective_modulus") or wx
    wenx = v.get("net_effective_modulus") or wex
    if v.get("effective_modulus") is None:
        ctx.warn(
            "gross_modulus_used", "W_ex was not given: the gross W_x is used, valid only for a fully effective section."
        )
    extra_str = extra_stab = 0.0
    my = v.get("moment_y")
    if my is not None:
        wey, weny = v.get("effective_modulus_y"), v.get("net_effective_modulus_y")
        if wey is None:
            raise CalcError(
                "missing_input",
                "M_y needs the effective section modulus W_ey.",
                hint="Give effective_modulus_y (and net_effective_modulus_y if holes reduce it).",
            )
        extra_str += my * 1.0e6 / (weny or wey)
        extra_stab += my * 1.0e6 / wey
    bimoment = v.get("bimoment")
    if bimoment is not None:
        ww = v.get("sectorial_modulus")
        if ww is None:
            raise CalcError(
                "missing_input",
                "The bimoment B needs the sectorial modulus W_ω at the checked point.",
                hint="Give sectorial_modulus.",
            )
        extra_str += bimoment * 1.0e9 / ww
        extra_stab += bimoment * 1.0e9 / ww
    sigma = m / wenx + extra_str
    stab = m / (phi_used * wex) + extra_stab
    out = {
        "slenderness_y": lam,
        "effective_length": l0,
        "xi_1": xi1,
        "xi_2": xi2,
        "eta": eta,
        "zeta": zeta,
        "stability_factor_raw": phi,
        "stability_factor": phi_used,
        "strength_stress": sigma,
        "stability_stress": stab,
        "strength_utilization": sigma / f,
        "stability_utilization": stab / f,
    }
    v_ed = v.get("shear")
    if v_ed is not None:
        need = [n for n in ("first_moment", "inertia_x", "web_thickness", "shear_strength") if v.get(n) is None]
        if need:
            raise CalcError(
                "missing_input",
                f"The shear check needs: {', '.join(need)}.",
                hint="Give S, I, the total web thickness and f_v.",
            )
        tau = v_ed * 1000.0 * v["first_moment"] / (v["inertia_x"] * v["web_thickness"])
        out["shear_stress"] = tau
        out["shear_utilization"] = tau / v["shear_strength"]
        if tau > v["shear_strength"]:
            ctx.warn("shear_exceeded", f"τ = {tau:.1f} MPa exceeds f_v.")
        slenderness = h / (v["web_thickness"] / v["web_count"])
        tau_cr = web_critical_shear(slenderness, fy)
        tau_limit = min(tau_cr, v["shear_strength"])
        tau_mean = v_ed * 1000.0 / (h * v["web_thickness"])
        capacity = tau_limit * h * v["web_thickness"]
        out.update(
            {
                "web_slenderness": slenderness,
                "critical_shear_stress": tau_cr,
                "mean_shear_stress": tau_mean,
                "web_shear_utilization": tau_mean / tau_limit,
                "shear_capacity": capacity / 1000.0,
            }
        )
        if tau_mean > tau_limit:
            ctx.warn(
                "web_shear_exceeded",
                f"The mean web shear stress {tau_mean:.1f} MPa exceeds {tau_limit:.1f} MPa (5.3.2).",
            )
    v_m = v.get("shear_with_moment")
    if v_m is not None:
        if v_ed is None:
            raise CalcError(
                "missing_input",
                "The moment and shear check needs the web data of the shear check.",
                hint="Give shear with first_moment, inertia_x, web_thickness and shear_strength.",
            )
        combined = (m / (wex * f)) ** 2 + (v_m * 1000.0 / capacity) ** 2
        out["moment_shear_utilization"] = combined
        if combined > 1.0:
            ctx.warn("moment_shear_exceeded", f"(M/M_u)² + (V/V_v)² = {combined:.2f} exceeds 1 (5.3.11).")
    if sigma > f:
        ctx.warn("strength_exceeded", f"The bending stress {sigma:.1f} MPa exceeds f.")
    if stab > f:
        ctx.warn("stability_exceeded", f"The stability check gives {stab:.1f} MPa, more than f.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength and overall stability of cold-formed members in bending (GB/T 50018 5.3, B.2.1)",
        version="1.1.0",
        summary=(
            "Bending strength, shear stress, shear buckling of the web and overall (lateral-torsional) stability of a simply supported "
            "cold-formed thin-walled beam bent about its axis of symmetry by GB/T 50018-2025 clause 5.3, with the "
            "stability factor φ_bx of B.2.1 and the coefficients ξ_1, ξ_2, μ_b of table B.2.1, plus the "
            "optional weak-axis moment and bimoment terms of 5.3.3 and 5.3.4."
        ),
        keywords=(
            "GB 50018 beam stability factor",
            "GB/T 50018-2025 beam",
            "web shear buckling cold-formed",
            "腹板剪切屈曲临界剪应力",
            "cold-formed beam lateral torsional buckling",
            "phi_bx cold-formed",
            "冷弯薄壁型钢受弯构件",
            "冷弯型钢梁整体稳定系数",
            "双力矩",
            "卷边槽钢梁",
        ),
        inputs=(
            Param("area", "Gross area A.", unit="mm**2", symbol="A", **_POS),
            Param("depth", "Section depth h.", unit="mm", symbol="h", **_POS),
            Param(
                "inertia_y", "Gross second moment of area I_y about the weak axis.", unit="mm**4", symbol="I_y", **_POS
            ),
            Param(
                "warping_constant", "Gross sectorial (warping) constant I_ω.", unit="mm**6", symbol="I_ω", hard_min=0.0
            ),
            Param("torsion_constant", "Torsion constant I_t.", unit="mm**4", symbol="I_t", **_POS),
            Param(
                "modulus_x", "Gross section modulus W_x at the compression edge.", unit="mm**3", symbol="W_x", **_POS
            ),
            Param("span", "Span l.", unit="m", symbol="l", **_POS),
            Param("load_case", "Loading and end moments, as the rows of table B.2.1.", kind="choice", choices=CASES),
            Param(
                "lateral_bracing",
                "none: no lateral restraint in the span (μ_b = 1.00); midspan: one at midspan (0.50); "
                "two_or_more: at least two at equal spacing (0.33).",
                kind="choice",
                choices=BRACING,
            ),
            Param(
                "load_offset",
                "e_a from the load point to the shear centre: negative when the load points towards the shear "
                "centre, positive when away; 0 at the shear centre.",
                unit="mm",
                symbol="e_a",
                default=0.0,
                default_reason="Load through the shear centre.",
            ),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param("moment", "Maximum moment M_x about the x-axis.", unit="kN*m", symbol="M_x", hard_min=0.0),
            Param(
                "effective_modulus",
                "Effective section modulus W_ex at the compression edge.",
                unit="mm**3",
                symbol="W_ex",
                required=False,
                **_POS,
            ),
            Param(
                "net_effective_modulus",
                "Smaller net effective section modulus W_enx.",
                unit="mm**3",
                symbol="W_enx",
                required=False,
                **_POS,
            ),
            Param(
                "moment_y",
                "Moment M_y about the y-axis (5.3.4). Optional.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "effective_modulus_y",
                "Effective section modulus W_ey at the compression edge.",
                unit="mm**3",
                symbol="W_ey",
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
            Param(
                "bimoment",
                "Bimoment B at the same section (5.3.3). Optional.",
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
            Param("shear", "Maximum shear V. Optional.", unit="kN", symbol="V", required=False, hard_min=0.0),
            Param(
                "first_moment",
                "First moment S of the area above the checked point.",
                unit="mm**3",
                symbol="S",
                required=False,
                **_POS,
            ),
            Param(
                "inertia_x",
                "Gross second moment of area I about x.",
                unit="mm**4",
                symbol="I_x",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Total web thickness t.", unit="mm", symbol="t_w", required=False, **_POS),
            Param("shear_strength", "Shear design strength f_v.", unit="MPa", symbol="f_v", required=False, **_POS),
            Param(
                "web_count",
                "Number of webs that share the total web thickness, for h/t of one web.",
                symbol="n_w",
                default=1.0,
                default_reason="A channel or Z-section has one web.",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "shear_with_moment",
                "Shear at the section of the moment M_x, for the combined check of 5.3.11. Optional.",
                unit="kN",
                symbol="V_M",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stability_factor", "φ_bx used (after the replacement above 0.7).", "1", "φ_bx"),
            Output("strength_stress", "M_x/W_enx (+ M_y/W_eny + B/W_ω).", "MPa", "σ"),
            Output("stability_stress", "M_x/(φ_bx·W_ex) (+ M_y/W_ey + B/W_ω).", "MPa", "σ_st"),
            Output("strength_utilization", "σ/f.", "1", "η_σ"),
            Output("stability_utilization", "σ_st/f.", "1", "η_st"),
            Output("shear_stress", "τ = V·S/(I·t).", "MPa", "τ"),
            Output("shear_utilization", "τ/f_v.", "1", "η_τ"),
            Output("mean_shear_stress", "Mean web shear stress V/(h·t).", "MPa", "τ_m"),
            Output("critical_shear_stress", "Critical shear stress τ_cr of the web (5.3.2).", "MPa", "τ_cr"),
            Output("web_shear_utilization", "τ_m over the smaller of τ_cr and f_v.", "1", "η_w"),
            Output("moment_shear_utilization", "(M/M_u)² + (V/V_v)² (5.3.11).", "1", "η_MV"),
            Output("shear_capacity", "Shear capacity V_v of the web.", "kN", "V_v", intermediate=True),
            Output("web_slenderness", "h/t of one web.", "1", "h/t", intermediate=True),
            Output("stability_factor_raw", "φ_bx from (B.2.1-1).", "1", "φ_bx,0", intermediate=True),
            Output("slenderness_y", "λ_y = l_0/i_y.", "1", "λ_y", intermediate=True),
            Output("effective_length", "l_0 = μ_b·l.", "mm", "l_0", intermediate=True),
            Output("xi_1", "ξ_1 from table B.2.1.", "1", "ξ_1", intermediate=True),
            Output("xi_2", "ξ_2 from table B.2.1.", "1", "ξ_2", intermediate=True),
            Output("eta", "η = 2ξ_2e_a/h.", "1", "η", intermediate=True),
            Output("zeta", "ζ.", "1", "ζ", intermediate=True),
        ),
        formulas=(
            "l_0 = μ_b·l; λ_y = l_0/i_y; ξ_1, ξ_2, μ_b from table B.2.1",
            "η = 2ξ_2e_a/h; ζ = 4I_ω/(h²I_y) + 0.156(I_t/I_y)(l_0/h)²",
            "φ_bx = 4320Ah/(λ_y²W_x)·ξ_1(√(η² + ζ) + η)·(235/f_y)",
            "φ_bx > 0.7: φ'_bx = 1.091 − 0.274/φ_bx ≤ 1.0",
            "σ = M_x/W_enx + M_y/W_eny + B/W_ω ≤ f",
            "M_x/(φ_bx·W_ex) + M_y/W_ey + B/W_ω ≤ f",
            "τ = V·S/(I·t) ≤ f_v",
            "τ_m = V/(h·t) ≤ min(τ_cr, f_v); τ_cr = 8550/(h/t)·√(f_y/235) (h/t < 100√(235/f_y)), else 855000/(h/t)²",
            "(M_x/(W_ex·f))² + (V_M/V_v)² ≤ 1; V_v = min(τ_cr, f_v)·h·t",
        ),
        assumptions=(
            "Simply supported beam, laterally simply supported at the ends and at the restraints, bent about its "
            "axis of symmetry x; B.2.1 also names point-symmetric sections.",
            "The mean web shear stress uses the depth h, as the note to figure 5.3.1 does.",
            "φ'_bx is not taken above 1.0 (CalcBasis note).",
            "W_enx defaults to W_ex, and W_ex to the gross W_x with a warning; effective moduli come from clause "
            "5.6 (G-7201).",
        ),
        limitations=(
            "Beams whose x-axis is not an axis of symmetry (B.2.2) and bending about the weak axis (B.2.3) are "
            "not covered.",
            "Web crippling under point loads (5.3.7, 5.3.9) is not covered.",
            "Members in axial compression need φ from table B.1, not reproduced here.",
        ),
        sources=(GB_50018, OWN),
        related=("mechanical/G-7201", "mechanical/G-7301", "mechanical/G-3201"),
        formula=_formula,
    )
)
