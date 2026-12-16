"""mechanical/W-04 — fillet weld resistance check, directional method (EN 1993-1-8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

EN_1993_1_8_DIRECTIONAL = Source(
    title="EN 1993-1-8, Eurocode 3: Design of steel structures — Part 1-8: Design of joints, "
    "design resistance of fillet welds (directional method and simplified method)",
    publisher="CEN",
    license_status="method_cited",
    note="The two resistance conditions are cited and restated. The table of correlation factors is not "
    "reproduced: the correlation factor is an input.",
)


def _stress(name: str, symbol: str, meaning: str) -> Param:
    return Param(
        name,
        f"{meaning} Design value. Optional: omit if zero.",
        unit="MPa",
        symbol=symbol,
        required=False,
        hard_min=-1.0e4,
        hard_max=1.0e4,
    )


def _formula(v, ctx):
    sigma = v["normal_stress_perpendicular"] or 0.0
    tau_perp = v["shear_stress_perpendicular"] or 0.0
    tau_par = v["shear_stress_parallel"] or 0.0
    if not (sigma or tau_perp or tau_par):
        raise CalcError(
            "out_of_scope",
            "mechanical/W-04 does not apply to these inputs: all three throat stress components are zero or "
            "missing. No result is returned.",
            hint="Give at least one of normal_stress_perpendicular, shear_stress_perpendicular, "
            "shear_stress_parallel (design stresses on the weld throat).",
            details={"violations": ["no stress given"]},
        )
    fu, beta, gamma = v["ultimate_strength"], v["correlation_factor"], v["partial_factor"]
    equivalent = math.sqrt(sigma**2 + 3.0 * (tau_perp**2 + tau_par**2))
    strength = fu / (beta * gamma)
    normal_limit = 0.9 * fu / gamma
    use_equivalent = equivalent / strength
    use_normal = abs(sigma) / normal_limit
    utilization = max(use_equivalent, use_normal)
    if sigma < 0.0 and use_normal > use_equivalent:
        ctx.warn(
            "compressive_normal_stress",
            "σ⊥ is compressive and the normal stress condition governs. EN 1993-1-8 writes that condition "
            "as σ⊥ ≤ 0.9 f_u / γ_M2 without an absolute value, so a compressive σ⊥ is often read as "
            "satisfying it; this calculation applies it to |σ⊥|, the safe reading. With the literal "
            "reading the utilization is utilization_equivalent.",
        )
    if utilization > 1.0:
        ctx.warn(
            "resistance_exceeded",
            f"The weld does not satisfy the directional method: utilization {utilization:.2f} "
            f"({'equivalent stress' if use_equivalent >= use_normal else 'normal stress'} condition governs).",
        )
    return {
        "utilization": utilization,
        "equivalent_stress": equivalent,
        "design_strength": strength,
        "utilization_equivalent": use_equivalent,
        "normal_stress_limit": normal_limit,
        "utilization_normal": use_normal,
        "simplified_shear_strength": fu / (math.sqrt(3.0) * beta * gamma),
    }


register(
    Calculation(
        id="mechanical/W-04",
        name="Fillet weld resistance check, directional method (EN 1993-1-8)",
        version="1.1.0",
        summary=(
            "Checks a fillet weld against the directional method of EN 1993-1-8 from the three design stress "
            "components on the throat section: normal stress perpendicular to the throat, shear perpendicular to "
            "the weld axis and shear parallel to the weld axis. Returns the equivalent stress, the design strength "
            "f_u / (β_w · γ_M2), both utilizations and, for comparison, the design shear strength of the simplified "
            "method. The steel's ultimate strength and correlation factor are inputs. For structural steels within "
            "the scope of EN 1993-1-8."
        ),
        keywords=(
            "directional method",
            "EN 1993-1-8",
            "Eurocode 3",
            "fillet weld resistance",
            "correlation factor",
            "beta w",
            "weld check",
            "simplified method",
            "方向法",
            "角焊缝强度校核",
            "欧洲规范",
            "相关系数",
        ),
        inputs=(
            _stress(
                "normal_stress_perpendicular",
                "σ⊥",
                "Normal stress perpendicular to the throat section.",
            ),
            _stress(
                "shear_stress_perpendicular",
                "τ⊥",
                "Shear stress in the plane of the throat, perpendicular to the weld axis.",
            ),
            _stress(
                "shear_stress_parallel",
                "τ∥",
                "Shear stress in the plane of the throat, parallel to the weld axis.",
            ),
            Param(
                "ultimate_strength",
                "Nominal ultimate tensile strength f_u of the weaker part joined. No default: it depends on the "
                "steel grade and thickness.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=750.0,
                range_reason="Structural steels covered by EN 1993-1-8 have f_u roughly between 300 and 750 MPa.",
            ),
            Param(
                "correlation_factor",
                "Correlation factor β_w for the steel grade, from EN 1993-1-8 (between 0.8 for the lowest grades "
                "and 1.0 for high-strength grades). No default: it depends on the steel grade.",
                symbol="β_w",
                hard_min=0.5,
                hard_max=1.5,
                soft_min=0.8,
                soft_max=1.0,
                range_reason="EN 1993-1-8 gives correlation factors between 0.8 and 1.0.",
            ),
            Param(
                "partial_factor",
                "Partial factor γ_M2 for the resistance of welds.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Value recommended in EN 1993-1-8; the National Annex of the country of use may set "
                "a different value.",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("utilization", "Governing utilization: the larger of the two below. Must not exceed 1.", "1"),
            Output("equivalent_stress", "√(σ⊥² + 3·(τ⊥² + τ∥²)).", "MPa", "σ_eq"),
            Output("design_strength", "f_u / (β_w · γ_M2).", "MPa"),
            Output("utilization_equivalent", "equivalent_stress / design_strength.", "1"),
            Output("normal_stress_limit", "0.9 · f_u / γ_M2.", "MPa"),
            Output("utilization_normal", "|σ⊥| / normal_stress_limit.", "1"),
            Output(
                "simplified_shear_strength",
                "Design shear strength of the simplified method, f_vw,d = f_u / (√3 · β_w · γ_M2). The resultant "
                "throat stress from mechanical/W-03 may be compared with this value regardless of its direction.",
                "MPa",
                "f_vw,d",
                intermediate=True,
            ),
        ),
        formulas=(
            "√(σ⊥² + 3·(τ⊥² + τ∥²)) ≤ f_u / (β_w · γ_M2)",
            "σ⊥ ≤ 0.9 · f_u / γ_M2",
            "f_vw,d = f_u / (√3 · β_w · γ_M2)   (simplified method)",
        ),
        assumptions=(
            "Stresses are design values (factored loads) acting on the throat section, uniformly over the throat.",
            "The normal stress parallel to the weld axis is not considered, as in EN 1993-1-8.",
            "For a symmetric equal-leg fillet loaded by a force perpendicular to one leg, the throat plane is at "
            "45°, so a throat stress f (force / throat area) splits into σ⊥ = τ⊥ = f / √2.",
        ),
        limitations=(
            "Decomposing the load into σ⊥, τ⊥ and τ∥ is the user's task; this calculation only applies the "
            "resistance conditions.",
            "Static resistance only: no fatigue, and no check of the parent metal.",
            "Edition: the conditions and the range of correlation factors are those of EN 1993-1-8:2005 (clause "
            "4.5.3). EN 1993-1-8:2024 (clause 6.5.3) keeps the same conditions but changes the correlation factor "
            "of S420 and S460, covers steels up to S700 and adds an alternative resistance for S460 and above "
            "that counts the strength of the filler metal. For the 2024 edition use mechanical/W-27.",
            "The reduction for long welds and the rules for minimum weld size and length are not applied here.",
            "Only for steels and welds within the scope of EN 1993-1-8; not for aluminium or stainless steel.",
        ),
        sources=(EN_1993_1_8_DIRECTIONAL,),
        related=(
            "mechanical/W-01",
            "mechanical/W-03",
            "mechanical/W-06",
            "mechanical/W-10",
            "mechanical/W-12",
            "mechanical/W-27",
        ),
        formula=_formula,
    )
)
