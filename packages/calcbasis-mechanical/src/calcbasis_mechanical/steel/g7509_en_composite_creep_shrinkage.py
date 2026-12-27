"""mechanical/G-7509 — creep and shrinkage of composite beams by modular ratios, EN 1994-1-1 5.4.2.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7509"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
PSI_PERMANENT, PSI_SHRINKAGE, PSI_IMPOSED = 1.1, 0.55, 1.5

EN_1994 = Source(
    title="EN 1994-1-1:2004, Eurocode 4: Design of composite steel and concrete structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="5.4.2.2(2), (4), (6), (11)",
    note="n_L = n_0(1 + ψ_L·φ_t) (5.6), n_0 = E_a/E_cm, ψ_L = 1.1 for permanent loads, 0.55 for primary and "
    "secondary effects of shrinkage, 1.5 for pre-stressing by imposed deformations; for shrinkage the age at "
    "loading is generally one day. Simplification for buildings (11): concrete areas A_c replaced by A_c/n with n "
    "for E_c,eff = E_cm/2, for short- and long-term loading. φ_t comes from EN 1992-1-1 and is an input. Method "
    "cited; text not reproduced. Checked against the text of EN 1994-1-1:2004 (BS EN copy with corrigendum) on "
    "2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: transformed section, primary shrinkage moment and deflections",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Elastic transformed section with the whole slab depth h_c uncracked and concrete in the ribs neglected: "
    "A = A_a + A_c/n, I = I_a + A_a(z̄ − z_a)² + (I_c + A_c(z_c − z̄)²)/n. Primary shrinkage: N_cs = ε_cs·(E_a/n_L,S)"
    "·A_c acting at the slab centroid, M_cs = N_cs·(z_c − z̄_S), curvature M_cs/(E_a·I_S). Simply supported "
    "deflections 5wL⁴/(384E_aI) and M_cs·L²/(8E_aI_S) are elementary beam theory.",
)


def _section(aa, ia, za, ac, ic, zc, n):
    area = aa + ac / n
    zbar = (aa * za + ac / n * zc) / area
    inertia = ia + aa * (zbar - za) ** 2 + (ic + ac * (zc - zbar) ** 2) / n
    return zbar, inertia


def _formula(v, ctx):
    ea, ecm = v["steel_modulus"], v["concrete_modulus"]
    n0 = n_short = ea / ecm
    if v["method"] == "general":
        phi = v.get("creep_coefficient")
        if phi is None:
            raise CalcError(
                "missing_input",
                "The general method (5.6) needs the creep coefficient φ(t, t0).",
                hint="Enter creep_coefficient from EN 1992-1-1 3.1.4, or use method simplified_buildings.",
            )
        n_p, n_s, n_i = (n0 * (1.0 + psi * phi) for psi in (PSI_PERMANENT, PSI_SHRINKAGE, PSI_IMPOSED))
    else:
        n_short = n_p = n_s = n_i = 2.0 * n0  # (11): one ratio for short-term and long-term loading
        if v.get("shrinkage_strain") is not None:
            ctx.warn(
                "simplified_shrinkage",
                "5.4.2.2(11) covers creep only; the shrinkage effects here use the same ratio 2n_0.",
            )
    aa, ia, ha = v["steel_area"], v["steel_inertia"], v["steel_depth"]
    za = v.get("steel_centroid")
    za = ha / 2.0 if za is None else za
    if za >= ha:
        raise CalcError(
            "invalid_value",
            "The steel centroid must lie within the steel depth.",
            hint="Measure steel_centroid from the bottom of the steel section.",
        )
    b, hc = v["effective_width"], v["slab_thickness"]
    ac, ic = b * hc, b * hc**3 / 12.0
    zc = ha + v["rib_height"] + hc / 2.0
    z0, i0 = _section(aa, ia, za, ac, ic, zc, n_short)
    zp, ip = _section(aa, ia, za, ac, ic, zc, n_p)
    zs, i_s = _section(aa, ia, za, ac, ic, zc, n_s)
    out = {
        "short_term_ratio": n_short,
        "permanent_ratio": n_p,
        "shrinkage_ratio": n_s,
        "imposed_deformation_ratio": n_i,
        "short_term_inertia": i0,
        "permanent_inertia": ip,
        "shrinkage_inertia": i_s,
        "short_term_neutral_axis": z0,
        "permanent_neutral_axis": zp,
    }
    top = ha + v["rib_height"]
    if z0 > top:
        ctx.warn(
            "neutral_axis_in_slab",
            "The short-term neutral axis lies in the slab; the uncracked full-depth slab overstates the stiffness.",
        )
    eps = v.get("shrinkage_strain")
    span = v.get("span")
    if eps is not None:
        ncs = eps * (ea / n_s) * ac  # N
        mcs = ncs * (zc - zs)  # N*mm
        out["shrinkage_force"] = ncs / 1000.0
        out["shrinkage_moment"] = mcs / 1.0e6
        if span is not None:
            out["shrinkage_deflection"] = mcs * (span * 1000.0) ** 2 / (8.0 * ea * i_s)
    if span is not None:
        length = span * 1000.0
        g, q = v["permanent_load"], v["variable_load"]
        out["permanent_deflection"] = 5.0 * g * length**4 / (384.0 * ea * ip)
        out["variable_deflection"] = 5.0 * q * length**4 / (384.0 * ea * i0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Creep and shrinkage of composite beams: long-term modular ratios, section stiffness and deflection (EN 1994-1-1 5.4.2.2)",
        version="1.0.1",
        summary=(
            "Long-term modular ratios n_L = n_0(1 + ψ_L·φ_t) of EN 1994-1-1 5.4.2.2 for permanent loads (ψ_L = 1.1), "
            "shrinkage (0.55) and imposed deformations (1.5), or the simplified ratio 2E_a/E_cm for buildings. "
            "Gives the uncracked transformed second moment of area for each, the primary shrinkage force and "
            "moment, and simply supported deflections under permanent and variable loads."
        ),
        keywords=(
            "EN 1994-1-1 5.4.2.2",
            "creep modular ratio",
            "long-term modular ratio",
            "shrinkage composite beam",
            "composite beam deflection",
            "creep multiplier psi L",
            "欧标",
            "组合梁徐变",
            "组合梁收缩",
            "长期模量比",
            "组合梁长期挠度",
        ),
        inputs=(
            Param(
                "method",
                "general: n_L by (5.6) with φ_t. simplified_buildings: n = 2E_a/E_cm for short- and long-term loading "
                "(5.4.2.2(11), buildings meeting (5.1) or 5.2.2(1), not mainly for storage, not pre-stressed).",
                kind="choice",
                choices=("general", "simplified_buildings"),
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity E_a of structural steel.",
                unit="MPa",
                symbol="E_a",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6(1), referred to by EN 1994-1-1 3.3(1).",
                **_POS,
            ),
            Param(
                "concrete_modulus",
                "Secant modulus E_cm of the concrete (EN 1992-1-1 table 3.1).",
                unit="MPa",
                symbol="E_cm",
                **_POS,
            ),
            Param(
                "creep_coefficient",
                "Creep coefficient φ(t, t0) from EN 1992-1-1 3.1.4 (general method).",
                unit="1",
                symbol="φ_t",
                required=False,
                hard_min=0.0,
            ),
            Param("steel_area", "Area A_a of the steel section.", unit="mm**2", symbol="A_a", **_POS),
            Param(
                "steel_inertia", "Second moment of area I_a of the steel section.", unit="mm**4", symbol="I_a", **_POS
            ),
            Param("steel_depth", "Depth h_a of the steel section.", unit="mm", symbol="h_a", **_POS),
            Param(
                "steel_centroid",
                "Height z_a of the steel centroid above its bottom.",
                unit="mm",
                symbol="z_a",
                required=False,
                **_POS,
            ),
            Param(
                "effective_width", "Effective width b_eff of the concrete flange.", unit="mm", symbol="b_eff", **_POS
            ),
            Param(
                "slab_thickness",
                "Thickness h_c of the concrete counted in the section (above the ribs for a deck slab).",
                unit="mm",
                symbol="h_c",
                **_POS,
            ),
            Param(
                "rib_height",
                "Height h_p of the deck ribs between steel and slab (concrete in the ribs neglected).",
                unit="mm",
                symbol="h_p",
                hard_min=0.0,
                default=0.0,
                default_reason="Solid slab bearing directly on the steel.",
            ),
            Param(
                "shrinkage_strain",
                "Free shrinkage strain ε_cs of the concrete, as a positive number. Optional.",
                unit="1",
                symbol="ε_cs",
                required=False,
                hard_min=0.0,
                hard_max=0.002,
            ),
            Param("span", "Simple span L, for deflections. Optional.", unit="m", symbol="L", required=False, **_POS),
            Param(
                "permanent_load",
                "Permanent load on the composite section after the shear connection acts.",
                unit="kN/m",
                symbol="g",
                hard_min=0.0,
                default=0.0,
                default_reason="No permanent load on the composite section.",
            ),
            Param(
                "variable_load",
                "Variable (short-term) load on the composite section.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                default=0.0,
                default_reason="No variable load.",
            ),
        ),
        outputs=(
            Output("short_term_ratio", "n_0 = E_a/E_cm, or 2n_0 with simplified_buildings.", "1", "n_0"),
            Output("permanent_ratio", "n_L for permanent loads (ψ_L = 1.1), or 2n_0.", "1", "n_L,P"),
            Output("shrinkage_ratio", "n_L for shrinkage (ψ_L = 0.55), or 2n_0.", "1", "n_L,S"),
            Output(
                "imposed_deformation_ratio", "n_L for pre-stressing by imposed deformations (ψ_L = 1.5).", "1", "n_L,I"
            ),
            Output(
                "short_term_inertia", "Transformed second moment of area with the short-term ratio.", "mm**4", "I_0"
            ),
            Output("permanent_inertia", "Transformed second moment of area with n_L,P.", "mm**4", "I_L,P"),
            Output("shrinkage_inertia", "Transformed second moment of area with n_L,S.", "mm**4", "I_L,S"),
            Output(
                "short_term_neutral_axis",
                "Height of the elastic neutral axis with the short-term ratio, above the steel bottom.",
                "mm",
                "z̄_0",
            ),
            Output("permanent_neutral_axis", "Height of the elastic neutral axis with n_L,P.", "mm", "z̄_P"),
            Output("shrinkage_force", "Primary shrinkage force N_cs = ε_cs·(E_a/n_L,S)·A_c.", "kN", "N_cs"),
            Output("shrinkage_moment", "Primary shrinkage moment N_cs·(z_c − z̄_S).", "kN*m", "M_cs"),
            Output("shrinkage_deflection", "Midspan deflection from M_cs on a simple span.", "mm", "δ_cs"),
            Output("permanent_deflection", "Long-term midspan deflection under g with I_L,P.", "mm", "δ_P"),
            Output("variable_deflection", "Short-term midspan deflection under q with I_0.", "mm", "δ_Q"),
        ),
        formulas=(
            "n_0 = E_a/E_cm; n_L = n_0(1 + ψ_L·φ_t) (5.6)",
            "ψ_L = 1.1 permanent, 0.55 shrinkage, 1.5 imposed deformation",
            "simplified (buildings): n = 2E_a/E_cm, short-term and long-term",
            "A = A_a + A_c/n; z̄ = (A_a·z_a + A_c·z_c/n)/A",
            "I = I_a + A_a(z̄ − z_a)² + (I_c + A_c(z_c − z̄)²)/n",
            "N_cs = ε_cs·(E_a/n_L,S)·A_c; M_cs = N_cs·(z_c − z̄_S)",
            "δ = 5wL⁴/(384E_aI); δ_cs = M_cs·L²/(8E_aI_S)",
        ),
        assumptions=(
            "The slab is uncracked over its full counted depth h_c; concrete in deck ribs is neglected.",
            "For shrinkage the age at loading is generally one day (5.4.2.2(4)); choose φ_t accordingly.",
            "Deflections are for a simply supported beam with uniform loads and full shear connection.",
        ),
        limitations=(
            "Not for members with both flanges composite (5.4.2.2(2), (10)).",
            "Cracking (5.4.2.3), partial shear connection and secondary shrinkage effects in continuous beams are "
            "not covered.",
            "Composite columns use 6.7.3.4(2) instead.",
        ),
        sources=(EN_1994, OWN),
        related=("mechanical/G-7508", "mechanical/G-7502"),
        formula=_formula,
    )
)
