"""mechanical/G-7510 — unshored steel beam of a composite floor during construction (wet concrete stage)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7510"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1994 = Source(
    title="EN 1994-1-1:2004, Eurocode 4: Design of composite steel and concrete structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="2.3.1(2), 9.3.2, 9.6(2)",
    note="Actions on profiled sheeting used as shuttering: weight of concrete and deck, construction loads, storage "
    "and ponding (9.3.2(1)). Ponding may be ignored if the central deflection δ of the sheeting under its own weight "
    "and the wet concrete is less than 1/10 of the slab depth; otherwise the nominal concrete thickness may be taken "
    "as increased over the whole span by 0.7δ (9.3.2(2)). Sheeting deflection under its own weight and the wet "
    "concrete, excluding the construction load, should not exceed δ_s,max, recommended L/180 (9.6(2)). Read from "
    "the page image (page 98) of the BS EN copy on 2026-12-22. Method cited; text not reproduced.",
)
EN_1991 = Source(
    title="EN 1991-1-1:2002, Eurocode 1: Actions on structures, part 1-1, densities and self-weight",
    publisher="CEN",
    license_status="method_cited",
    section="Annex A, table A.1 and its notes 1) and 2)",
    note="Normal weight concrete 24.0 kN/m³, increased by 1 kN/m³ for the normal percentage of reinforcement and by "
    "1 kN/m³ for unhardened concrete, which gives the default 26 kN/m³.",
)
AISC_360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="AISC",
    license_status="method_cited",
    section="I3.1b; E = 200 000 MPa (symbols list)",
    note="When temporary shores are not used, the steel section alone shall support all loads applied before "
    "the concrete reaches 75 % of f'c; its available flexural strength follows chapter F. Checked "
    "against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
STATICS = Source(
    title="Simply supported beam under uniform load: M = wL²/8, V = wL/2, δ = 5wL⁴/(384EI) (own derivation)",
    license_status="own_derivation",
    note="Applying the 0.7δ ponding allowance of EN 1994-1-1 9.3.2(2) also to the load carried by the beam is our "
    "conservative reading; the clause itself addresses the sheeting.",
)


def _formula(v, ctx):
    code = v["code"]
    span, spacing = v["span"], v["beam_spacing"]
    h = v["slab_depth"]
    h_c = v["concrete_thickness"] if v["concrete_thickness"] is not None else h
    if h_c > h:
        raise CalcError(
            "invalid_value",
            "the equivalent concrete thickness cannot exceed the overall slab depth.",
            hint="Give the volume of concrete per unit area (deck ribs reduce it below h).",
        )
    out = {}
    ds = v["sheeting_deflection"]
    ponding = 0
    if ds is not None:
        if ds >= h / 10.0:
            ponding = 1
            h_c = h_c + 0.7 * ds
            ctx.warn("ponding", "Sheeting deflection is at least 1/10 of the slab depth; concrete thickness +0.7δ.")
        out["ponding_applies"] = ponding
        ls = v["sheeting_span"]
        if ls is not None:
            limit = ls * 1000.0 / 180.0
            out["sheeting_deflection_limit"] = limit
            if ds > limit:
                ctx.warn("sheeting_deflection", "Sheeting deflection exceeds the recommended L/180 (9.6(2)).")
    elif v["sheeting_span"] is not None:
        raise CalcError(
            "missing_input",
            "the sheeting span is only used with the sheeting deflection.",
            hint="Give the sheeting deflection δ_s too.",
        )
    out["concrete_thickness_used"] = h_c
    g_area = v["concrete_density"] * h_c / 1000.0 + v["deck_weight"]  # kN/m²
    w_g = g_area * spacing + v["beam_weight"]  # kN/m
    w_q = v["construction_load"] * spacing
    w_ed = v["gamma_g"] * w_g + v["gamma_q"] * w_q
    m_ed = w_ed * span**2 / 8.0
    v_ed = w_ed * span / 2.0
    out.update(
        {
            "permanent_line_load": w_g,
            "construction_line_load": w_q,
            "design_line_load": w_ed,
            "design_moment": m_ed,
            "design_shear": v_ed,
            "moment_utilisation": m_ed / v["moment_resistance"],
        }
    )
    if v["shear_resistance"] is not None:
        out["shear_utilisation"] = v_ed / v["shear_resistance"]
    e = v["elastic_modulus"]
    if e is None:
        e = 210000.0 if code == "en" else 200000.0
    i_a = v["second_moment"] * 1e4  # cm⁴ → mm⁴
    defl = 5.0 * w_g * (span * 1000.0) ** 4 / (384.0 * e * i_a)  # kN/m = N/mm
    out["wet_concrete_deflection"] = defl
    out["span_to_deflection"] = span * 1000.0 / defl
    lim = v["deflection_limit_ratio"]
    if lim is not None and span * 1000.0 / defl < lim:
        ctx.warn("beam_deflection", f"Beam deflection under the wet concrete exceeds L/{lim:g}.")
    if out["moment_utilisation"] > 1.0 or out.get("shear_utilisation", 0.0) > 1.0:
        ctx.warn("overstressed", "The steel beam alone is overstressed at the construction stage; shore or upsize.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Unshored steel beam of a composite floor at the wet concrete stage",
        version="1.1.0",
        summary=(
            "Construction stage check of a simply supported steel beam that carries a composite slab without props: "
            "wet concrete (with the EN 1994-1-1 9.3.2 ponding allowance when the sheeting sags by 1/10 of the slab "
            "depth or more), deck, beam weight and construction load over the beam spacing; design moment and shear "
            "against the steel beam's own resistance (AISC 360 I3.1b or EN 1993-1-1), and the deflection under the "
            "wet concrete."
        ),
        keywords=(
            "construction stage steel beam",
            "unshored composite beam wet concrete",
            "ponding sheeting 0.7 deflection",
            "AISC I3.1b strength during construction",
            "EN 1994-1-1 9.3.2",
            "施工阶段 钢梁 湿混凝土",
            "无支撑施工 组合梁",
        ),
        inputs=(
            Param(
                "code",
                "en: EN 1994-1-1 (default E = 210 000 MPa). aisc: AISC 360 I3.1b (default E = 200 000 MPa).",
                kind="choice",
                choices=("en", "aisc"),
            ),
            Param("span", "Span L of the simply supported beam.", unit="m", symbol="L", **_POS),
            Param("beam_spacing", "Beam spacing (width of slab carried).", unit="m", symbol="b", **_POS),
            Param("slab_depth", "Overall slab depth h, for the 1/10 ponding test.", unit="mm", symbol="h", **_POS),
            Param(
                "concrete_thickness",
                "Equivalent wet concrete thickness (volume per area); default h for a solid slab.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_density",
                "Wet concrete weight density.",
                unit="kN/m**3",
                symbol="γ_c",
                default=26.0,
                default_reason="EN 1991-1-1 table A.1: 24 + 1 (reinforcement) + 1 (unhardened).",
                **_POS,
            ),
            Param(
                "deck_weight",
                "Weight of the steel deck.",
                unit="kN/m**2",
                symbol="g_d",
                default=0.0,
                default_reason="No deck weight.",
                hard_min=0.0,
            ),
            Param(
                "beam_weight",
                "Self weight of the steel beam.",
                unit="kN/m",
                symbol="g_a",
                default=0.0,
                default_reason="Beam weight ignored.",
                hard_min=0.0,
            ),
            Param(
                "construction_load",
                "Construction load (EN 1991-1-6 or the project's value).",
                unit="kN/m**2",
                symbol="q_c",
                hard_min=0.0,
            ),
            Param(
                "gamma_g", "Load factor on permanent loads (wet concrete, deck, beam).", unit="1", symbol="γ_G", **_POS
            ),
            Param("gamma_q", "Load factor on the construction load.", unit="1", symbol="γ_Q", hard_min=0.0),
            Param(
                "moment_resistance",
                "Design moment resistance of the steel beam alone, with its construction stage restraints.",
                unit="kN*m",
                symbol="M_Rd",
                **_POS,
            ),
            Param(
                "shear_resistance",
                "Design shear resistance of the steel beam. Optional.",
                unit="kN",
                symbol="V_Rd",
                required=False,
                **_POS,
            ),
            Param("second_moment", "Second moment of area I_a of the steel beam.", unit="cm**4", symbol="I_a", **_POS),
            Param(
                "elastic_modulus", "Elastic modulus; default by code.", unit="MPa", symbol="E", required=False, **_POS
            ),
            Param(
                "sheeting_deflection",
                "Central deflection δ_s of the sheeting under its own weight and the wet concrete. Optional.",
                unit="mm",
                symbol="δ_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "sheeting_span",
                "Effective span of the sheeting, for the L/180 check. Optional.",
                unit="m",
                symbol="L_s",
                required=False,
                **_POS,
            ),
            Param(
                "deflection_limit_ratio",
                "Project limit n for the beam deflection L/n under the wet concrete. Optional.",
                unit="1",
                symbol="n",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("moment_utilisation", "M_Ed/M_Rd.", "1", "M_Ed/M_Rd"),
            Output("design_moment", "M_Ed = w_Ed·L²/8.", "kN*m", "M_Ed"),
            Output("design_shear", "V_Ed = w_Ed·L/2.", "kN", "V_Ed"),
            Output("shear_utilisation", "V_Ed/V_Rd.", "1", "V_Ed/V_Rd"),
            Output("wet_concrete_deflection", "δ = 5w_G·L⁴/(384EI_a), without the construction load.", "mm", "δ"),
            Output("span_to_deflection", "L/δ.", "1", "L/δ"),
            Output("design_line_load", "w_Ed = γ_G·w_G + γ_Q·w_Q.", "kN/m", "w_Ed", True),
            Output("permanent_line_load", "w_G = (γ_c·h_c + g_d)·b + g_a.", "kN/m", "w_G", True),
            Output("construction_line_load", "w_Q = q_c·b.", "kN/m", "w_Q", True),
            Output("concrete_thickness_used", "h_c, plus 0.7δ_s when ponding applies.", "mm", "h_c,eff", True),
            Output("ponding_applies", "1 if δ_s ≥ h/10 (9.3.2(2)).", "1", "ponding", True),
            Output("sheeting_deflection_limit", "Recommended δ_s,max = L_s/180 (9.6(2)).", "mm", "δ_s,max", True),
        ),
        formulas=(
            "h_c,eff = h_c + 0.7δ_s if δ_s ≥ h/10",
            "w_G = (γ_c·h_c,eff + g_d)·b + g_a; w_Q = q_c·b",
            "w_Ed = γ_G·w_G + γ_Q·w_Q",
            "M_Ed = w_Ed·L²/8; V_Ed = w_Ed·L/2",
            "δ = 5w_G·L⁴/(384E·I_a); δ_s ≤ L_s/180",
        ),
        assumptions=(
            "Simply supported beam, uniform load over the full span, no props; the steel beam alone carries all "
            "loads applied before the concrete gains strength (AISC: 75 % of f'c).",
            "The ponding allowance of 0.7δ_s is also applied to the load on the beam (conservative reading).",
            "The beam deflection excludes the construction load, as 9.6(2) does for the sheeting.",
        ),
        limitations=(
            "M_Rd and V_Rd come from the user (lateral torsional buckling with the construction stage restraints, "
            "EN 1993-1-1 6.3.2 or AISC chapter F); load factors and the construction load are not defaulted.",
            "Ponding from the beam's own deflection is not included.",
        ),
        sources=(EN_1994, EN_1991, AISC_360, STATICS),
        related=("mechanical/G-7516", "mechanical/G-7509"),
        formula=_formula,
    )
)
