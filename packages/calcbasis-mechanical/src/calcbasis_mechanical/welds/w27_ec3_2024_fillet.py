"""mechanical/W-27 — fillet weld resistance to EN 1993-1-8:2024, with the filler-metal alternative."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-27"

EN_1993_1_8_2024 = Source(
    title="EN 1993-1-8:2024, Eurocode 3: Design of steel structures — Part 1-8: Joints, clause 6.5.3 (design "
    "resistance of fillet welds), correlation factors by steel grade and the alternative resistance with the "
    "strength of the filler metal",
    publisher="CEN",
    year=2024,
    license_status="method_cited",
    note="The resistance conditions, the correlation factors and the filler metal values are restated as data "
    "in our own words; no text or complete table is reproduced. None of it was compared with the standard "
    "itself. The conditions, the alternative formula and the four filler metal rows were taken from a software "
    "vendor's published description of the 2024 edition (IDEA StatiCa, check of welds according to Eurocode). "
    "The correlation factors of S460, S550, S690 and S700 were taken from a doctoral thesis on high-strength "
    "hollow section joints that works on the draft of this edition. The factors of S235, S275 and S355 are those "
    "of the 2005 edition, which the vendor's description says did not change. The factor of S420 is from memory.",
)

# steel grade: (correlation factor of the 2024 edition, nominal yield strength in MPa)
GRADES: dict[str, tuple[float, float]] = {
    "S235": (0.80, 235.0),
    "S275": (0.85, 275.0),
    "S355": (0.90, 355.0),
    "S420": (0.88, 420.0),
    "S460": (0.85, 460.0),
    "S550": (0.95, 550.0),
    "S690": (1.10, 690.0),
    "S700": (1.10, 700.0),
}
# filler metal strength class: (ultimate strength of the filler metal in MPa, modified correlation factor)
FILLERS: dict[str, tuple[float, float]] = {
    "42": (500.0, 0.89),
    "46": (530.0, 0.85),
    "69": (770.0, 1.09),
    "89": (940.0, 1.19),
}
ALTERNATIVE_FROM = 460.0  # MPa: the alternative resistance is for steels of this yield strength and above


def strengths(grade: str, fu: float, gamma: float, filler: str | None) -> tuple[float, float | None]:
    """(standard design strength, alternative design strength or None) in MPa."""
    beta, _ = GRADES[grade]
    standard = fu / (beta * gamma)
    if filler is None:
        return standard, None
    filler_strength, beta_mod = FILLERS[filler]
    return standard, (0.25 * fu + 0.75 * filler_strength) / (beta_mod * gamma)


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
    grade, filler = v["steel_grade"], v["filler_class"]
    fu, gamma = v["ultimate_strength"], v["partial_factor"]
    beta, fy = GRADES[grade]
    if filler is not None and fy < ALTERNATIVE_FROM:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the alternative resistance with the filler metal strength "
            f"is for steels S460 and above, and the grade is {grade}. No result is returned.",
            hint="Omit filler_class to get the standard resistance for this grade.",
            details={"violations": ["filler_class is only used for S460 and above"]},
        )
    standard, alternative = strengths(grade, fu, gamma, filler)
    strength = alternative if alternative is not None else standard
    normal_limit = 0.9 * fu / gamma
    out = {
        "design_strength": strength,
        "design_strength_standard": standard,
        "correlation_factor": beta,
        "normal_stress_limit": normal_limit,
        "simplified_shear_strength": strength / math.sqrt(3.0),
    }
    if alternative is not None:
        out["design_strength_alternative"] = alternative
        out["filler_strength"] = FILLERS[filler][0]
        out["modified_correlation_factor"] = FILLERS[filler][1]
        if alternative < standard:
            ctx.warn(
                "alternative_is_lower",
                f"With this filler metal the alternative resistance ({alternative:.1f} MPa) is below the standard "
                f"one ({standard:.1f} MPa): the filler metal is weaker than the steel (undermatched). The lower "
                "value is used.",
            )
    elif fy >= ALTERNATIVE_FROM:
        ctx.warn(
            "filler_not_considered",
            f"For {grade} the 2024 edition offers an alternative resistance that counts the strength of the "
            "filler metal. Give filler_class to use it; with an undermatched filler metal it is the lower one.",
        )
    sigma = v["normal_stress_perpendicular"] or 0.0
    tau_perp = v["shear_stress_perpendicular"] or 0.0
    tau_par = v["shear_stress_parallel"] or 0.0
    if sigma or tau_perp or tau_par:
        equivalent = math.sqrt(sigma**2 + 3.0 * (tau_perp**2 + tau_par**2))
        use_equivalent = equivalent / strength
        use_normal = abs(sigma) / normal_limit
        out["equivalent_stress"] = equivalent
        out["utilization_equivalent"] = use_equivalent
        out["utilization_normal"] = use_normal
        out["utilization"] = max(use_equivalent, use_normal)
        if sigma < 0.0 and use_normal > use_equivalent:
            ctx.warn(
                "compressive_normal_stress",
                "σ⊥ is compressive and the normal stress condition governs. EN 1993-1-8 writes that condition "
                "as σ⊥ ≤ 0.9 f_u / γ_M2 without an absolute value, so a compressive σ⊥ is often read as "
                "satisfying it; this calculation applies it to |σ⊥|, the safe reading. With the literal "
                "reading the utilization is utilization_equivalent.",
            )
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The weld does not satisfy the check: utilization {out['utilization']:.2f} "
                f"({'equivalent stress' if use_equivalent >= use_normal else 'normal stress'} condition governs).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fillet weld resistance, EN 1993-1-8:2024 (with filler metal alternative)",
        version="1.1.0",
        summary=(
            "Design resistance of a fillet weld to the 2024 edition of EN 1993-1-8: the correlation factor of "
            "that edition by steel grade (S235 to S700), the standard design strength f_u / (β_w · γ_M2) and, for "
            "S460 and above, the alternative strength that counts the filler metal, (0.25 · f_u + 0.75 · f_u,FM) / "
            "(β_w,mod · γ_M2). With the three design stress components on the throat it also makes the "
            "directional check and returns the utilization. For the 2005 edition use mechanical/W-04 or W-10."
        ),
        keywords=(
            "EN 1993-1-8:2024",
            "Eurocode 3",
            "fillet weld",
            "directional method",
            "correlation factor",
            "filler metal strength",
            "high-strength steel",
            "S460",
            "S690",
            "undermatched weld",
            "角焊缝",
            "欧标 2024",
            "相关系数",
            "焊材强度",
            "高强钢",
        ),
        inputs=(
            Param(
                "steel_grade",
                "Steel grade of the weaker part joined. It sets the correlation factor of the 2024 edition: "
                + ", ".join(f"{name} {beta:g}" for name, (beta, _) in GRADES.items())
                + ".",
                kind="choice",
                choices=tuple(GRADES),
            ),
            Param(
                "ultimate_strength",
                "Nominal ultimate tensile strength f_u of the weaker part joined. No default: it depends on the "
                "steel grade, the product standard and the thickness.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=1000.0,
                range_reason="Structural steels S235 to S700 have f_u roughly between 300 and 1000 MPa.",
            ),
            Param(
                "filler_class",
                "Strength class of the filler metal, for the alternative resistance of S460 and above. Classes "
                "and the values used (f_u,FM in MPa, β_w,mod): "
                + ", ".join(f"{name}: {fu:g}, {beta:g}" for name, (fu, beta) in FILLERS.items())
                + ". Optional: omit for the standard resistance.",
                kind="choice",
                choices=tuple(FILLERS),
                required=False,
            ),
            _stress("normal_stress_perpendicular", "σ⊥", "Normal stress perpendicular to the throat section."),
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
            Output(
                "design_strength",
                "Design strength used for the check: the alternative one when a filler class is given, otherwise "
                "the standard one.",
                "MPa",
                "σ_w,Rd",
            ),
            Output("utilization", "Governing utilization (only when a stress is given). Must not exceed 1.", "1"),
            Output("design_strength_standard", "f_u / (β_w · γ_M2).", "MPa"),
            Output(
                "design_strength_alternative",
                "(0.25 · f_u + 0.75 · f_u,FM) / (β_w,mod · γ_M2) (only with a filler class).",
                "MPa",
            ),
            Output("correlation_factor", "Correlation factor β_w of the steel grade, 2024 edition.", "1", "β_w"),
            Output("normal_stress_limit", "0.9 · f_u / γ_M2.", "MPa"),
            Output(
                "simplified_shear_strength",
                "Design shear strength for the simplified method, design_strength / √3.",
                "MPa",
                "f_vw,d",
            ),
            Output("equivalent_stress", "√(σ⊥² + 3·(τ⊥² + τ∥²)) (only when a stress is given).", "MPa", "σ_eq"),
            Output("utilization_equivalent", "equivalent_stress / design_strength.", "1"),
            Output("utilization_normal", "|σ⊥| / normal_stress_limit.", "1"),
            Output("filler_strength", "Ultimate strength of the filler metal class.", "MPa", "f_u,FM", True),
            Output("modified_correlation_factor", "β_w,mod of the filler metal class.", "1", "β_w,mod", True),
        ),
        formulas=(
            "standard: σ_w,Rd = f_u / (β_w · γ_M2)",
            "alternative, S460 and above: σ_w,Rd = (0.25 · f_u + 0.75 · f_u,FM) / (β_w,mod · γ_M2)",
            "√(σ⊥² + 3·(τ⊥² + τ∥²)) ≤ σ_w,Rd   and   σ⊥ ≤ 0.9 · f_u / γ_M2",
            "f_vw,d = σ_w,Rd / √3   (simplified method)",
        ),
        assumptions=(
            "Stresses are design values (factored loads) acting on the throat section, uniformly over the throat.",
            "When a filler class is given, the alternative strength replaces the standard one, whether it is "
            "higher or lower. The limit on the normal stress stays 0.9 · f_u / γ_M2.",
            "The filler metal class is the strength class of the consumable standard (yield strength in tens of "
            "MPa); its ultimate strength and modified correlation factor are the tabulated values, not test values.",
        ),
        limitations=(
            "None of the values was compared with the standard itself; see the source note for where each came "
            "from. The correlation factor of S420 is from memory. Confirm against the standard before relying "
            "on the result.",
            "Grades between those listed (S500, S620 and others) are not covered.",
            "Static resistance only: no fatigue, no check of the parent metal or the heat-affected zone, which can "
            "govern in high-strength steel.",
            "Size and length rules and the long-joint reduction are not applied (mechanical/W-12 has those of the "
            "2005 edition).",
        ),
        sources=(EN_1993_1_8_2024,),
        related=("mechanical/W-04", "mechanical/W-10", "mechanical/W-12", "mechanical/W-01", "mechanical/W-03"),
        formula=_formula,
    )
)
