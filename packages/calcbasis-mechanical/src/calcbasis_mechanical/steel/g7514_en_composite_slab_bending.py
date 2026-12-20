"""mechanical/G-7514 — composite slab: sheeting as shuttering and bending resistance, EN 1994-1-1 9.3.2, 9.6, 9.7.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7514"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1994 = Source(
    title="EN 1994-1-1:2004, Eurocode 4: Design of composite steel and concrete structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="9.3.2(2), 9.6(2), 9.7.2(1), (5) to (7), figures 9.5 to 9.7, expressions (9.5) and (9.6)",
    note="Construction stage: if the central deflection δ of the sheeting under its own weight and the wet concrete "
    "is less than 1/10 of the slab depth, ponding may be ignored; otherwise the nominal concrete thickness is "
    "increased over the whole span by 0.7δ. Deflection limit δ_s,max = L/180 recommended (9.6(2) Note). Sagging "
    "resistance with full shear connection by plastic theory with f_yp,d (figures 9.5, 9.6); for the neutral axis "
    "in the sheeting z = h − 0.5h_c − e_p + (e_p − e)N_cf/(A_pe·f_yp,d) (9.5) and M_pr = 1.25M_pa(1 − N_cf/"
    "(A_pe·f_yp,d)) ≤ M_pa (9.6). Hogging resistance neglecting the sheeting from figure 9.7: reinforcement at "
    "f_sd, concrete in the ribs at 0.85f_cd. Method cited; text not reproduced. Checked against the text of "
    "EN 1994-1-1:2004 (BS EN copy with corrigendum) on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: stress blocks, single ponding step and simple-span deflection",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Sagging, neutral axis above the sheeting (A_pe·f_yp,d ≤ 0.85f_cd·b·h_c): x = A_pe·f_yp,d/(0.85f_cd·b), "
    "M_Rd = A_pe·f_yp,d·(h − e − x/2). Hogging: x = A_s·f_sd/(0.85f_cd·b_r) measured up from the slab bottom, "
    "with b_r the width of rib concrete at the bottom in the width b taken as constant over x ≤ h_p; M_Rd = "
    "A_s·f_sd·(d_s − x/2), d_s from the slab bottom to the reinforcement. Sheeting deflection 5wL⁴/(384E·I_p) on a "
    "simple span between props; the ponding increase 0.7δ is applied once.",
)


def _formula(v, ctx):
    out = {}
    b, h, hc = v["width"], v["overall_depth"], v["concrete_depth"]
    if hc >= h:
        raise CalcError(
            "invalid_value",
            "The concrete depth above the ribs must be less than the overall slab depth.",
            hint="h is the overall slab depth; h_c the concrete above the ribs.",
        )
    hp = h - hc
    # construction stage
    span, ip = v.get("shuttering_span"), v.get("sheet_inertia")
    if span is not None and ip is not None:
        density, heq = v.get("wet_concrete_density"), v.get("concrete_volume")
        if density is None or heq is None:
            raise CalcError(
                "missing_input",
                "The construction stage check needs the wet concrete weight density and the concrete volume per area.",
                hint="Enter wet_concrete_density and concrete_volume (mean concrete thickness).",
            )
        length = span * 1000.0
        e = v["elastic_modulus"]
        w0 = v["sheet_weight"] + density * heq / 1000.0  # kN/m² = N/mm per m width
        delta = 5.0 * w0 * length**4 / (384.0 * e * ip)  # N/mm per m on I per m: consistent per metre width
        ponding = delta >= h / 10.0
        w = w0 + (density * 0.7 * delta / 1000.0 if ponding else 0.0)
        delta_final = 5.0 * w * length**4 / (384.0 * e * ip)
        limit = length / 180.0
        out.update(
            {
                "construction_load": w,
                "sheet_deflection": delta_final,
                "deflection_limit": limit,
                "ponding": 1 if ponding else 0,
            }
        )
        if ponding:
            ctx.warn("ponding", "δ ≥ h/10: the concrete thickness was increased by 0.7δ over the span (9.3.2(2)).")
        if delta_final > limit:
            ctx.warn("deflection_exceeded", "The sheeting deflection exceeds L/180; add props or a stiffer sheet.")
    # sagging, full shear connection
    ape, fyp, fcd = v["effective_area"], v["sheet_yield"], v["concrete_strength"]
    e_c, e_p, mpa = v["sheet_centroid"], v["sheet_neutral_axis"], v["sheet_moment"] * 1.0e6
    np_ = ape * fyp
    fc = 0.85 * fcd
    if np_ <= fc * b * hc:
        x = np_ / (fc * b)
        msag = np_ * (h - e_c - 0.5 * x)
        out.update({"neutral_axis_in_sheeting": 0, "compression_force": np_ / 1000.0, "lever_arm": h - e_c - 0.5 * x})
    else:
        ncf = fc * b * hc
        z = h - 0.5 * hc - e_p + (e_p - e_c) * ncf / np_
        mpr = min(1.25 * mpa * (1.0 - ncf / np_), mpa)
        msag = ncf * z + mpr
        out.update(
            {
                "neutral_axis_in_sheeting": 1,
                "compression_force": ncf / 1000.0,
                "lever_arm": z,
                "reduced_sheet_moment": mpr / 1.0e6,
            }
        )
    out["sagging_resistance"] = msag / 1.0e6
    if v.get("sagging_moment") is not None:
        out["sagging_utilization"] = v["sagging_moment"] * 1.0e6 / msag
        if out["sagging_utilization"] > 1.0:
            ctx.warn("sagging_exceeded", f"M_Ed is {out['sagging_utilization']:.2f} times M_pl,Rd.")
    # hogging, sheeting neglected
    a_s = v.get("rebar_area")
    if a_s is not None:
        _need = [n for n in ("rebar_strength", "rebar_height", "rib_concrete_width") if v.get(n) is None]
        if _need:
            raise CalcError(
                "missing_input",
                f"Hogging resistance needs: {', '.join(_need)}.",
                hint="Give f_sd, d_s (reinforcement height above the slab bottom) and b_r (rib concrete width at the bottom).",
            )
        ns = a_s * v["rebar_strength"]
        x = ns / (fc * v["rib_concrete_width"])
        if x > hp:
            ctx.warn(
                "compression_above_ribs",
                "The compression block is deeper than the ribs; the constant rib width is then not exact.",
            )
        mhog = ns * (v["rebar_height"] - 0.5 * x)
        out["hogging_compression_depth"] = x
        out["hogging_resistance"] = mhog / 1.0e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite slab with profiled sheeting: construction stage deflection and bending resistance (EN 1994-1-1 9.3, 9.6, 9.7.2)",
        version="1.0.0",
        summary=(
            "Checks a composite slab with profiled steel sheeting in both stages by EN 1994-1-1. As shuttering: the "
            "sheeting deflection under its own weight and wet concrete, with the ponding allowance of 9.3.2(2) and "
            "the recommended limit L/180. As a composite slab: the sagging moment resistance with full shear "
            "connection (figures 9.5 and 9.6, with (9.5) and (9.6) when the neutral axis is in the sheeting) and the "
            "hogging resistance with the sheeting neglected (figure 9.7)."
        ),
        keywords=(
            "EN 1994-1-1 9.7.2",
            "composite slab bending resistance",
            "profiled steel sheeting",
            "ponding",
            "sheeting deflection L/180",
            "hogging composite slab",
            "欧标",
            "组合楼板",
            "压型钢板",
            "施工阶段挠度",
            "积水效应",
            "组合楼板受弯承载力",
        ),
        inputs=(
            Param("width", "Slab width b considered (usually 1000 mm).", unit="mm", symbol="b", **_POS),
            Param("overall_depth", "Overall slab depth h.", unit="mm", symbol="h", **_POS),
            Param("concrete_depth", "Concrete depth h_c above the ribs.", unit="mm", symbol="h_c", **_POS),
            Param(
                "effective_area",
                "Effective area A_pe of the sheeting in the width b.",
                unit="mm**2",
                symbol="A_pe",
                **_POS,
            ),
            Param("sheet_yield", "Design yield strength f_yp,d of the sheeting.", unit="MPa", symbol="f_yp,d", **_POS),
            Param(
                "concrete_strength",
                "Design compressive strength f_cd of the concrete.",
                unit="MPa",
                symbol="f_cd",
                **_POS,
            ),
            Param(
                "sheet_centroid", "Height e of the sheet centroid above the slab bottom.", unit="mm", symbol="e", **_POS
            ),
            Param(
                "sheet_neutral_axis",
                "Height e_p of the plastic neutral axis of the sheet above the slab bottom.",
                unit="mm",
                symbol="e_p",
                **_POS,
            ),
            Param(
                "sheet_moment",
                "Design plastic moment M_pa of the effective sheeting in the width b.",
                unit="kN*m",
                symbol="M_pa",
                **_POS,
            ),
            Param(
                "sagging_moment",
                "Design sagging moment M_Ed in the width b. Optional.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "rebar_area",
                "Area A_s of hogging reinforcement in the width b. Optional.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                **_POS,
            ),
            Param(
                "rebar_strength",
                "Design yield strength f_sd of the reinforcement.",
                unit="MPa",
                symbol="f_sd",
                required=False,
                **_POS,
            ),
            Param(
                "rebar_height",
                "Height d_s of the reinforcement above the slab bottom.",
                unit="mm",
                symbol="d_s",
                required=False,
                **_POS,
            ),
            Param(
                "rib_concrete_width",
                "Width b_r of concrete at the bottom of the ribs within the width b.",
                unit="mm",
                symbol="b_r",
                required=False,
                **_POS,
            ),
            Param(
                "shuttering_span",
                "Span L of the sheeting between supports or props. Optional.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_inertia",
                "Second moment of area I_p of the sheeting per metre width (EN 1993-1-3).",
                unit="mm**4/m",
                symbol="I_p",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_weight",
                "Self weight of the sheeting.",
                unit="kN/m**2",
                symbol="g_p",
                hard_min=0.0,
                default=0.0,
                default_reason="Sheeting weight neglected unless given.",
            ),
            Param(
                "wet_concrete_density",
                "Weight density of the wet concrete.",
                unit="kN/m**3",
                symbol="γ_c",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_volume",
                "Concrete volume per area (mean thickness of the slab concrete).",
                unit="mm",
                symbol="h_eq",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the sheeting steel.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6(1); EN 1993-1-3 uses the same value.",
                **_POS,
            ),
        ),
        outputs=(
            Output("construction_load", "Load on the sheeting, with the ponding allowance if needed.", "kN/m**2", "w"),
            Output("sheet_deflection", "Central deflection of the sheeting under that load.", "mm", "δ_s"),
            Output("deflection_limit", "δ_s,max = L/180.", "mm", "δ_s,max"),
            Output("ponding", "1 if δ ≥ h/10 and ponding was added, 0 if not.", "1"),
            Output("neutral_axis_in_sheeting", "0: figure 9.5 (above the sheeting); 1: figure 9.6.", "1"),
            Output("compression_force", "Concrete compression N_cf.", "kN", "N_cf"),
            Output("lever_arm", "Lever arm z.", "mm", "z"),
            Output("reduced_sheet_moment", "M_pr by (9.6) (figure 9.6 only).", "kN*m", "M_pr"),
            Output(
                "sagging_resistance", "Sagging moment resistance M_pl,Rd with full shear connection.", "kN*m", "M_pl,Rd"
            ),
            Output("sagging_utilization", "M_Ed/M_pl,Rd.", "1"),
            Output("hogging_compression_depth", "Depth x of the rib concrete block in hogging.", "mm", "x_h"),
            Output("hogging_resistance", "Hogging moment resistance with the sheeting neglected.", "kN*m", "M_Rd,hog"),
        ),
        formulas=(
            "δ = 5wL⁴/(384E·I_p); δ ≥ h/10: w += γ_c·0.7δ; δ ≤ L/180",
            "A_pe·f_yp,d ≤ 0.85f_cd·b·h_c: x = A_pe·f_yp,d/(0.85f_cd·b)",
            "M_pl,Rd = A_pe·f_yp,d·(h − e − x/2)",
            "otherwise N_cf = 0.85f_cd·b·h_c",
            "z = h − 0.5h_c − e_p + (e_p − e)·N_cf/(A_pe·f_yp,d) (9.5)",
            "M_pr = 1.25M_pa(1 − N_cf/(A_pe·f_yp,d)) ≤ M_pa (9.6); M_pl,Rd = N_cf·z + M_pr",
            "hogging: x = A_s·f_sd/(0.85f_cd·b_r); M_Rd = A_s·f_sd·(d_s − x/2)",
        ),
        assumptions=(
            "Full shear connection in sagging; partial connection is in G-7515.",
            "In hogging the sheeting is neglected (9.7.2(7)); the rib concrete width is taken as constant.",
            "The sheeting spans simply between props or supports during casting.",
        ),
        limitations=(
            "The sheeting resistance as shuttering and the construction loads of EN 1991-1-6 are not checked.",
            "Local buckling of the sheeting is assumed already in A_pe and M_pa (9.7.2(3), (4)).",
            "Deflection of the composite slab in service (9.8.2) is not covered.",
        ),
        sources=(EN_1994, OWN),
        related=("mechanical/G-7515", "mechanical/G-7516"),
        formula=_formula,
    )
)
