"""mechanical/G-8301 — fatigue of plain material and rolled products away from welds, EN 1993-1-9 and AISC 360."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# EN 1993-1-9 Table 8.1 details 1) to 7): detail category, stress kind.
EN_DETAILS = {
    "en_plate_rolled_edges": (160.0, "direct"),
    "en_rolled_section": (160.0, "direct"),
    "en_seamless_hollow_section": (160.0, "direct"),
    "en_cut_edges_dressed": (140.0, "direct"),
    "en_gas_cut_drag_lines": (125.0, "direct"),
    "en_rolled_product_shear": (100.0, "shear"),
}
# Detail categories of Figure 7.1, highest first; weathering steel takes the next lower one for details 1) to 5).
EN_CATEGORIES = (160.0, 140.0, 125.0, 112.0, 100.0, 90.0, 80.0, 71.0, 63.0, 56.0, 50.0, 45.0, 40.0, 36.0)
# EN 1993-1-9 Table 3.1 recommended γ_Mf.
GAMMA_MF = {
    "damage_tolerant_low": 1.00,
    "damage_tolerant_high": 1.15,
    "safe_life_low": 1.15,
    "safe_life_high": 1.35,
}
# AISC 360-22 Table A-3.1 section 1: stress category, C_f, F_TH (MPa).
AISC_DETAILS = {
    "aisc_base_metal": ("A", 25.0, 170.0),
    "aisc_weathering_base_metal": ("B", 12.0, 110.0),
    "aisc_reentrant_corner_r25": ("C", 4.4, 69.0),
    "aisc_reentrant_corner_r10": ("E′", 0.39, 18.0),
    "aisc_access_hole_r25": ("C", 4.4, 69.0),
    "aisc_access_hole_r10": ("E′", 0.39, 18.0),
    "aisc_hole_pretensioned_bolt": ("C", 4.4, 69.0),
    "aisc_open_hole": ("D", 2.2, 48.0),
}
CATEGORY_INDEX = {"A": 1.0, "B": 2.0, "C": 4.0, "D": 5.0, "E′": 7.0}
AISC_MIN_CYCLES = 20000.0

EN_19 = Source(
    title="EN 1993-1-9:2005, Eurocode 3, Design of steel structures, Part 1-9: Fatigue",
    publisher="CEN",
    license_status="method_cited",
    section="Table 3.1, 7.1(2) and (3), 7.2.1, 8(1), Table 8.1 details 1) to 7)",
    note="Table 8.1 plain members: 1) plates and flats with as-rolled edges, 2) rolled sections with as-rolled "
    "edges, 3) seamless hollow sections 160; 4) machine gas cut or sheared material with subsequent dressing 140; "
    "5) machine gas cut edges with shallow regular drag lines, or manual gas cut and dressed, 125; 6) and 7) "
    "rolled or extruded products in shear 100 with m = 5. For details 1) to 5) of weathering steel use the next "
    "lower category. Direct stress: Δσ_R^m·N_R = Δσ_C^m·2×10⁶ with m = 3 up to 5×10⁶, Δσ_D = 0.737Δσ_C the "
    "constant amplitude fatigue limit; for spectra m = 5 from 5×10⁶ to 10⁸ and cut-off Δσ_L = 0.549Δσ_D. Shear: "
    "m = 5 up to 10⁸, cut-off Δτ_L = 0.457Δτ_C. Compressive part of the range counts 60 % for non-welded details "
    "(7.2.1). Δσ ≤ 1.5f_y, Δτ ≤ 1.5f_y/√3 (8(1)). γ_Mf by Table 3.1. Method cited; detail categories reproduced "
    "as numbers. Checked against a public copy of EN 1993-1-9:2005 (PDF pages 16, 17 and 22) on 2026-12-21.",
)

AISC_360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Appendix 3",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    section="Appendix 3.1, 3.3(a), equation (A-3-1M), Table A-3.1 section 1",
    note="Table A-3.1 section 1, plain material away from any welding: 1.1 base metal (not noncoated "
    "weathering steel), as-rolled or cleaned, flame-cut edges with roughness ≤ 25 μm, no reentrant "
    "corners: A, C_f = 25, F_TH = 170 MPa; 1.2 the same in noncoated weathering steel: B, 12, 110 MPa; "
    "1.3 reentrant corners at copes, cuts or block-outs and 1.4 weld access holes: R ≥ 25 mm formed by "
    "drilling, or subpunching and reaming, or thermally cut and ground bright (at copes also by "
    "water-jet cutting), C, 4.4, 69 MPa; R ≥ 10 mm not ground, E′, 0.39, 18 MPa; 1.5 drilled or reamed "
    "holes: with pretensioned bolts C, open holes D, 2.2, 48 MPa. F_SR = 6900·(C_f/n_SR)^0.333 ≥ F_TH "
    "(MPa). Fatigue is evaluated when live load cycles exceed 20 000; no further evaluation below F_TH; "
    "peak cyclic stress ≤ 0.66F_y; with reversal the range is the numerical sum of tension and "
    "compression. Method cited; categories reproduced as numbers. Checked against the text of ANSI/AISC "
    "360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def en_category(detail: str, weathering: bool) -> float:
    """Detail category of Table 8.1, one step lower for weathering steel in details 1) to 5)."""
    cat, kind = EN_DETAILS[detail]
    if weathering and kind == "direct":
        cat = EN_CATEGORIES[EN_CATEGORIES.index(cat) + 1]
    return cat


def en_strength(cat: float, kind: str, cycles: float, spectrum: bool) -> float:
    """Fatigue strength Δσ_R or Δτ_R at the given number of cycles, 7.1(2) and (3)."""
    if kind == "shear":
        if cycles >= 1.0e8:
            return (2.0 / 100.0) ** 0.2 * cat
        return cat * (2.0e6 / cycles) ** 0.2
    if cycles <= 5.0e6:
        return cat * (2.0e6 / cycles) ** (1.0 / 3.0)
    limit = (2.0 / 5.0) ** (1.0 / 3.0) * cat
    if not spectrum:
        return limit
    if cycles >= 1.0e8:
        return (5.0 / 100.0) ** 0.2 * limit
    return limit * (5.0e6 / cycles) ** 0.2


def aisc_strength(cf: float, threshold: float, cycles: float) -> float:
    """Allowable stress range F_SR of (A-3-1M), not below F_TH."""
    return max(6900.0 * (cf / cycles) ** 0.333, threshold)


def _range(v, compression_factor):
    smax, smin = v["max_stress"], v["min_stress"]
    if smin > smax:
        raise CalcError(
            "invalid_value",
            "The minimum stress is above the maximum stress.",
            hint="Enter the stress cycle as maximum and minimum, tension positive.",
        )
    tension = max(smax, 0.0) - max(smin, 0.0)
    compression = min(smax, 0.0) - min(smin, 0.0)
    return tension + compression_factor * compression


def _formula(v, ctx):
    detail, cycles = v["detail"], v["cycles"]
    out = {}
    if detail in EN_DETAILS:
        kind = EN_DETAILS[detail][1]
        if v["weathering_steel"] == "yes" and kind == "shear":
            ctx.warn("weathering_shear", "Table 8.1 lowers the category for weathering steel only in details 1) to 5).")
        cat = en_category(detail, v["weathering_steel"] == "yes")
        rng = _range(v, 1.0 if kind == "shear" else 0.6)
        gmf = GAMMA_MF[v["assessment"]]
        strength = en_strength(cat, kind, cycles, v["loading"] == "spectrum")
        design = v["gamma_ff"] * rng
        out.update(
            utilisation=design / (strength / gmf),
            stress_range=rng,
            fatigue_strength=strength,
            detail_category=cat,
            gamma_mf=gmf,
        )
        if kind == "direct":
            out["fatigue_limit"] = (2.0 / 5.0) ** (1.0 / 3.0) * cat
            out["cut_off_limit"] = (5.0 / 100.0) ** 0.2 * out["fatigue_limit"]
        else:
            out["cut_off_limit"] = (2.0 / 100.0) ** 0.2 * cat
        fy = v["yield_strength"]
        if fy is not None:
            limit = 1.5 * fy if kind == "direct" else 1.5 * fy / 3.0**0.5
            if rng > limit:
                ctx.warn("range_above_limit", f"The stress range exceeds {limit:.0f} MPa, the limit of 8(1).")
    else:
        category, cf, threshold = AISC_DETAILS[detail]
        if v["weathering_steel"] == "yes" and detail == "aisc_base_metal":
            raise CalcError(
                "invalid_value",
                "Noncoated weathering steel base metal is detail 1.2 of Table A-3.1.",
                hint="Use detail aisc_weathering_base_metal.",
            )
        rng = _range(v, 1.0)
        strength = aisc_strength(cf, threshold, cycles)
        out.update(
            utilisation=rng / strength,
            stress_range=rng,
            fatigue_strength=strength,
            threshold=threshold,
            stress_category=CATEGORY_INDEX[category],
        )
        if cycles <= AISC_MIN_CYCLES:
            ctx.warn("few_cycles", "Appendix 3.1 requires a fatigue evaluation only above 20 000 live load cycles.")
        if rng < threshold:
            ctx.warn("below_threshold", "The stress range is below F_TH: no further fatigue evaluation is required.")
        fy = v["yield_strength"]
        if fy is not None and max(abs(v["max_stress"]), abs(v["min_stress"])) > 0.66 * fy:
            ctx.warn("peak_stress_too_high", "The peak cyclic stress exceeds 0.66F_y (Appendix 3.1).")
    if out["utilisation"] > 1.0:
        ctx.warn("fatigue_check_fails", f"The stress range is {out['utilisation']:.2f} times the fatigue strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of plain material: rolled products, cut edges, copes and holes (EN 1993-1-9, AISC 360)",
        version="2.0.0",
        summary=(
            "Fatigue check of plain steel base metal: rolled plates and sections, seamless hollow "
            "sections, cut edges, copes, weld access holes and holes. EN 1993-1-9 Table 8.1 details 1 to 7 give the "
            "detail category (one lower for weathering steel) and the S-N curve of 7.1 the fatigue strength at the "
            "design cycles; AISC 360 Table A-3.1 section 1 gives the stress category and (A-3-1M) the allowable "
            "stress range above the threshold F_TH."
        ),
        keywords=(
            "plain material fatigue",
            "rolled section base metal fatigue detail category 160",
            "flame cut edge fatigue category",
            "cope access hole fatigue category C E'",
            "AISC Table A-3.1 section 1 plain material",
            "EN 1993-1-9 table 8.1 rolled products",
            "母材 疲劳 轧制钢板 细节类别",
            "气割边缘 疲劳",
        ),
        inputs=(
            Param(
                "detail",
                "Detail: EN 1993-1-9 Table 8.1 details 1 to 7 (en_...) or AISC 360 Table A-3.1 section 1 (aisc_...).",
                kind="choice",
                choices=tuple(EN_DETAILS) + tuple(AISC_DETAILS),
            ),
            Param("max_stress", "Maximum nominal stress in the cycle, tension positive.", unit="MPa", symbol="σ_max"),
            Param("min_stress", "Minimum nominal stress in the cycle, tension positive.", unit="MPa", symbol="σ_min"),
            Param("cycles", "Number of stress cycles in the design life.", symbol="N", **_POS),
            Param(
                "weathering_steel",
                "Noncoated weathering steel: yes or no.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary structural steel",
            ),
            Param(
                "loading",
                "EN only: constant amplitude, or a stress spectrum (extended curve with m = 5 beyond 5×10⁶).",
                kind="choice",
                choices=("constant", "spectrum"),
                default="constant",
                default_reason="a single constant amplitude stress range",
            ),
            Param(
                "assessment",
                "EN only: assessment method and consequence of failure for γ_Mf (Table 3.1).",
                kind="choice",
                choices=tuple(GAMMA_MF),
                default="safe_life_high",
                default_reason="the largest recommended γ_Mf, 1.35",
            ),
            Param(
                "gamma_ff",
                "EN only: partial factor γ_Ff on the fatigue loads.",
                symbol="γ_Ff",
                default=1.0,
                default_reason="the recommended value",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength, for the limits 1.5f_y (EN) and 0.66F_y (AISC).",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("utilisation", "Stress range over the fatigue strength (with γ_Ff and γ_Mf for EN).", "1"),
            Output(
                "stress_range", "Stress range; EN counts the compressive part at 60 % for direct stress.", "MPa", "Δσ"
            ),
            Output("fatigue_strength", "Δσ_R or Δτ_R at N (EN); F_SR (AISC).", "MPa", "Δσ_R"),
            Output("detail_category", "EN detail category Δσ_C or Δτ_C.", "MPa", "Δσ_C"),
            Output("stress_category", "AISC stress category: 1 A, 2 B, 4 C, 5 D, 7 E′.", "1"),
            Output("threshold", "AISC threshold F_TH.", "MPa", "F_TH"),
            Output("fatigue_limit", "EN constant amplitude fatigue limit Δσ_D.", "MPa", "Δσ_D", intermediate=True),
            Output("cut_off_limit", "EN cut-off limit Δσ_L or Δτ_L.", "MPa", "Δσ_L", intermediate=True),
            Output("gamma_mf", "EN γ_Mf.", "1", "γ_Mf", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "EN: Δσ_R = Δσ_C·(2×10⁶/N)^(1/3) for N ≤ 5×10⁶,   Δσ_D = 0.737·Δσ_C",
            "spectrum: Δσ_R = Δσ_D·(5×10⁶/N)^(1/5) to 10⁸,   Δσ_L = 0.549·Δσ_D",
            "shear: Δτ_R = Δτ_C·(2×10⁶/N)^(1/5) to 10⁸,   Δτ_L = 0.457·Δτ_C",
            "EN: γ_Ff·Δσ ≤ Δσ_R/γ_Mf,   Δσ = Δσ_tension + 0.6·Δσ_compression",
            "AISC: F_SR = 6900·(C_f/n_SR)^0.333 ≥ F_TH,   Δσ ≤ F_SR",
        ),
        assumptions=(
            "Stresses are nominal stresses from elastic analysis, without stress concentration factors.",
            "For EN constant amplitude loading above 5×10⁶ cycles the strength is the fatigue limit Δσ_D.",
            "The AISC stress category is reported as a number: 1 A, 2 B, 4 C, 5 D, 7 E′.",
        ),
        limitations=(
            "Plain material only; bolted joints are in G-8305 and welded details are not covered.",
            "One stress range at a time; damage summation over a spectrum is not covered.",
            "AISC 360 Appendix 3 applies up to 150 °C and in mildly corrosive conditions.",
        ),
        sources=(EN_19, AISC_360),
        related=("mechanical/G-8302", "mechanical/G-8305"),
        formula=_formula,
    )
)
