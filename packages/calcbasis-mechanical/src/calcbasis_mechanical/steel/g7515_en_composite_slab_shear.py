"""mechanical/G-7515 — longitudinal shear of composite slabs, m-k and partial connection methods, EN 1994-1-1 9.7.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7515"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SPAN_FACTOR = {"simple": 1.0, "continuous_internal": 0.8, "continuous_external": 0.9}

EN_1994 = Source(
    title="EN 1994-1-1:2004, Eurocode 4: Design of composite steel and concrete structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="9.7.2(5), (6), figures 9.5 and 9.6, expressions (9.5), (9.6); 9.7.3(1) to (9), expressions (9.7) to (9.9)",
    note="m-k method: V_l,Rd = b·d_p/γ_Vs·(m·A_p/(b·L_s) + k) (9.7), γ_Vs = 1.25 recommended; L_s = L/4 for a "
    "uniform load over the span, the distance to the nearest support for two equal symmetric point loads; an "
    "equivalent isostatic span 0.8L (internal) or 0.9L (external) may be used for continuous slabs. Partial "
    "connection method: N_c = τ_u,Rd·b·L_x ≤ N_cf (9.8), increased by μ·R_Ed with μ = 0.5 recommended; "
    "z = h − 0.5x_pl − e_p + (e_p − e)·N_c/(A_pe·f_yp,d) (9.9); M_pr = 1.25M_pa(1 − N_c/(A_pe·f_yp,d)) ≤ M_pa (9.6). "
    "m, k and τ_u,Rd come from slab tests (annex B). Method cited; text not reproduced. Checked against the text "
    "of EN 1994-1-1:2004 (BS EN copy with corrigendum) on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: plastic stress blocks of figures 9.5 and 9.6",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="N_cf = min(A_pe·f_yp,d, 0.85f_cd·b·h_c). When N_c reaches A_pe·f_yp,d the neutral axis is above the "
    "sheeting (figure 9.5): x = A_pe·f_yp,d/(0.85f_cd·b), M_Rd = A_pe·f_yp,d·(d_p − x/2), d_p = h − e. Otherwise "
    "(figure 9.6) x_pl = N_c/(0.85f_cd·b) and M_Rd = N_c·z + M_pr with (9.9) and (9.6) using N_c.",
)


def _need(v, names, method):
    missing = [n for n in names if v.get(n) is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"The {method} method needs: {', '.join(missing)}.",
            hint="Enter the listed inputs or choose the other method.",
        )


def _mk(v, ctx):
    _need(v, ("effective_depth", "sheet_area", "m_factor", "k_factor"), "m-k")
    case = v["load_case"]
    if case == "uniform":
        _need(v, ("span",), "m-k (uniform load)")
        ls = SPAN_FACTOR[v["span_type"]] * v["span"] * 1000.0 / 4.0
    else:
        _need(v, ("shear_span",), "m-k")
        ls = v["shear_span"]
    b, dp = v["width"], v["effective_depth"]
    vrd = b * dp / v["gamma_vs"] * (v["m_factor"] * v["sheet_area"] / (b * ls) + v["k_factor"])
    out = {"shear_span": ls, "shear_resistance": vrd / 1000.0}
    if v.get("design_shear") is not None:
        out["utilization"] = v["design_shear"] * 1000.0 / vrd
        if out["utilization"] > 1.0:
            ctx.warn("resistance_exceeded", f"V_Ed is {out['utilization']:.2f} times V_l,Rd.")
    return out


def _partial(v, ctx):
    _need(
        v,
        (
            "overall_depth",
            "concrete_depth",
            "effective_area",
            "sheet_yield",
            "concrete_strength",
            "sheet_centroid",
            "sheet_neutral_axis",
            "sheet_moment",
            "shear_strength",
            "distance_to_support",
        ),
        "partial connection",
    )
    b, h, hc = v["width"], v["overall_depth"], v["concrete_depth"]
    np_ = v["effective_area"] * v["sheet_yield"]  # N
    fc = 0.85 * v["concrete_strength"]
    e, ep, mpa = v["sheet_centroid"], v["sheet_neutral_axis"], v["sheet_moment"] * 1.0e6
    if hc >= h or e >= h:
        raise CalcError(
            "invalid_value",
            "The concrete depth above the ribs and the sheet centroid must be less than the overall depth.",
            hint="h is the overall slab depth; h_c the concrete above the ribs; e and e_p are measured from the bottom.",
        )
    ncf = min(np_, fc * b * hc)
    nc = min(
        v["shear_strength"] * b * v["distance_to_support"] + v["friction_factor"] * v["support_reaction"] * 1000.0, ncf
    )
    if nc >= np_:
        x = np_ / (fc * b)
        z = h - e - 0.5 * x
        mpr = 0.0
        mrd = np_ * z
    else:
        x = nc / (fc * b)
        z = h - 0.5 * x - ep + (ep - e) * nc / np_
        mpr = min(1.25 * mpa * (1.0 - nc / np_), mpa)
        mrd = nc * z + mpr
    out = {
        "full_compression": ncf / 1000.0,
        "compression_force": nc / 1000.0,
        "connection_degree": nc / ncf,
        "compression_depth": x,
        "lever_arm": z,
        "reduced_sheet_moment": mpr / 1.0e6,
        "moment_resistance": mrd / 1.0e6,
    }
    if v.get("design_moment") is not None:
        out["utilization"] = v["design_moment"] * 1.0e6 / mrd
        if out["utilization"] > 1.0:
            ctx.warn("resistance_exceeded", f"M_Ed is {out['utilization']:.2f} times M_Rd at this section.")
    return out


def _formula(v, ctx):
    if v["method"] == "m_k":
        return _mk(v, ctx)
    return _partial(v, ctx)


register(
    Calculation(
        id=CALC_ID,
        name="Longitudinal shear of composite slabs: m-k method and partial connection method (EN 1994-1-1 9.7.3)",
        version="1.0.0",
        summary=(
            "Longitudinal shear resistance of a composite slab with profiled steel sheeting by EN 1994-1-1 9.7.3. "
            "The m-k method gives the design shear resistance V_l,Rd from the test factors m and k and the shear "
            "span. The partial connection method gives the compressive force N_c = τ_u,Rd·b·L_x + μR_Ed and the "
            "moment resistance at a section a distance L_x from the support, with the stress blocks of 9.7.2."
        ),
        keywords=(
            "EN 1994-1-1 9.7.3",
            "composite slab longitudinal shear",
            "m-k method",
            "partial connection method",
            "shear bond",
            "profiled steel sheeting",
            "欧标",
            "组合楼板",
            "纵向剪切",
            "m-k 法",
            "部分连接法",
            "压型钢板",
        ),
        inputs=(
            Param(
                "method",
                "m_k: m-k method (9.7.3(4), (5)). partial_connection: partial connection method (9.7.3(7) to (9)), "
                "only for slabs with ductile longitudinal shear behaviour.",
                kind="choice",
                choices=("m_k", "partial_connection"),
            ),
            Param("width", "Slab width b considered.", unit="mm", symbol="b", **_POS),
            Param(
                "effective_depth",
                "Depth d_p from the slab top to the sheet centroid (m-k).",
                unit="mm",
                symbol="d_p",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_area",
                "Nominal cross-section A_p of the sheeting in the width b (m-k).",
                unit="mm**2",
                symbol="A_p",
                required=False,
                **_POS,
            ),
            Param(
                "m_factor",
                "Design value of the test factor m (m-k).",
                unit="MPa",
                symbol="m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "k_factor",
                "Design value of the test factor k (m-k).",
                unit="MPa",
                symbol="k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "load_case",
                "uniform: L_s = L/4. other: enter the shear span L_s (distance to the support for two symmetric "
                "point loads, or maximum moment over the larger support shear) (m-k).",
                kind="choice",
                choices=("uniform", "other"),
                default="uniform",
                default_reason="A uniform load over the span is the usual floor case.",
            ),
            Param(
                "span_type",
                "simple span L, or continuous slab designed on the equivalent isostatic span 0.8L (internal) or 0.9L "
                "(external) (m-k, uniform load).",
                kind="choice",
                choices=("simple", "continuous_internal", "continuous_external"),
                default="simple",
                default_reason="Simply supported span.",
            ),
            Param("span", "Span L (m-k, uniform load).", unit="m", symbol="L", required=False, **_POS),
            Param(
                "shear_span", "Shear span L_s (m-k, other loading).", unit="mm", symbol="L_s", required=False, **_POS
            ),
            Param(
                "gamma_vs",
                "Partial factor γ_Vs.",
                unit="1",
                symbol="γ_Vs",
                default=1.25,
                default_reason="Recommended value in 9.7.3(4) Note 1 and 9.7.3(8) Note 1.",
                **_POS,
            ),
            Param(
                "design_shear",
                "Design vertical shear V_Ed in the width b (m-k). Optional.",
                unit="kN",
                symbol="V_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "overall_depth",
                "Overall slab depth h (partial connection).",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_depth",
                "Concrete depth h_c above the ribs (partial connection).",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param(
                "effective_area",
                "Effective area A_pe of the sheeting in the width b (partial connection).",
                unit="mm**2",
                symbol="A_pe",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_yield",
                "Design yield strength f_yp,d of the sheeting (partial connection).",
                unit="MPa",
                symbol="f_yp,d",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Design compressive strength f_cd of the concrete (partial connection).",
                unit="MPa",
                symbol="f_cd",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_centroid",
                "Height e of the sheet centroid above the slab bottom (partial connection).",
                unit="mm",
                symbol="e",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_neutral_axis",
                "Height e_p of the plastic neutral axis of the sheet above the slab bottom (partial connection).",
                unit="mm",
                symbol="e_p",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_moment",
                "Design plastic moment M_pa of the effective sheeting in the width b (partial connection).",
                unit="kN*m",
                symbol="M_pa",
                required=False,
                **_POS,
            ),
            Param(
                "shear_strength",
                "Design shear strength τ_u,Rd from tests (partial connection).",
                unit="MPa",
                symbol="τ_u,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "distance_to_support",
                "Distance L_x of the section from the nearest support (partial connection).",
                unit="mm",
                symbol="L_x",
                required=False,
                **_POS,
            ),
            Param(
                "support_reaction",
                "Support reaction R_Ed that may add μ·R_Ed to N_c, if τ_u,Rd was found allowing for it (partial connection).",
                unit="kN",
                symbol="R_Ed",
                hard_min=0.0,
                default=0.0,
                default_reason="No allowance for the support reaction.",
            ),
            Param(
                "friction_factor",
                "Nominal factor μ for the support reaction.",
                unit="1",
                symbol="μ",
                hard_min=0.0,
                default=0.5,
                default_reason="Recommended value in 9.7.3(9) Note.",
            ),
            Param(
                "design_moment",
                "Design moment M_Ed at the section (partial connection). Optional.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear_span", "Shear span L_s used in (9.7).", "mm", "L_s"),
            Output("shear_resistance", "Design longitudinal shear resistance V_l,Rd (9.7).", "kN", "V_l,Rd"),
            Output("full_compression", "N_cf for full shear connection.", "kN", "N_cf"),
            Output("compression_force", "N_c = τ_u,Rd·b·L_x + μR_Ed ≤ N_cf (9.8).", "kN", "N_c"),
            Output("connection_degree", "N_c/N_cf.", "1", "η"),
            Output("compression_depth", "Depth x_pl of the concrete stress block.", "mm", "x_pl"),
            Output("lever_arm", "Lever arm z.", "mm", "z"),
            Output("reduced_sheet_moment", "Reduced plastic moment M_pr of the sheeting (9.6).", "kN*m", "M_pr"),
            Output("moment_resistance", "Design moment resistance M_Rd at the section.", "kN*m", "M_Rd"),
            Output("utilization", "V_Ed/V_l,Rd or M_Ed/M_Rd.", "1"),
        ),
        formulas=(
            "V_l,Rd = b·d_p/γ_Vs·(m·A_p/(b·L_s) + k) (9.7)",
            "L_s = L/4 (uniform; L → 0.8L or 0.9L if continuous)",
            "N_cf = min(A_pe·f_yp,d, 0.85f_cd·b·h_c)",
            "N_c = τ_u,Rd·b·L_x + μ·R_Ed ≤ N_cf (9.8)",
            "x_pl = N_c/(0.85f_cd·b); z = h − 0.5x_pl − e_p + (e_p − e)·N_c/(A_pe·f_yp,d) (9.9)",
            "M_pr = 1.25M_pa(1 − N_c/(A_pe·f_yp,d)) ≤ M_pa; M_Rd = N_c·z + M_pr",
            "N_c = A_pe·f_yp,d: M_Rd = A_pe·f_yp,d·(h − e − x/2)",
        ),
        assumptions=(
            "m, k and τ_u,Rd are design values from tests to annex B; this calculation does not derive them.",
            "Only slabs with mechanical or frictional interlock (types (a) and (b) of 9.1.2.1) without end anchorage.",
        ),
        limitations=(
            "End anchorage (9.7.4), vertical shear (9.7.5) and punching (9.7.6) are separate checks.",
            "Additional bottom reinforcement (9.7.3(10)) is not included.",
            "Hogging bending (figure 9.7) is not covered.",
        ),
        sources=(EN_1994, OWN),
        related=("mechanical/G-7516", "mechanical/G-7509"),
        formula=_formula,
    )
)
