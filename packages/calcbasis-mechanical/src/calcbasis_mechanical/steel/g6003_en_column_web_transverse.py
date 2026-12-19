"""mechanical/G-6003 — column web in transverse compression and tension, EN 1993-1-8 6.2.6.2 and 6.2.6.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6003"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_ROOT2 = math.sqrt(2.0)

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6.2 (6.9) to (6.14), 6.2.6.2(6), 6.2.6.3 (6.15) to (6.19), table 6.3, table 5.4, with AC2",
    note="Compression: F_c,wc,Rd = ωk_wc·b_eff,c,wc·t_wc·f_y,wc/γ_M0 but ≤ ωk_wc·ρ·b_eff,c,wc·t_wc·f_y,wc/γ_M1. "
    "b_eff,c,wc = t_fb + 2√2a_b + 5(t_fc + s) welded; + s_p for an end-plate (t_p ≤ s_p ≤ 2t_p); 2t_a + 0.6r_a + "
    "5(t_fc + s) for angle cleats; s = r_c rolled, √2a_c welded. ρ = 1 for λ_p ≤ 0.72, else (λ_p − 0.2)/λ_p²; λ_p = "
    "0.932√(b_eff,c,wc·d_wc·f_y,wc/(E·t_wc²)); d_wc = h_c − 2(t_fc + r_c) or h_c − 2(t_fc + √2a_c). k_wc = 1 for "
    "σ_com,Ed ≤ 0.7f_y,wc, else 1.7 − σ_com,Ed/f_y,wc. Table 6.3: ω = 1 for β ≤ 0.5; ω_1 + 2(1 − β)(1 − ω_1) to β = 1; "
    "ω_1 + (β − 1)(ω_2 − ω_1) to β = 2; ω_1 = 1/√(1 + 1.3(b_eff·t_wc/A_vc)²), ω_2 = 1/√(1 + 5.2(b_eff·t_wc/A_vc)²). "
    "Tension: F_t,wc,Rd = ω·b_eff,t,wc·t_wc·f_y,wc/γ_M0, b_eff,t,wc as (6.16) for welded joints, the T-stub effective "
    "length for bolted joints. Supplementary web plates: t_w,eff = 1.5t_wc (one) or 2.0t_wc (both sides) in "
    "compression and with butt welds in tension; 1.4t_wc (S235 to S355) or 1.3t_wc (S420, S460) with fillet welds "
    "in tension; A_vc for ω only as in 6.2.6.1(6). Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-8:2005 (BS EN copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2024 edition.",
)


def transverse_omega(beta, beff, tw, avc):
    """Reduction factor ω of table 6.3."""
    x = beff * tw / avc
    w1 = 1.0 / math.sqrt(1.0 + 1.3 * x * x)
    w2 = 1.0 / math.sqrt(1.0 + 5.2 * x * x)
    if beta <= 0.5:
        return 1.0
    if beta < 1.0:
        return w1 + 2.0 * (1.0 - beta) * (1.0 - w1)
    return w1 + (beta - 1.0) * (w2 - w1)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="See figure 6.6 for the dimensions.",
        )


def _formula(v, ctx):
    fy, tw, tfc, hc = v["web_yield"], v["web_thickness"], v["flange_thickness"], v["column_depth"]
    if v["column_type"] == "rolled":
        _need(v, ["root_radius"], "a rolled column")
        s = v["root_radius"]
        dwc = hc - 2.0 * (tfc + s)
    else:
        _need(v, ["column_weld"], "a welded column")
        s = _ROOT2 * v["column_weld"]
        dwc = hc - 2.0 * (tfc + s)
    if dwc <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d_wc = {dwc:g} mm is not positive. No result is returned.",
            hint="Check h_c, t_fc and the root radius or weld.",
        )
    conn = v["connection"]
    if conn == "welded":
        _need(v, ["beam_flange_thickness", "beam_weld"], "a welded connection")
        beff_c = v["beam_flange_thickness"] + 2.0 * _ROOT2 * v["beam_weld"] + 5.0 * (tfc + s)
    elif conn == "end_plate":
        _need(v, ["beam_flange_thickness", "end_plate_weld", "end_plate_thickness"], "an end-plate connection")
        tp = v["end_plate_thickness"]
        sp = v["dispersion_length"] if v["dispersion_length"] is not None else tp
        if sp < tp or sp > 2.0 * tp:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: s_p = {sp:g} mm is outside t_p to 2t_p ({tp:g} to {2.0 * tp:g} mm). No result is returned.",
                hint="s_p is the 45° dispersion through the end-plate, at least t_p and at most 2t_p.",
            )
        beff_c = v["beam_flange_thickness"] + 2.0 * _ROOT2 * v["end_plate_weld"] + 5.0 * (tfc + s) + sp
    else:
        _need(v, ["cleat_thickness", "cleat_radius"], "an angle cleat connection")
        beff_c = 2.0 * v["cleat_thickness"] + 0.6 * v["cleat_radius"] + 5.0 * (tfc + s)

    plates = int(v["supplementary_plates"])
    avc = v["shear_area"]
    t_c = tw
    t_t = tw
    if plates > 0:
        _need(v, ["plate_width"], "a supplementary web plate")
        avc += v["plate_width"] * tw
        t_c = (1.5 if plates == 1 else 2.0) * tw
        if v["plate_weld"] == "butt":
            t_t = t_c
        elif fy <= 355.0:
            t_t = 1.4 * tw
        elif fy <= 460.0:
            t_t = 1.3 * tw
        else:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: fillet-welded supplementary plates are covered only up to S460. No result is returned.",
                hint="6.2.6.3(8) gives t_w,eff for S235 to S460.",
            )

    beta = v["transformation_parameter"]
    sigma = v["longitudinal_stress"]
    kwc = 1.0 if sigma <= 0.7 * fy else 1.7 - sigma / fy
    lam = 0.932 * math.sqrt(beff_c * dwc * fy / (v["elastic_modulus"] * t_c * t_c))
    rho = 1.0 if lam <= 0.72 else (lam - 0.2) / lam**2
    w_c = transverse_omega(beta, beff_c, tw, avc)
    f_yield = w_c * kwc * beff_c * t_c * fy / v["gamma_m0"] / 1000.0
    f_buck = w_c * kwc * rho * beff_c * t_c * fy / v["gamma_m1"] / 1000.0
    out = {
        "compression_resistance": min(f_yield, f_buck),
        "compression_width": beff_c,
        "web_depth": dwc,
        "plate_slenderness": lam,
        "buckling_factor": rho,
        "compression_omega": w_c,
        "stress_factor": kwc,
    }
    if kwc < 1.0:
        ctx.warn("stress_reduction", f"σ_com,Ed > 0.7f_y,wc: k_wc = {kwc:.3f}.")
    if conn == "welded":
        beff_t = beff_c
    else:
        beff_t = v["tstub_length"]
    if beff_t is not None:
        w_t = transverse_omega(beta, beff_t, tw, avc)
        out["tension_width"] = beff_t
        out["tension_omega"] = w_t
        out["tension_resistance"] = w_t * beff_t * t_t * fy / v["gamma_m0"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column web in transverse compression and tension with the shear reduction ω (EN 1993-1-8 6.2.6.2, 6.2.6.3)",
        version="1.0.0",
        summary=(
            "Design resistance of an unstiffened column web to the compression and tension from a beam flange, to "
            "EN 1993-1-8 6.2.6.2 and 6.2.6.3: effective width for welded, end-plate and angle-cleat connections, "
            "web slenderness reduction ρ, longitudinal stress factor k_wc and the interaction factor ω of table 6.3 from "
            "the transformation parameter β, with optional supplementary web plates."
        ),
        keywords=(
            "EN 1993-1-8 6.2.6.2",
            "EN 1993-1-8 6.2.6.3",
            "column web in transverse compression",
            "column web in transverse tension",
            "beff,c,wc",
            "omega table 6.3",
            "欧标",
            "柱腹板横向受压",
            "柱腹板横向受拉",
            "梁柱节点组件",
        ),
        inputs=(
            Param(
                "connection",
                "Beam connection: welded, end_plate or angle_cleat.",
                kind="choice",
                choices=("welded", "end_plate", "angle_cleat"),
            ),
            Param("column_type", "rolled or welded I/H column.", kind="choice", choices=("rolled", "welded")),
            Param("column_depth", "Column depth h_c.", unit="mm", symbol="h_c", **_POS),
            Param("flange_thickness", "Column flange thickness t_fc.", unit="mm", symbol="t_fc", **_POS),
            Param("web_thickness", "Column web thickness t_wc.", unit="mm", symbol="t_wc", **_POS),
            Param("web_yield", "Yield strength f_y,wc of the column web.", unit="MPa", symbol="f_y,wc", **_POS),
            Param("shear_area", "Shear area A_vc of the column.", unit="mm**2", symbol="A_vc", **_POS),
            Param(
                "transformation_parameter",
                "β of 5.3(7): 1 single-sided, 0 for equal balancing moments, about 2 for opposite moments (table 5.4).",
                symbol="β",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "root_radius",
                "Root radius r_c of a rolled column.",
                unit="mm",
                symbol="r_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "column_weld",
                "Throat a_c of the web-to-flange weld of a welded column.",
                unit="mm",
                symbol="a_c",
                required=False,
                **_POS,
            ),
            Param(
                "beam_flange_thickness",
                "Beam flange thickness t_fb.",
                unit="mm",
                symbol="t_fb",
                required=False,
                **_POS,
            ),
            Param(
                "beam_weld",
                "Throat a_b of the beam flange weld (welded).",
                unit="mm",
                symbol="a_b",
                required=False,
                **_POS,
            ),
            Param(
                "end_plate_weld",
                "Throat a_p of the beam flange to end-plate weld.",
                unit="mm",
                symbol="a_p",
                required=False,
                **_POS,
            ),
            Param("end_plate_thickness", "End-plate thickness t_p.", unit="mm", symbol="t_p", required=False, **_POS),
            Param(
                "dispersion_length",
                "s_p, 45° dispersion through the end-plate (t_p to 2t_p); t_p if not given.",
                unit="mm",
                symbol="s_p",
                required=False,
                **_POS,
            ),
            Param("cleat_thickness", "Angle cleat thickness t_a.", unit="mm", symbol="t_a", required=False, **_POS),
            Param(
                "cleat_radius", "Angle cleat root radius r_a.", unit="mm", symbol="r_a", required=False, hard_min=0.0
            ),
            Param(
                "tstub_length",
                "b_eff,t,wc for a bolted joint: effective length of the equivalent T-stub of the column flange (6.2.6.4).",
                unit="mm",
                symbol="ℓ_eff",
                required=False,
                **_POS,
            ),
            Param(
                "longitudinal_stress",
                "Largest longitudinal compressive stress σ_com,Ed in the web next to the root radius or weld toe.",
                unit="MPa",
                symbol="σ_com,Ed",
                default=0.0,
                default_reason="k_wc = 1 unless a stress is entered (6.2.6.2(2) NOTE)",
                hard_min=0.0,
            ),
            Param(
                "supplementary_plates",
                "Number of supplementary web plates (0, 1 or 2).",
                kind="choice",
                choices=("0", "1", "2"),
                default="0",
                default_reason="unreinforced web unless plates are entered",
            ),
            Param(
                "plate_width",
                "Width b_s of the supplementary web plate (adds b_s·t_wc to A_vc for ω).",
                unit="mm",
                symbol="b_s",
                required=False,
                **_POS,
            ),
            Param(
                "plate_weld",
                "Longitudinal welds of the plates: butt (a ≥ t_s) or fillet (a ≥ t_s/√2).",
                kind="choice",
                choices=("butt", "fillet"),
                default="butt",
                default_reason="full penetration welds, as for t_w,eff in compression",
            ),
            Param(
                "elastic_modulus",
                "E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="E = 210000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value in EN 1993-1-1 6.1 NOTE 2B",
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="recommended value in EN 1993-1-1 6.1 NOTE 2B",
                **_POS,
            ),
        ),
        outputs=(
            Output("compression_resistance", "F_c,wc,Rd, the smaller of the two limits of (6.9).", "kN", "F_c,wc,Rd"),
            Output("tension_resistance", "F_t,wc,Rd (6.15).", "kN", "F_t,wc,Rd"),
            Output("compression_width", "b_eff,c,wc.", "mm", "b_eff,c,wc"),
            Output("tension_width", "b_eff,t,wc.", "mm", "b_eff,t,wc"),
            Output("compression_omega", "ω for compression (table 6.3).", "1", "ω_c"),
            Output("tension_omega", "ω for tension (table 6.3).", "1", "ω_t"),
            Output("buckling_factor", "ρ (6.13).", "1", "ρ"),
            Output("stress_factor", "k_wc (6.14).", "1", "k_wc"),
            Output("plate_slenderness", "λ_p (6.13c).", "1", "λ_p", intermediate=True),
            Output("web_depth", "d_wc.", "mm", "d_wc", intermediate=True),
        ),
        formulas=(
            "F_c,wc,Rd = ωk_wc·b_eff,c,wc·t_wc·f_y,wc/γ_M0 ≤ ωk_wc·ρ·b_eff,c,wc·t_wc·f_y,wc/γ_M1",
            "welded: b_eff,c,wc = t_fb + 2√2a_b + 5(t_fc + s)",
            "end-plate: b_eff,c,wc = t_fb + 2√2a_p + 5(t_fc + s) + s_p",
            "angle cleats: b_eff,c,wc = 2t_a + 0.6r_a + 5(t_fc + s)",
            "s = r_c (rolled),   s = √2a_c (welded)",
            "λ_p = 0.932√(b_eff,c,wc·d_wc·f_y,wc/(E·t_wc²)),   ρ = 1 or (λ_p − 0.2)/λ_p²",
            "k_wc = 1 (σ_com,Ed ≤ 0.7f_y,wc),   k_wc = 1.7 − σ_com,Ed/f_y,wc",
            "ω_1 = 1/√(1 + 1.3(b_eff·t_wc/A_vc)²),   ω_2 = 1/√(1 + 5.2(b_eff·t_wc/A_vc)²)",
            "0.5 < β < 1: ω = ω_1 + 2(1 − β)(1 − ω_1)",
            "1 ≤ β ≤ 2: ω = ω_1 + (β − 1)(ω_2 − ω_1)",
            "F_t,wc,Rd = ω·b_eff,t,wc·t_wc·f_y,wc/γ_M0",
        ),
        assumptions=(
            "With supplementary plates t_w,eff replaces t_wc in the resistances and in λ_p; ω uses t_wc and A_vc increased "
            "by b_s·t_wc as in 6.2.6.1(6).",
            "The column-sway buckling mode of figure 6.7 is prevented by constructional restraints (6.2.6.2(3)).",
            "For bolted connections the tension result is given only when the T-stub effective length is entered.",
        ),
        limitations=(
            "Transverse and diagonal stiffeners (6.2.6.2(5), 6.2.6.3(6)) are not designed here.",
            "The column flange in bending (6.2.6.4) is a separate component; see G-5211 for welded joints.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-6002", "mechanical/G-5211", "mechanical/G-5206", "mechanical/G-6005"),
        formula=_formula,
    )
)
