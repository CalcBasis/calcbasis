"""mechanical/G-7202 — GB 50018 strength and overall stability of cold-formed members in bending (5.3, A.2.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7202"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB 50018-2002, Technical code of cold-formed thin-wall steel structures (冷弯薄壁型钢结构技术规范)",
    publisher="Ministry of Construction of the PRC",
    license_status="method_cited",
    section="5.3.1 to 5.3.3, appendix A.2.1, expressions (5.3.1-1) to (5.3.3-2), (A.2.1-1) to (A.2.1-4), table A.2.1",
    note="Strength M/W_enx (+ M_y/W_eny) (+ B/W_ω) ≤ f; shear τ = V·S/(I·t) ≤ f_v; stability M/(φ_bx·W_ex) "
    "(+ M_y/W_ey) (+ B/W_ω) ≤ f. Simply supported beams bent about the symmetry axis x: φ_bx = 4320Ah/(λ_y²W_x)"
    "·ξ_1(√(η² + ζ) + η)·(235/f_y), η = 2ξ_2e_a/h, ζ = 4I_ω/(h²I_y) + 0.156(I_t/I_y)(l_0/h)², l_0 = μ_b·l, "
    "λ_y = l_0/i_y; φ_bx > 0.7 is replaced by 1.091 − 0.274/φ_bx. Table A.2.1 (no lateral restraint μ_b = 1.00 / "
    "one at midspan 0.50 / at least two at equal spacing 0.33): uniform load ξ_1 = 1.13/1.35/1.37, ξ_2 = "
    "0.46/0.14/0.06; central point load 1.35/1.83/1.68, 0.55/0/0.08; equal end moments, single curvature "
    "1.00/1.00/1.00; end moments M and M/2, single curvature 1.32/1.31/1.31; one end moment 1.83/1.77/1.75; end "
    "moments M and M/2, double curvature 2.39/2.13/2.03; equal end moments, double curvature 2.24/1.89/1.77; "
    "ξ_2 = 0 for the moment cases. e_a is negative when the load points towards the shear centre and positive "
    "when it points away. B = 0 and no stability check is needed when decking fixed to the compression flange "
    "prevents its lateral movement and twist. Method cited; text not reproduced. Checked against a public "
    "online copy of the text of GB 50018-2002 on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: upper limit of the beam stability factor",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="1.091 − 0.274/φ_bx exceeds 1 when φ_bx > 3.01. A stability factor above 1 would make the stability "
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
    """φ_bx by (A.2.1-1) to (A.2.1-3), before the replacement above 0.7."""
    lam = l0 / math.sqrt(iy / a)
    eta = 2.0 * xi2 * ea / h
    zeta = 4.0 * iw / (h**2 * iy) + 0.156 * it / iy * (l0 / h) ** 2
    return 4320.0 * a * h / (lam**2 * wx) * xi1 * (math.sqrt(eta**2 + zeta) + eta) * 235.0 / fy, lam, eta, zeta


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
    if sigma > f:
        ctx.warn("strength_exceeded", f"The bending stress {sigma:.1f} MPa exceeds f.")
    if stab > f:
        ctx.warn("stability_exceeded", f"The stability check gives {stab:.1f} MPa, more than f.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength and overall stability of cold-formed members in bending (GB 50018 5.3, A.2.1)",
        version="1.0.0",
        summary=(
            "Bending strength, shear stress and overall (lateral-torsional) stability of a simply supported "
            "cold-formed thin-walled beam bent about its axis of symmetry by GB 50018-2002 clause 5.3, with the "
            "stability factor φ_bx of appendix A.2.1 and the coefficients ξ_1, ξ_2, μ_b of table A.2.1, plus the "
            "optional weak-axis moment and bimoment terms of 5.3.2 and 5.3.3."
        ),
        keywords=(
            "GB 50018 beam stability factor",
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
            Param("load_case", "Loading and end moments, as the rows of table A.2.1.", kind="choice", choices=CASES),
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
                "Moment M_y about the y-axis (5.3.3). Optional.",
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
                "Bimoment B at the same section (5.3.2). Optional.",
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
        ),
        outputs=(
            Output("stability_factor", "φ_bx used (after the replacement above 0.7).", "1", "φ_bx"),
            Output("strength_stress", "M_x/W_enx (+ M_y/W_eny + B/W_ω).", "MPa", "σ"),
            Output("stability_stress", "M_x/(φ_bx·W_ex) (+ M_y/W_ey + B/W_ω).", "MPa", "σ_st"),
            Output("strength_utilization", "σ/f.", "1", "η_σ"),
            Output("stability_utilization", "σ_st/f.", "1", "η_st"),
            Output("shear_stress", "τ = V·S/(I·t).", "MPa", "τ"),
            Output("shear_utilization", "τ/f_v.", "1", "η_τ"),
            Output("stability_factor_raw", "φ_bx from (A.2.1-1).", "1", "φ_bx,0", intermediate=True),
            Output("slenderness_y", "λ_y = l_0/i_y.", "1", "λ_y", intermediate=True),
            Output("effective_length", "l_0 = μ_b·l.", "mm", "l_0", intermediate=True),
            Output("xi_1", "ξ_1 from table A.2.1.", "1", "ξ_1", intermediate=True),
            Output("xi_2", "ξ_2 from table A.2.1.", "1", "ξ_2", intermediate=True),
            Output("eta", "η = 2ξ_2e_a/h.", "1", "η", intermediate=True),
            Output("zeta", "ζ.", "1", "ζ", intermediate=True),
        ),
        formulas=(
            "l_0 = μ_b·l; λ_y = l_0/i_y; ξ_1, ξ_2, μ_b from table A.2.1",
            "η = 2ξ_2e_a/h; ζ = 4I_ω/(h²I_y) + 0.156(I_t/I_y)(l_0/h)²",
            "φ_bx = 4320Ah/(λ_y²W_x)·ξ_1(√(η² + ζ) + η)·(235/f_y)",
            "φ_bx > 0.7: φ'_bx = 1.091 − 0.274/φ_bx ≤ 1.0",
            "σ = M_x/W_enx + M_y/W_eny + B/W_ω ≤ f",
            "M_x/(φ_bx·W_ex) + M_y/W_ey + B/W_ω ≤ f",
            "τ = V·S/(I·t) ≤ f_v",
        ),
        assumptions=(
            "Simply supported beam, laterally simply supported at the ends and at the restraints, bent about its "
            "axis of symmetry x (A.2.1).",
            "φ'_bx is not taken above 1.0 (CalcBasis note).",
            "W_enx defaults to W_ex, and W_ex to the gross W_x with a warning; effective moduli come from clause "
            "5.6 (G-7201).",
        ),
        limitations=(
            "Beams whose x-axis is not an axis of symmetry (A.2.2) and bending about the weak axis (A.2.3) are "
            "not covered.",
            "Members in axial compression need φ from table A.1.1, not reproduced here.",
        ),
        sources=(GB_50018, OWN),
        related=("mechanical/G-7201", "mechanical/G-7301", "mechanical/G-3201"),
        formula=_formula,
    )
)
