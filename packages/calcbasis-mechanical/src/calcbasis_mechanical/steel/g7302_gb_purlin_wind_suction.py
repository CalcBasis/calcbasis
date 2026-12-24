"""mechanical/G-7302 — GB/T 50018 solid-web purlin: strength, stability under wind suction and deflection (9.1, 9.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7202_gb_cold_formed_beam import BRACING, MU, XI, beam_stability_factor

CALC_ID = "mechanical/G-7302"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB/T 50018-2025, Standard for design of cold-formed steel structures (冷弯型钢结构技术标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="9.1.3, 9.1.10, 9.2.1, 9.3.3, expressions (9.2.1-1) to (9.2.1-4), B.2.1 and table B.2.1",
    note="Solid-web purlins whose roof prevents lateral buckling and twist: σ = M_x/W_enx + M_y/W_eny ≤ f "
    "(9.2.1-1). Where the roof does not: M_x/(φ_bx·W_ex) + M_y/W_ey ≤ f (9.2.1-2). Under wind suction, bottom flange "
    "in compression, with the gross modulus W_x and without M_y: M_x/(0.9φ_bx·W_x) ≤ f (9.2.1-3) when the roof stops "
    "the top flange from moving sideways and twisting, and also for C purlins when it does not; M_x/(0.72φ_bx·W_x) "
    "≤ f (9.2.1-4) for Z purlins when it does not. φ_bx by B.2.1 with ξ_1, ξ_2, μ_b of table B.2.1 "
    "(uniform load; sag rods or struts as lateral restraints). Deflection normal to the roof: 1/150 for "
    "corrugated iron, 1/200 for profiled steel sheet, steel-mesh cement tiles and other cement tiles (9.1.10). "
    "Purlins of 4 m to 6 m should have a sag rod or strut at midspan, longer ones at the third points, not more than "
    "3 m apart (9.3.3). Method cited; text not reproduced. Checked against the text of GB/T 50018-2025 on 2026-12-23.",
)

OWN = Source(
    title="CalcBasis note: default load offset and simple-span deflection",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Wind suction acts on the top flange and points away from the shear centre, so e_a is positive; when it "
    "is not given it is taken as h/2, the shear centre assumed at mid-depth (exact for Z-sections, approximate "
    "for channels). Deflection of a simple span 5·q_k·L⁴/(384·E·I_x).",
)

SHAPES = {"channel": 0.90, "zed": 0.72}
ROOFS = {"corrugated_iron": 150.0, "profiled_sheet_or_tiles": 200.0}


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
    span = v["span"] * 1000.0
    bracing = v["lateral_bracing"]
    wex = v.get("effective_modulus") or wx
    wenx = v.get("net_effective_modulus") or wex
    wy = v["modulus_y"]
    wey = v.get("effective_modulus_y") or wy
    weny = v.get("net_effective_modulus_y") or wey
    mx, my = v["moment_x"] * 1.0e6, v["moment_y"] * 1.0e6
    out = {}
    sigma = mx / wenx + my / weny
    out["strength_stress"] = sigma
    out["strength_utilization"] = sigma / f
    if sigma > f:
        ctx.warn("strength_exceeded", f"σ = {sigma:.1f} MPa exceeds f.")
    if v["check"] in ("wind_suction", "unrestrained"):
        xi1, xi2 = XI["uniform_load"][BRACING.index(bracing)]
        ea = v.get("load_offset")
        if ea is None:
            ea = h / 2.0
        phi, lam, _eta, _zeta = beam_stability_factor(a, h, iy, iw, it, wx, MU[bracing] * span, xi1, xi2, ea, fy)
        phi_used = min(1.091 - 0.274 / phi, 1.0) if phi > 0.7 else phi
        out.update(
            {
                "load_offset_used": ea,
                "xi_1": xi1,
                "xi_2": xi2,
                "slenderness_y": lam,
                "stability_factor_raw": phi,
                "stability_factor": phi_used,
            }
        )
        if v["check"] == "wind_suction":
            factor = 0.90 if v["roof_restraint"] == "yes" else SHAPES[v["section_shape"]]
            stab = mx / (factor * phi_used * wx)
            out["suction_factor"] = factor
        else:
            stab = mx / (phi_used * wex) + my / wey
        out["stability_stress"] = stab
        out["stability_utilization"] = stab / f
        if stab > f:
            ctx.warn("stability_exceeded", f"The stability check gives {stab:.1f} MPa, more than f.")
    if span > 6000.0 and bracing != "two_or_more":
        ctx.warn("sag_rods_required", "Purlins longer than 6 m need sag rods or struts at the third points (9.3.3).")
    elif span >= 4000.0 and bracing == "none":
        ctx.warn("sag_rods_required", "Purlins of 4 m to 6 m should have a sag rod or strut at midspan (9.3.3).")
    qk = v.get("service_load")
    if qk is not None:
        ix = v.get("inertia_x")
        if ix is None:
            raise CalcError(
                "missing_input",
                "The deflection check needs I_x.",
                hint="Give inertia_x, or leave service_load out.",
            )
        delta = 5.0 * qk * span**4 / (384.0 * v["elastic_modulus"] * ix)
        limit = span / ROOFS[v["roof"]]
        out.update({"deflection": delta, "deflection_limit": limit})
        if delta > limit:
            ctx.warn("deflection_exceeded", f"δ = {delta:.1f} mm exceeds L/{ROOFS[v['roof']]:.0f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed purlin under gravity and wind suction: strength, stability and deflection (GB/T 50018 9.2)",
        version="2.0.0",
        summary=(
            "Checks a simply supported solid-web cold-formed purlin by GB/T 50018-2025 clauses 9.1 and 9.2: strength under "
            "biaxial bending (9.2.1-1), overall stability when the roof does not restrain it (9.2.1-2) or when wind "
            "suction puts the bottom flange in compression (9.2.1-3, 9.2.1-4) with φ_bx from B.2.1, and "
            "the deflection limits of 9.1.10."
        ),
        keywords=(
            "GB 50018 purlin wind suction",
            "GB/T 50018-2025 purlin",
            "purlin bottom flange compression",
            "cold-formed purlin stability",
            "檩条",
            "风吸力",
            "檩条下翼缘受压",
            "冷弯薄壁型钢檩条",
            "檩条容许挠度",
        ),
        inputs=(
            Param(
                "check",
                "restrained: roof prevents lateral buckling and twist (strength only); unrestrained: roof does "
                "not; wind_suction: suction puts the bottom flange in compression.",
                kind="choice",
                choices=("restrained", "unrestrained", "wind_suction"),
            ),
            Param(
                "section_shape",
                "channel (C purlin) or zed (Z purlin). It matters under wind suction when the roof does not restrain "
                "the top flange.",
                kind="choice",
                choices=tuple(SHAPES),
                default="zed",
                default_reason="The stricter case: 0.72 instead of 0.9 in (9.2.1-4).",
            ),
            Param(
                "roof_restraint",
                "yes when the roof stops the top flange from moving sideways and twisting (9.1.3), no when it does "
                "not. Used under wind suction.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="The stricter case; 9.1.3 lists the roofs that count as restraint.",
            ),
            Param("span", "Purlin span L.", unit="m", symbol="L", **_POS),
            Param("moment_x", "Design moment M_x normal to the roof.", unit="kN*m", symbol="M_x", hard_min=0.0),
            Param(
                "moment_y",
                "Design moment M_y parallel to the roof.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="No load component parallel to the roof.",
                hard_min=0.0,
            ),
            Param("area", "Gross area A.", unit="mm**2", symbol="A", **_POS),
            Param("depth", "Section depth h.", unit="mm", symbol="h", **_POS),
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
                "lateral_bracing",
                "Restraints of the compression flange in the span: none, midspan (one row of sag rods or struts) "
                "or two_or_more (equally spaced).",
                kind="choice",
                choices=BRACING,
            ),
            Param(
                "load_offset",
                "e_a, load point to shear centre; positive when the load points away from the shear centre.",
                unit="mm",
                symbol="e_a",
                required=False,
            ),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
            Param(
                "service_load",
                "Characteristic load q_k normal to the roof, for deflection. Optional.",
                unit="kN/m",
                symbol="q_k",
                required=False,
                **_POS,
            ),
            Param("inertia_x", "Second moment of area I_x.", unit="mm**4", symbol="I_x", required=False, **_POS),
            Param(
                "roof",
                "corrugated_iron (L/150) or profiled_sheet_or_tiles (L/200).",
                kind="choice",
                choices=tuple(ROOFS),
                default="profiled_sheet_or_tiles",
                default_reason="Profiled steel sheet is the usual roofing.",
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
            Output("strength_stress", "M_x/W_enx + M_y/W_eny.", "MPa", "σ"),
            Output("strength_utilization", "σ/f.", "1", "η_σ"),
            Output("stability_stress", "Left side of (9.2.1-2), (9.2.1-3) or (9.2.1-4).", "MPa", "σ_st"),
            Output("stability_utilization", "σ_st/f.", "1", "η_st"),
            Output("stability_factor", "φ_bx used.", "1", "φ_bx"),
            Output("suction_factor", "0.9 or 0.72 under wind suction.", "1", "c_s"),
            Output("deflection", "Deflection normal to the roof.", "mm", "δ"),
            Output("deflection_limit", "L/150 or L/200.", "mm", "δ_lim"),
            Output("stability_factor_raw", "φ_bx from (B.2.1-1).", "1", "φ_bx,0", intermediate=True),
            Output("load_offset_used", "e_a used.", "mm", "e_a", intermediate=True),
            Output("slenderness_y", "λ_y = μ_b·L/i_y.", "1", "λ_y", intermediate=True),
            Output("xi_1", "ξ_1, uniform load.", "1", "ξ_1", intermediate=True),
            Output("xi_2", "ξ_2, uniform load.", "1", "ξ_2", intermediate=True),
        ),
        formulas=(
            "σ = M_x/W_enx + M_y/W_eny ≤ f (9.2.1-1)",
            "unrestrained: M_x/(φ_bx·W_ex) + M_y/W_ey ≤ f (9.2.1-2)",
            "wind suction: M_x/(c_s·φ_bx·W_x) ≤ f; c_s = 0.9 (9.2.1-3), 0.72 for Z purlins without roof restraint (9.2.1-4)",
            "φ_bx by (B.2.1-1) to (B.2.1-5), uniform load, μ_b = 1.0, 0.5 or 0.33",
            "δ = 5q_kL⁴/(384EI_x) ≤ L/150 or L/200 (9.1.10)",
        ),
        assumptions=(
            "Simply supported purlin under uniform load; moments are entered by the user (G-7301 gives them for "
            "sag rods).",
            "e_a defaults to +h/2 (load on the top flange, pointing away from the shear centre at mid-depth), a "
            "CalcBasis note.",
            "Effective moduli default to the gross ones; use G-7201 for slender elements.",
            "φ'_bx is not taken above 1.0, as in G-7202.",
            "Under wind suction M_y does not enter the stability check, as (9.2.1-3) and (9.2.1-4) print it; the "
            "strength check still adds it.",
        ),
        limitations=(
            "Lattice purlins (9.2.2 to 9.2.5) need φ from table B.1 and are not covered.",
            "Shear and web crippling (5.3.2, 5.3.9) are not checked here; G-7202 has the shear check.",
            "The bimoment from eccentric loads is not added; clause 9.2.1 has no term for it.",
        ),
        sources=(GB_50018, OWN),
        related=("mechanical/G-7301", "mechanical/G-7202", "mechanical/G-7201"),
        formula=_formula,
    )
)
