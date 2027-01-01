"""mechanical/G-8302 — whether a fatigue check is needed: cycle count and threshold stress range (GB 50017, AISC 360)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..welds.w606_gb50017_fatigue_parameters import CATEGORIES
from .g8211_gb_crane_girder_fatigue import thickness_factor

CALC_ID = "mechanical/G-8302"

GB_16 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准), 16.1 and 16.2.1",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="16.1.1 to 16.1.3; 16.2.1, expressions (16.2.1-2) to (16.2.1-8)",
    note="Members and connections directly under repeated dynamic load need a fatigue check when the number of "
    "stress cycles n ≥ 5×10^4 (16.1.1). Not applicable above 150 °C, in sea water, after stress-relief heat "
    "treatment or in low-cycle high-strain fatigue (16.1.2). Non-welded details with no tensile stress in the "
    "cycle need no check (16.1.3). Under 16.2.1 the fatigue strength is adequate when the stress range is below "
    "the cut-off limit at 10^8 cycles: Δσ = σ_max − σ_min for welded and σ_max − 0.7σ_min for non-welded "
    "details, Δτ = τ_max − τ_min or τ_max − 0.7τ_min. The image of (16.2.1-1) is cut at the top in the public "
    "copy; it is read here as Δσ < γ_t·[Δσ_L]_1×10^8, since 16.2.1 item 3 defines γ_t (16.2.1-7, -8) for "
    "this check and the text calls (16.2.1-1) and (16.2.1-4) the low-stress-range quick check. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-20. "
    "Cut-off limits are those of mechanical/W-606.",
)
AISC_A3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Appendix 3.1",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 3.1 General provisions; 3.3",
    note="Fatigue resistance of members of shapes or plate shall be determined when live load is applied "
    "more than 20,000 times. HSS in building-type structures under code-mandated wind need no fatigue "
    "evaluation. When the applied cyclic stress range is below the threshold F_TH of Table A-3.1, no "
    "further evaluation is required. The maximum stress from peak cyclic loads is 0.66F_y. With stress "
    "reversal the range is the numerical sum of the maximum tensile and compressive stresses. Applies "
    "with suitable corrosion protection or mild atmospheres and up to 150 °C. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def stress_range(s_max: float, s_min: float, non_welded_gb: bool) -> float:
    return s_max - (0.7 * s_min if non_welded_gb else s_min)


def _formula(v, ctx):
    code, n = v["code"], v["cycles"]
    s_max, s_min = v["stress_max"], v["stress_min"]
    if (s_max is None) != (s_min is None):
        raise CalcError(
            "missing_input",
            "The stress range needs both the maximum and the minimum stress of the cycle.",
            hint="Enter stress_max and stress_min (tension positive), or neither.",
        )
    if s_max is not None and s_min > s_max:
        raise CalcError(
            "invalid_value",
            "stress_min is greater than stress_max.",
            hint="Tension is positive and compression negative; the minimum is the algebraically smaller stress.",
        )
    out: dict[str, float] = {}
    if code == "gb_50017":
        if v["hss_under_wind"] == "yes" or v["threshold_stress_range"] is not None or v["yield_strength"] is not None:
            raise CalcError(
                "invalid_value",
                "hss_under_wind, threshold_stress_range and yield_strength belong to the AISC 360 check.",
                hint="Leave them out with code gb_50017.",
            )
        non_welded = v["detail"] == "non_welded"
        threshold = 5.0e4
        required = n >= threshold
        if required and non_welded and s_max is not None and s_max <= 0.0:
            required = False
            ctx.warn("no_tension", "Non-welded detail with no tensile stress in the cycle: no fatigue check (16.1.3).")
        out["cycle_threshold"] = threshold
        further = 1.0 if required else 0.0
        if s_max is not None:
            rng = stress_range(s_max, s_min, non_welded)
            out["stress_range"] = rng
            category = v["category"]
            if category is not None:
                shear = CATEGORIES[category][3] is None
                t, d = v["plate_thickness"], v["bolt_diameter"]
                if t is not None and d is not None:
                    raise CalcError(
                        "invalid_value",
                        "Both a plate thickness and a bolt diameter were given.",
                        hint="Enter plate_thickness for a transverse weld or bolt_diameter for a bolt in tension.",
                    )
                if shear and (t is not None or d is not None):
                    raise CalcError(
                        "out_of_scope",
                        f"The thickness factor does not apply to the shear category {category}.",
                        hint="Leave plate_thickness and bolt_diameter out for categories J1 to J3.",
                    )
                gamma = 1.0 if shear else thickness_factor(t, d)
                limit = gamma * CATEGORIES[category][4]
                out["thickness_factor"] = gamma
                out["threshold_stress_range"] = limit
                out["range_ratio"] = rng / limit
                if required and rng < limit:
                    further = 0.0
        elif v["category"] is not None:
            ctx.warn("category_unused", "A category was given without stresses; only the cycle count was checked.")
    else:
        if v["category"] is not None or v["plate_thickness"] is not None or v["bolt_diameter"] is not None:
            raise CalcError(
                "invalid_value",
                "category, plate_thickness and bolt_diameter belong to the GB 50017 check.",
                hint="Enter the AISC threshold F_TH from Table A-3.1 as threshold_stress_range instead.",
            )
        threshold = 20000.0
        required = n > threshold
        if required and v["hss_under_wind"] == "yes":
            required = False
            ctx.warn("hss_wind", "HSS in a building-type structure under code wind: no fatigue evaluation (3.1).")
        out["cycle_threshold"] = threshold
        further = 1.0 if required else 0.0
        if s_max is not None:
            rng = s_max - s_min
            out["stress_range"] = rng
            if v["threshold_stress_range"] is not None:
                out["threshold_stress_range"] = v["threshold_stress_range"]
                out["range_ratio"] = rng / v["threshold_stress_range"]
                if required and rng < v["threshold_stress_range"]:
                    further = 0.0
            if v["yield_strength"] is not None:
                peak = 0.66 * v["yield_strength"]
                out["peak_stress_limit"] = peak
                if max(abs(s_max), abs(s_min)) > peak * (1.0 + 1e-12):
                    ctx.warn("peak_exceeded", "The peak cyclic stress exceeds 0.66F_y (Appendix 3.1).")
    out["fatigue_check_required"] = 1.0 if required else 0.0
    out["further_evaluation_required"] = further
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Whether a fatigue check is needed (GB 50017, AISC 360)",
        version="1.1.0",
        summary=(
            "Decides whether a steel member or connection needs a fatigue check from the number of stress cycles "
            "(GB 50017 16.1.1, AISC 360 Appendix 3.1) and whether the stress range is below the cut-off limit "
            "(GB 50017 16.2.1) or the threshold F_TH (AISC), so that no further evaluation is needed."
        ),
        keywords=(
            "fatigue check required number of cycles",
            "AISC 20000 cycles fatigue threshold FTH",
            "GB 50017 fatigue 5×10^4 cycles cut-off limit",
            "fatigue screening stress range below threshold",
            "是否需要疲劳验算",
            "疲劳计算 循环次数 5×10^4",
            "疲劳截止限 快速验算",
            "应力幅 门槛值 美标 疲劳",
        ),
        inputs=(
            Param("code", "Standard.", kind="choice", choices=("gb_50017", "aisc_360")),
            Param("cycles", "Number of stress cycles n in the design life.", unit="1", symbol="n", hard_min=0.0),
            Param(
                "detail",
                "Welded or non-welded detail (GB: non-welded uses σ_max − 0.7σ_min and needs no check without tension).",
                kind="choice",
                choices=("welded", "non_welded"),
                default="welded",
                default_reason="Welded details govern most fatigue checks; the GB non-welded relief is opt-in.",
            ),
            Param(
                "stress_max",
                "Maximum stress of the cycle, tension positive (shear stress for GB categories J1 to J3).",
                unit="MPa",
                symbol="σ_max",
                required=False,
            ),
            Param(
                "stress_min",
                "Minimum stress of the cycle, tension positive.",
                unit="MPa",
                symbol="σ_min",
                required=False,
            ),
            Param(
                "category",
                "GB 50017 detail category of Annex K (for the cut-off limit).",
                kind="choice",
                choices=tuple(CATEGORIES),
                required=False,
            ),
            Param(
                "plate_thickness",
                "GB: plate thickness of a transverse fillet or butt weld (γ_t when over 25 mm).",
                unit="mm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_diameter",
                "GB: nominal diameter of a bolt in axial tension (γ_t when over 30 mm).",
                unit="mm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "threshold_stress_range",
                "AISC: threshold F_TH of the stress category from Table A-3.1.",
                unit="MPa",
                symbol="F_TH",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hss_under_wind",
                "AISC: HSS member of a building-type structure loaded by code-mandated wind.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The exemption applies only when stated.",
            ),
            Param(
                "yield_strength",
                "AISC: yield stress F_y, for the 0.66F_y limit on peak cyclic stress.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fatigue_check_required", "1 if the cycle count calls for a fatigue check, else 0.", "1"),
            Output(
                "further_evaluation_required",
                "1 if a full fatigue check is still needed after the threshold test, else 0.",
                "1",
            ),
            Output("cycle_threshold", "Cycle count that triggers the check (5×10^4 GB, 20,000 AISC).", "1"),
            Output("stress_range", "Stress range Δσ of the cycle.", "MPa", "Δσ"),
            Output("thickness_factor", "GB thickness factor γ_t.", "1", "γ_t"),
            Output("threshold_stress_range", "γ_t·[Δσ_L] at 10^8 cycles (GB) or F_TH (AISC).", "MPa"),
            Output("range_ratio", "Stress range divided by the threshold.", "1"),
            Output("peak_stress_limit", "AISC limit 0.66F_y on peak cyclic stress.", "MPa"),
        ),
        formulas=(
            "GB: check when n ≥ 5×10^4; AISC: when n > 20,000",
            "GB: Δσ = σ_max − σ_min (welded), σ_max − 0.7σ_min (non-welded)",
            "GB: no further check when Δσ < γ_t·[Δσ_L]_1e8, γ_t = (25/t)^0.25 or (30/d)^0.25",
            "AISC: no further evaluation when Δσ < F_TH; peak stress ≤ 0.66·F_y",
        ),
        assumptions=(
            "Stresses are nominal elastic stresses under the cyclic (characteristic) load, without stress "
            "concentration factors.",
            "For GB shear categories J1 to J3 the stress inputs are shear stresses.",
        ),
        limitations=(
            "GB 50017 16.1.2 exclusions (above 150 °C, sea water, stress-relieved welds, low-cycle fatigue) and "
            "the AISC limits (corrosion, above 150 °C) are not checked; use engineering judgement.",
            "The AISC threshold F_TH must be read from Table A-3.1 for the detail.",
            "When further evaluation is needed, use the full fatigue check (mechanical/W-602, mechanical/W-36).",
        ),
        sources=(GB_16, AISC_A3),
        related=("mechanical/W-606", "mechanical/G-8211", "mechanical/W-602", "mechanical/W-36"),
        formula=_formula,
    )
)
