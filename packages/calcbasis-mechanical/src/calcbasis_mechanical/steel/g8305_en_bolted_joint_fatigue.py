"""mechanical/G-8305 — fatigue of the base metal at bolted joints, EN 1993-1-9 Table 8.1 details 8 to 13."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8305"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 8.1 details 8) to 13): (detail category, stress on the gross section?)
DETAILS = {
    "double_cover_preloaded_bolts": (112.0, True),
    "double_cover_preloaded_injection_bolts": (112.0, True),
    "double_cover_fitted_bolts": (90.0, False),
    "double_cover_non_preloaded_injection_bolts": (90.0, False),
    "one_sided_preloaded_bolts": (90.0, True),
    "one_sided_preloaded_injection_bolts": (90.0, True),
    "member_with_holes_bending_axial": (90.0, False),
    "one_sided_fitted_bolts": (80.0, False),
    "one_sided_non_preloaded_injection_bolts": (80.0, False),
    "non_preloaded_bolts_normal_clearance": (50.0, False),
}
# Table 3.1 recommended γ_Mf.
GAMMA_MF = {
    "damage_tolerant_low": 1.00,
    "damage_tolerant_high": 1.15,
    "safe_life_low": 1.15,
    "safe_life_high": 1.35,
}

EN_19 = Source(
    title="EN 1993-1-9:2005, Eurocode 3, Design of steel structures, Part 1-9: Fatigue",
    publisher="CEN",
    license_status="method_cited",
    section="Table 3.1, 7.1(2) and (3), 7.2.1, 8(1) to (2), Table 8.1 details 8) to 13)",
    note="Table 8.1: double covered symmetrical joints with preloaded high strength or preloaded injection bolts "
    "112 (gross section); double covered with fitted or non-preloaded injection bolts 90 (net); one sided with "
    "preloaded or preloaded injection bolts 90 (gross); members with holes under bending and axial force 90 "
    "(net); one sided with fitted or non-preloaded injection bolts 80 (net); non-preloaded bolts in normal "
    "clearance holes, no load reversals, 50 (net). Detailing e_1 ≥ 1.5d, e_2 ≥ 1.5d, p_1 ≥ 2.5d, p_2 ≥ 2.5d. "
    "S-N curve Δσ_R^m·N_R = Δσ_C^m·2×10⁶ with m = 3 up to 5×10⁶; Δσ_D = (2/5)^(1/3)Δσ_C = 0.737Δσ_C is the "
    "constant amplitude fatigue limit; m = 5 from 5×10⁶ to 10⁸; Δσ_L = (5/100)^(1/5)Δσ_D = 0.549Δσ_D. For "
    "non-welded details the compressive part of the range counts 60% (7.2.1). Δσ ≤ 1.5f_y (8.1). Table 3.1 "
    "γ_Mf: damage tolerant 1.00/1.15, safe life 1.15/1.35 (low/high consequence). Method cited; detail "
    "categories reproduced as numbers. Checked against a public copy of EN 1993-1-9:2005 (PDF pages 12 to 22) "
    "on 2026-12-20.",
)


def _endurance(s, cat):
    """Cycles to failure under a constant design stress range s for category cat (inf below Δσ_D)."""
    d = (2.0 / 5.0) ** (1.0 / 3.0) * cat
    if s <= d:
        return float("inf")
    return 2.0e6 * (cat / s) ** 3


def _formula(v, ctx):
    cat, gross = DETAILS[v["detail"]]
    fmax, fmin = v["max_force"], v["min_force"]
    if fmin >= fmax:
        raise CalcError(
            "invalid_value",
            "The minimum force must be less than the maximum force.",
            hint="Enter the force range as maximum and minimum (tension positive).",
        )
    if v["detail"] == "non_preloaded_bolts_normal_clearance" and fmax > 0.0 > fmin:
        raise CalcError(
            "out_of_scope",
            "Detail 13 (non-preloaded bolts in normal clearance holes) is only for joints without load reversal.",
            hint="Use preloaded or fitted bolts for reversing loads.",
        )
    area = v["gross_area"] if gross else v["net_area"]
    if area is None:
        raise CalcError(
            "missing_input",
            f"This detail uses the {'gross' if gross else 'net'} cross-section area.",
            hint=f"Enter {'gross_area' if gross else 'net_area'}.",
        )
    tension = max(fmax, 0.0) - max(fmin, 0.0)
    compression = min(fmax, 0.0) - min(fmin, 0.0)
    stress_range = (tension + 0.6 * compression) * 1000.0 / area
    gmf = GAMMA_MF[v["assessment"]]
    design = v["gamma_ff"] * stress_range * gmf
    n_r = _endurance(design, cat)
    out = {
        "detail_category": cat,
        "stress_range": stress_range,
        "fatigue_limit": (2.0 / 5.0) ** (1.0 / 3.0) * cat,
        "cut_off_limit": (5.0 / 100.0) ** 0.2 * (2.0 / 5.0) ** (1.0 / 3.0) * cat,
        "gamma_mf": gmf,
    }
    if n_r == float("inf"):
        out["damage"] = 0.0
        out["below_fatigue_limit"] = 1.0
    else:
        out["endurance"] = n_r
        out["damage"] = v["cycles"] / n_r
        out["below_fatigue_limit"] = 0.0
        if out["damage"] > 1.0:
            ctx.warn("fatigue_life_exceeded", "The number of cycles exceeds the fatigue endurance.")
    if v["yield_strength"] is not None and stress_range > 1.5 * v["yield_strength"]:
        ctx.warn("range_above_limit", "Δσ exceeds 1.5f_y (8.1).")
    d = v["bolt_diameter"]
    if d is not None:
        for name, factor in (("end_distance", 1.5), ("edge_distance", 1.5), ("spacing", 2.5), ("gauge", 2.5)):
            if v[name] is not None and v[name] < factor * d:
                ctx.warn(f"{name}_too_small", f"{name.replace('_', ' ')} is less than {factor}d (Table 8.1).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of base metal at bolted joints (EN 1993-1-9)",
        version="1.0.0",
        summary=(
            "Fatigue check of the plate or member at a bolted joint by EN 1993-1-9: detail category from Table "
            "8.1 details 8 to 13 (preloaded, fitted, injection or normal bolts, single or double cover), stress "
            "range on the gross or net section with the 60% rule for compression, constant amplitude fatigue "
            "limit, endurance from the S-N curve, damage, and the detailing distances."
        ),
        keywords=(
            "EN 1993-1-9 Table 8.1 bolted joint fatigue detail category 112 90",
            "preloaded high strength bolts fatigue gross section",
            "fatigue base metal bolt holes net section detail 50 80",
            "slip resistant connection fatigue base metal",
            "欧标 高强螺栓摩擦型连接 母材疲劳",
            "螺栓连接 疲劳 细节类别 112 90",
        ),
        inputs=(
            Param(
                "detail",
                "Constructional detail of Table 8.1, details 8) to 13).",
                kind="choice",
                choices=tuple(DETAILS),
            ),
            Param("max_force", "Maximum member force in the cycle (tension positive).", unit="kN", symbol="F_max"),
            Param("min_force", "Minimum member force in the cycle (tension positive).", unit="kN", symbol="F_min"),
            Param("gross_area", "Gross cross-section area.", unit="mm^2", symbol="A", required=False, **_POS),
            Param("net_area", "Net cross-section area.", unit="mm^2", symbol="A_net", required=False, **_POS),
            Param("cycles", "Number of stress cycles n in the design life.", unit="1", symbol="n", **_POS),
            Param(
                "assessment",
                "Assessment method and consequence of failure, for γ_Mf of Table 3.1.",
                kind="choice",
                choices=tuple(GAMMA_MF),
                default="safe_life_high",
                default_reason="The most onerous Table 3.1 value, 1.35, unless chosen otherwise.",
            ),
            Param(
                "gamma_ff",
                "Partial factor for fatigue loads γ_Ff.",
                unit="1",
                default=1.0,
                default_reason="Recommended value in EN 1993-6 9.2(1); other parts and National Annexes may differ.",
                **_POS,
            ),
            Param("yield_strength", "Yield strength f_y, for the 1.5f_y limit.", unit="MPa", required=False, **_POS),
            Param(
                "bolt_diameter",
                "Bolt diameter d, for the detailing checks.",
                unit="mm",
                required=False,
                **_POS,
                metric_thread=True,
            ),
            Param("end_distance", "End distance e_1.", unit="mm", required=False, **_POS),
            Param("edge_distance", "Edge distance e_2.", unit="mm", required=False, **_POS),
            Param("spacing", "Spacing p_1 in the load direction.", unit="mm", required=False, **_POS),
            Param("gauge", "Spacing p_2 across the load direction.", unit="mm", required=False, **_POS),
        ),
        outputs=(
            Output("detail_category", "Detail category Δσ_C.", "MPa", "Δσ_C"),
            Output("stress_range", "Nominal stress range Δσ (compression part at 60%).", "MPa", "Δσ"),
            Output("fatigue_limit", "Constant amplitude fatigue limit Δσ_D = 0.737Δσ_C.", "MPa", "Δσ_D"),
            Output("cut_off_limit", "Cut-off limit Δσ_L = 0.549Δσ_D.", "MPa", "Δσ_L"),
            Output("gamma_mf", "Partial factor γ_Mf.", "1", "γ_Mf"),
            Output("endurance", "Endurance N_R at γ_Ff·γ_Mf·Δσ.", "1", "N_R"),
            Output("damage", "Damage n/N_R.", "1", "D"),
            Output("below_fatigue_limit", "1 if γ_Ff·γ_Mf·Δσ ≤ Δσ_D (no damage at constant amplitude).", "1"),
        ),
        formulas=(
            "Δσ = (ΔF_tension + 0.6·ΔF_compression)/A   (7.2.1; gross or net per Table 8.1)",
            "Δσ_D = (2/5)^(1/3)·Δσ_C = 0.737Δσ_C; Δσ_L = (5/100)^(1/5)·Δσ_D = 0.549Δσ_D",
            "N_R = 2×10⁶·[Δσ_C/(γ_Ff·γ_Mf·Δσ)]³ for γ_Ff·γ_Mf·Δσ > Δσ_D   (7.1(2))",
            "D = n/N_R; Δσ ≤ 1.5f_y   (8.1)",
        ),
        assumptions=(
            "Constant amplitude stress range; the member force acts uniformly on the section.",
            "Bolts are detailed to EN 1993-1-8 Figure 3.1.",
        ),
        limitations=(
            "Variable amplitude spectra (m = 5 branch and cut-off) need a damage summation by the user.",
            "Bolts in shear or tension (details 14 and 15) are not covered.",
            "GB 50017 fatigue categories are in mechanical/G-8211 and the closed W-602.",
        ),
        sources=(EN_19,),
        related=("mechanical/G-8302", "mechanical/G-8212"),
        formula=_formula,
    )
)
