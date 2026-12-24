"""mechanical/G-7306 — GB/T 50018 simply supported wall girt: strength, shear, stability and deflection (9.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7202_gb_cold_formed_beam import BRACING, MU, XI, beam_stability_factor, web_critical_shear

CALC_ID = "mechanical/G-7306"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB/T 50018-2025, Standard for design of cold-formed steel structures (冷弯型钢结构技术标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.3.2, 5.3.4, 9.4.1 to 9.4.4, figure 5.3.4(d), B.2.1 and table B.2.1",
    note="Strength of a simply supported wall girt: σ = M_x/W_enx + M_y/W_eny + B/W_ω ≤ f (5.3.4-1), with "
    "τ_x = 3V_xmax/(4b_0t) ≤ f_v (9.4.1-1) for the vertical load q_x and τ_y = 3V_ymax/(2h_0t) ≤ f_v (9.4.1-2) "
    "for the horizontal wind q_y; b_0, h_0 between the starts of the inner bends. B may be taken as 0 for "
    "girts clad on both sides, or clad on one side with ties that stop twist on the other (9.4.2). The mean shear stress of the web also stays below τ_cr of 5.3.2. Where the "
    "detailing does not ensure overall stability: M_x/(φ_bx·W_ex) + M_y/W_ey + B/W_ω ≤ f (5.3.4-2), φ_bx by "
    "B.2 under M_x alone (9.4.3). Deflection limits (9.4.4): profiled steel sheet or corrugated iron "
    "walls, horizontal, 1/150; girts over window openings, horizontal and vertical, 1/200, and vertical "
    "deflection not over 10 mm. Method cited; text not reproduced. "
    "Checked against the text of GB/T 50018-2025 on 2026-12-23.",
)

OWN = Source(
    title="CalcBasis note: load offset, deflection and the 10 mm limit",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="When e_a is not given it is taken as −h/2: wind pressure acts through the cladding on the outer flange, "
    "which is then the compression flange, and points towards the shear centre (negative in B.2.1), the "
    "shear centre assumed at mid-depth of the web; this is the less favourable case. Give +h/2 for suction. Deflections are those of a simple span, 5·q_k·L⁴/(384·E·I), "
    "the vertical one over the distance between sag rods when given. The mean web shear stress of "
    "5.3.2 is V_ymax/(h·t) with the depth h, as in the note to figure 5.3.1.",
)

WALLS = ("cladding", "window_head")


def _formula(v, ctx):
    a, h, iy, iw, it, wx = (
        v["area"],
        v["depth"],
        v["inertia_y"],
        v["warping_constant"],
        v["torsion_constant"],
        v["modulus_x"],
    )
    fy, f, fv, t = v["yield_strength"], v["design_strength"], v["design_shear_strength"], v["thickness"]
    span = v["span"] * 1000.0
    mx, my = v["moment_x"] * 1.0e6, v["moment_y"] * 1.0e6
    b = v["bimoment"] * 1.0e9
    ww = v.get("sectorial_modulus")
    if b > 0.0 and ww is None:
        raise CalcError(
            "missing_input",
            "A bimoment B needs the sectorial modulus W_ω.",
            hint="Give sectorial_modulus, or set bimoment to 0 where 9.4.2 allows it.",
        )
    sig_b = b / ww if b > 0.0 else 0.0
    wex = v.get("effective_modulus") or wx
    wenx = v.get("net_effective_modulus") or wex
    wy = v["modulus_y"]
    wey = v.get("effective_modulus_y") or wy
    weny = v.get("net_effective_modulus_y") or wey
    sigma = mx / wenx + my / weny + sig_b
    tau_x = 3.0 * v["shear_x"] * 1000.0 / (4.0 * v["flange_height"] * t)
    tau_y = 3.0 * v["shear_y"] * 1000.0 / (2.0 * v["web_height"] * t)
    tau_cr = web_critical_shear(h / t, fy)
    tau_mean = v["shear_y"] * 1000.0 / (h * t)
    out = {
        "critical_shear_stress": tau_cr,
        "mean_shear_stress": tau_mean,
        "web_shear_utilization": tau_mean / min(tau_cr, fv),
        "warping_stress": sig_b,
        "strength_stress": sigma,
        "strength_utilization": sigma / f,
        "shear_stress_x": tau_x,
        "shear_stress_y": tau_y,
        "shear_utilization": max(tau_x, tau_y) / fv,
    }
    if sigma > f:
        ctx.warn("strength_exceeded", f"σ = {sigma:.1f} MPa exceeds f.")
    if max(tau_x, tau_y) > fv:
        ctx.warn("shear_exceeded", "A shear stress exceeds f_v.")
    if tau_mean > min(tau_cr, fv):
        ctx.warn(
            "web_shear_exceeded",
            f"The mean web shear stress {tau_mean:.1f} MPa exceeds {min(tau_cr, fv):.1f} MPa (5.3.2).",
        )
    if v["stability_ensured"] == "no":
        bracing = v["lateral_bracing"]
        xi1, xi2 = XI["uniform_load"][BRACING.index(bracing)]
        ea = v.get("load_offset")
        if ea is None:
            ea = -h / 2.0
        phi, lam, _eta, _zeta = beam_stability_factor(a, h, iy, iw, it, wx, MU[bracing] * span, xi1, xi2, ea, fy)
        phi_used = min(1.091 - 0.274 / phi, 1.0) if phi > 0.7 else phi
        stab = mx / (phi_used * wex) + my / wey + sig_b
        out.update(
            {
                "load_offset_used": ea,
                "slenderness_y": lam,
                "stability_factor_raw": phi,
                "stability_factor": phi_used,
                "stability_stress": stab,
                "stability_utilization": stab / f,
            }
        )
        if stab > f:
            ctx.warn("stability_exceeded", f"The stability check gives {stab:.1f} MPa, more than f.")
    e = v["elastic_modulus"]
    window = v["wall"] == "window_head"
    qh = v.get("service_load_horizontal")
    if qh is not None:
        ix = v.get("inertia_x")
        if ix is None:
            raise CalcError(
                "missing_input",
                "The horizontal deflection check needs I_x.",
                hint="Give inertia_x, or leave service_load_horizontal out.",
            )
        dh = 5.0 * qh * span**4 / (384.0 * e * ix)
        lim_h = span / (200.0 if window else 150.0)
        out.update({"deflection_horizontal": dh, "deflection_limit_horizontal": lim_h})
        if dh > lim_h:
            ctx.warn("deflection_exceeded", f"Horizontal δ = {dh:.1f} mm exceeds {lim_h:.1f} mm.")
    qv = v.get("service_load_vertical")
    if qv is not None:
        lv = (v.get("vertical_span") or v["span"]) * 1000.0
        dv = 5.0 * qv * lv**4 / (384.0 * e * iy)
        out["deflection_vertical"] = dv
        if window:
            lim_v = min(lv / 200.0, 10.0)
            out["deflection_limit_vertical"] = lim_v
            if dv > lim_v:
                ctx.warn("deflection_exceeded", f"Vertical δ = {dv:.1f} mm exceeds {lim_v:.1f} mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed wall girt: biaxial bending, shear, stability and deflection (GB/T 50018 9.4)",
        version="1.1.0",
        summary=(
            "Checks a simply supported cold-formed wall girt by GB/T 50018-2025 clause 9.4: biaxial bending with an "
            "optional bimoment (5.3.4-1), the shear stresses of 9.4.1 for the vertical load and the wind, shear "
            "buckling of the web (5.3.2), overall stability by (5.3.4-2) with φ_bx under M_x alone where the cladding "
            "does not ensure it (9.4.3), and the deflection limits of 9.4.4."
        ),
        keywords=(
            "GB 50018 wall girt",
            "GB/T 50018-2025 wall girt",
            "cold-formed girt wind",
            "side rail design",
            "墙梁",
            "墙梁强度",
            "墙梁整体稳定",
            "窗顶墙梁挠度",
            "冷弯薄壁型钢墙梁",
        ),
        inputs=(
            Param("span", "Girt span L.", unit="m", symbol="L", **_POS),
            Param(
                "moment_x",
                "Design moment M_x about the strong axis (from the wind q_y).",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "moment_y",
                "Design moment M_y about the weak axis (from the vertical load q_x).",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
            ),
            Param(
                "shear_x", "Largest shear V_xmax from the vertical load q_x.", unit="kN", symbol="V_xmax", hard_min=0.0
            ),
            Param("shear_y", "Largest shear V_ymax from the wind q_y.", unit="kN", symbol="V_ymax", hard_min=0.0),
            Param(
                "bimoment",
                "Bimoment B at the same section (B.3).",
                unit="kN*m**2",
                symbol="B",
                default=0.0,
                default_reason="9.4.2 allows B = 0 for girts clad on both sides, or on one side with anti-twist ties.",
                hard_min=0.0,
            ),
            Param(
                "sectorial_modulus",
                "Gross sectorial modulus W_ω at the checked point.",
                unit="mm**4",
                symbol="W_ω",
                required=False,
                **_POS,
            ),
            Param("thickness", "Wall thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "flange_height", "b_0, flange between the starts of the inner bends.", unit="mm", symbol="b_0", **_POS
            ),
            Param("web_height", "h_0, web between the starts of the inner bends.", unit="mm", symbol="h_0", **_POS),
            Param("area", "Gross area A.", unit="mm**2", symbol="A", **_POS),
            Param("depth", "Section depth h (web).", unit="mm", symbol="h", **_POS),
            Param("inertia_y", "Gross second moment of area I_y (weak axis).", unit="mm**4", symbol="I_y", **_POS),
            Param("warping_constant", "Gross sectorial constant I_ω.", unit="mm**6", symbol="I_ω", hard_min=0.0),
            Param("torsion_constant", "Torsion constant I_t.", unit="mm**4", symbol="I_t", **_POS),
            Param(
                "modulus_x", "Gross section modulus W_x at the compression edge.", unit="mm**3", symbol="W_x", **_POS
            ),
            Param("modulus_y", "Gross section modulus W_y.", unit="mm**3", symbol="W_y", **_POS),
            Param(
                "effective_modulus",
                "Effective modulus W_ex at the compression edge.",
                unit="mm**3",
                symbol="W_ex",
                required=False,
                **_POS,
            ),
            Param(
                "net_effective_modulus",
                "Net effective modulus W_enx.",
                unit="mm**3",
                symbol="W_enx",
                required=False,
                **_POS,
            ),
            Param(
                "effective_modulus_y", "Effective modulus W_ey.", unit="mm**3", symbol="W_ey", required=False, **_POS
            ),
            Param(
                "net_effective_modulus_y",
                "Net effective modulus W_eny.",
                unit="mm**3",
                symbol="W_eny",
                required=False,
                **_POS,
            ),
            Param(
                "stability_ensured",
                "yes when the cladding and ties ensure overall stability; no to add the check of 9.4.3.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="The usual case of cladding fixed to the girt.",
            ),
            Param(
                "lateral_bracing",
                "Restraints of the compression flange in the span: none, midspan or two_or_more.",
                kind="choice",
                choices=BRACING,
                default="none",
                default_reason="No sag rods or struts assumed.",
            ),
            Param(
                "load_offset",
                "e_a, wind load point to shear centre; negative when it points towards it (pressure), positive away (suction).",
                unit="mm",
                symbol="e_a",
                required=False,
            ),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param("design_shear_strength", "Design shear strength f_v.", unit="MPa", symbol="f_v", **_POS),
            Param(
                "wall",
                "cladding: profiled sheet or corrugated iron wall (horizontal L/150); window_head: girt over a window "
                "(horizontal and vertical L/200, vertical ≤ 10 mm).",
                kind="choice",
                choices=WALLS,
                default="cladding",
                default_reason="An ordinary girt.",
            ),
            Param(
                "service_load_horizontal",
                "Characteristic wind q_k,y for deflection. Optional.",
                unit="kN/m",
                symbol="q_k,y",
                required=False,
                **_POS,
            ),
            Param("inertia_x", "Second moment of area I_x.", unit="mm**4", symbol="I_x", required=False, **_POS),
            Param(
                "service_load_vertical",
                "Characteristic vertical load q_k,x for deflection. Optional.",
                unit="kN/m",
                symbol="q_k,x",
                required=False,
                **_POS,
            ),
            Param(
                "vertical_span",
                "Span for the vertical deflection (between sag rods). Defaults to L.",
                unit="m",
                symbol="L_v",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB/T 50018 table 4.2.8 value.",
                **_POS,
            ),
        ),
        outputs=(
            Output("strength_stress", "M_x/W_enx + M_y/W_eny + B/W_ω.", "MPa", "σ"),
            Output("strength_utilization", "σ/f.", "1", "η_σ"),
            Output("shear_stress_x", "τ_x = 3V_xmax/(4b_0t).", "MPa", "τ_x"),
            Output("shear_stress_y", "τ_y = 3V_ymax/(2h_0t).", "MPa", "τ_y"),
            Output("shear_utilization", "max(τ_x, τ_y)/f_v.", "1", "η_τ"),
            Output("mean_shear_stress", "Mean web shear stress V_ymax/(h·t).", "MPa", "τ_m"),
            Output("critical_shear_stress", "Critical shear stress τ_cr of the web (5.3.2).", "MPa", "τ_cr"),
            Output("web_shear_utilization", "τ_m over the smaller of τ_cr and f_v.", "1", "η_w"),
            Output("stability_stress", "M_x/(φ_bx·W_ex) + M_y/W_ey + B/W_ω.", "MPa", "σ_st"),
            Output("stability_utilization", "σ_st/f.", "1", "η_st"),
            Output("stability_factor", "φ_bx used.", "1", "φ_bx"),
            Output("deflection_horizontal", "Horizontal deflection.", "mm", "δ_h"),
            Output("deflection_limit_horizontal", "L/150 or L/200.", "mm", "δ_h,lim"),
            Output("deflection_vertical", "Vertical deflection.", "mm", "δ_v"),
            Output("deflection_limit_vertical", "min(L_v/200, 10 mm), window girts.", "mm", "δ_v,lim"),
            Output("warping_stress", "B/W_ω.", "MPa", "σ_ω", intermediate=True),
            Output("stability_factor_raw", "φ_bx from (B.2.1-1).", "1", "φ_bx,0", intermediate=True),
            Output("load_offset_used", "e_a used.", "mm", "e_a", intermediate=True),
            Output("slenderness_y", "λ_y = μ_b·L/i_y.", "1", "λ_y", intermediate=True),
        ),
        formulas=(
            "σ = M_x/W_enx + M_y/W_eny + B/W_ω ≤ f (5.3.4-1)",
            "τ_x = 3V_xmax/(4b_0t) ≤ f_v; τ_y = 3V_ymax/(2h_0t) ≤ f_v (9.4.1)",
            "τ_m = V_ymax/(h·t) ≤ min(τ_cr, f_v); τ_cr = 8550/(h/t)·√(f_y/235) (h/t < 100√(235/f_y)), else 855000/(h/t)²",
            "M_x/(φ_bx·W_ex) + M_y/W_ey + B/W_ω ≤ f (5.3.4-2), φ_bx under M_x alone",
            "δ = 5q_kL⁴/(384EI) ≤ L/150 or L/200; vertical ≤ 10 mm over windows (9.4.4)",
        ),
        assumptions=(
            "Axes as in GB/T 50018 figure 5.3.4(d): web horizontal, x the strong axis; the wind q_y bends it about x, "
            "the vertical load q_x about y.",
            "Moments, shears and the bimoment are entered by the user; appendix B.3 gives the bimoment.",
            "φ_bx for a uniform load, e_a defaulting to −h/2 for wind pressure (CalcBasis note); φ'_bx is not taken above 1.0.",
            "Effective moduli default to the gross ones; use G-7201 for slender elements.",
        ),
        limitations=(
            "Simple spans only; continuous girts are not covered.",
            "The 10 mm vertical limit is applied to window girts only, where 9.4.4 prints it.",
        ),
        sources=(GB_50018, OWN),
        related=("mechanical/G-7302", "mechanical/G-7202", "mechanical/G-7201"),
        formula=_formula,
    )
)
