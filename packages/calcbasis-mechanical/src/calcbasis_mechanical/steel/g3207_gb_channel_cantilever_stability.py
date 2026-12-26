"""mechanical/G-3207 — overall stability factor φ_b of rolled channels and I-section cantilevers, GB 50017 C.0.3, C.0.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3205_gb_beam_stability_factor import phi_b

CALC_ID = "mechanical/G-3207"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="Appendix C, C.0.3, C.0.4 and table C.0.4; C.0.1-1, C.0.1-7 and note 1 of table C.0.1",
    note="Rolled channel, simply supported, any load and load height: φ_b = 570·b·t/(l_1·h)·ε_k². Doubly symmetric I "
    "cantilever: φ_b by C.0.1-1 with β_b from table C.0.4 and l_1 the overhang: concentrated load at the free end "
    "on the top flange 0.21 + 0.67ξ (0.60 ≤ ξ ≤ 1.24), 0.72 + 0.26ξ (1.24 < ξ ≤ 1.96), 1.17 + 0.03ξ (1.96 < ξ ≤ "
    "3.10); on the bottom flange 2.94 − 0.65ξ, 2.64 − 0.40ξ, 2.15 − 0.15ξ; uniform load on the top flange 0.62 + "
    "0.82ξ, 1.25 + 0.31ξ, 1.66 + 0.10ξ; ξ = l_1·t_1/(b_1·h). φ_b > 0.6 is replaced by φ_b' = 1.07 − 0.282/φ_b ≤ 1.0. "
    "Table C.0.4 is for a fixed support end. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)

# load case: three branches (upper limit of ξ, a, b) for β_b = a + b·ξ
BETA = {
    "end_load_top_flange": ((1.24, 0.21, 0.67), (1.96, 0.72, 0.26), (3.10, 1.17, 0.03)),
    "end_load_bottom_flange": ((1.24, 2.94, -0.65), (1.96, 2.64, -0.40), (3.10, 2.15, -0.15)),
    "uniform_load_top_flange": ((1.24, 0.62, 0.82), (1.96, 1.25, 0.31), (3.10, 1.66, 0.10)),
}


def cantilever_beta(load, xi):
    """β_b of table C.0.4 for 0.60 ≤ ξ ≤ 3.10."""
    for top, a, b in BETA[load]:
        if xi <= top + 1e-12:
            return a + b * xi
    raise ValueError(xi)


def _replace(phi):
    return min(1.0, 1.07 - 0.282 / phi) if phi > 0.6 else phi


def _need(v, names, why):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {why} needs {', '.join(missing)}. No result is returned.",
            hint="See the input descriptions.",
        )


def _formula(v, ctx):
    fy, l1, h = v["yield_strength"], v["unbraced_length"], v["depth"]
    out = {}
    if v["member"] == "channel":
        _need(v, ("flange_width", "flange_thickness"), "the channel formula C.0.3")
        elastic = 570.0 * v["flange_width"] * v["flange_thickness"] / (l1 * h) * 235.0 / fy
    else:
        _need(
            v,
            ("flange_width", "flange_thickness", "area", "section_modulus_x", "radius_of_gyration_y"),
            "the cantilever (C.0.4 with C.0.1-1)",
        )
        xi = l1 * v["flange_thickness"] / (v["flange_width"] * h)
        out["xi"] = xi
        if xi < 0.60 - 1e-12 or xi > 3.10 + 1e-12:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: ξ = {xi:.3f} is outside 0.60 to 3.10, the range of table C.0.4. No result is returned.",
                hint="ξ = l_1·t_1/(b_1·h) with l_1 the overhang.",
            )
        beta = cantilever_beta(v["load_case"], xi)
        lam = l1 / v["radius_of_gyration_y"]
        out["beta_b"] = beta
        out["slenderness_y"] = lam
        elastic = phi_b(beta, lam, v["area"], h, v["section_modulus_x"], v["flange_thickness"], 0.0, fy)
    used = _replace(elastic)
    out["stability_factor"] = used
    out["stability_factor_elastic"] = elastic
    if elastic > 0.6:
        ctx.warn("replaced", f"φ_b = {elastic:.3f} > 0.6 is replaced by φ_b' = {used:.3f} (C.0.1-7).")
    if v["moment_x"] is not None:
        _need(v, ("section_modulus_x", "design_strength"), "the stability check")
        out["utilization"] = v["moment_x"] * 1e6 / (used * v["section_modulus_x"] * v["design_strength"])
        if out["utilization"] > 1.0:
            ctx.warn("stability_exceeded", f"M_x/(φ_b·W_x·f) = {out['utilization']:.2f} > 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam stability factor φ_b of rolled channels and I-section cantilevers (GB 50017 C.0.3, C.0.4)",
        version="1.0.1",
        summary=(
            "Overall stability factor φ_b of a simply supported rolled channel (C.0.3) or of a doubly symmetric "
            "I-section cantilever with β_b from table C.0.4 (C.0.4 with C.0.1-1), replaced by φ_b' when above 0.6, "
            "and the check M_x/(φ_b·W_x·f) ≤ 1, to GB 50017 appendix C."
        ),
        keywords=(
            "channel beam stability factor phi b GB 50017",
            "cantilever beam lateral torsional buckling Chinese code",
            "GB 50017 appendix C C.0.3 C.0.4",
            "国标",
            "槽钢简支梁整体稳定系数",
            "悬臂梁整体稳定系数",
            "整体稳定",
            "附录C",
        ),
        inputs=(
            Param("member", "channel (C.0.3) or cantilever (C.0.4).", kind="choice", choices=("channel", "cantilever")),
            Param(
                "load_case",
                "Cantilever load (table C.0.4): end_load_top_flange, end_load_bottom_flange or uniform_load_top_flange.",
                kind="choice",
                choices=tuple(BETA),
                default="end_load_top_flange",
                default_reason="concentrated load at the free end on the top flange (row 1 of table C.0.4)",
            ),
            Param(
                "unbraced_length",
                "l_1: distance between lateral supports of the compression flange; the overhang for a cantilever.",
                unit="mm",
                symbol="l_1",
                **_POS,
            ),
            Param("depth", "Section depth h.", unit="mm", symbol="h", **_POS),
            Param(
                "flange_width",
                "Flange width b (channel) or b_1 (compression flange of the I section).",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Flange thickness t (mean thickness for a channel) or t_1.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param("area", "Gross area A (cantilever).", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "section_modulus_x",
                "Gross section modulus W_x about the strong axis (cantilever, and the check).",
                unit="mm**3",
                symbol="W_x",
                required=False,
                **_POS,
            ),
            Param(
                "radius_of_gyration_y",
                "Radius of gyration i_y about the weak axis (cantilever).",
                unit="mm",
                symbol="i_y",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength f_y, for ε_k² = 235/f_y.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "moment_x", "Design moment M_x, for the check.", unit="kN*m", symbol="M_x", required=False, hard_min=0.0
            ),
            Param(
                "design_strength", "Design strength f, for the check.", unit="MPa", symbol="f", required=False, **_POS
            ),
        ),
        outputs=(
            Output("stability_factor", "φ_b used (φ_b' when φ_b > 0.6).", "1", "φ_b"),
            Output("utilization", "M_x/(φ_b·W_x·f).", "1", "η"),
            Output("stability_factor_elastic", "φ_b before the replacement.", "1", "φ_b,el", intermediate=True),
            Output("xi", "ξ = l_1·t_1/(b_1·h).", "1", "ξ", intermediate=True),
            Output("beta_b", "β_b from table C.0.4.", "1", "β_b", intermediate=True),
            Output("slenderness_y", "λ_y = l_1/i_y.", "1", "λ_y", intermediate=True),
        ),
        formulas=(
            "channel: φ_b = 570·b·t/(l_1·h)·ε_k²",
            "cantilever: φ_b = β_b·(4320/λ_y²)·(A·h/W_x)·√(1 + (λ_y·t_1/(4.4h))²)·ε_k²,   λ_y = l_1/i_y",
            "β_b (table C.0.4) = a + b·ξ,   ξ = l_1·t_1/(b_1·h),   0.60 ≤ ξ ≤ 3.10",
            "φ_b > 0.6:   φ_b' = 1.07 − 0.282/φ_b ≤ 1.0;   check M_x/(φ_b·W_x·f) ≤ 1.0",
        ),
        assumptions=(
            "ε_k² = 235/f_y. The public copy of the standard that was read prints ε_k in formula C.0.1-1; ε_k² follows the "
            "other formulas of the appendix and gives the lower φ_b for grades above Q235. The cantilever is doubly symmetric, so η_b = 0 in C.0.1-1.",
            "β_b rows: end load on the top flange 0.21 + 0.67ξ, 0.72 + 0.26ξ, 1.17 + 0.03ξ; on the bottom flange "
            "2.94 − 0.65ξ, 2.64 − 0.40ξ, 2.15 − 0.15ξ; uniform load on the top flange 0.62 + 0.82ξ, 1.25 + 0.31ξ, "
            "1.66 + 0.10ξ, for ξ up to 1.24, 1.96 and 3.10.",
        ),
        limitations=(
            "Table C.0.4 assumes a fixed support end; for an overhang of an adjacent span the torsional restraint at "
            "the support must be strengthened (note 1).",
            "Rolled I beams (table C.0.2) and welded I or H beams (C.0.1, mechanical/G-3205) are separate.",
        ),
        sources=(GB_50017,),
        formula=_formula,
    )
)
