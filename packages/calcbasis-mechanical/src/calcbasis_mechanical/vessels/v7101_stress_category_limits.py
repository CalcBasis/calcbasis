"""mechanical/V-7101 — stress categories and their limits in elastic stress analysis (ASME VIII-2 5.2.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7101"

PART_5 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 2, Part 5, 5.2.2 and 5.5.6: elastic stress "
    "analysis, protection against plastic collapse and ratcheting",
    license_status="method_cited",
    note="Equivalent stresses of the linearized categories are limited to: general primary membrane P_m ≤ S; local "
    "primary membrane P_L ≤ S_PL; primary membrane plus bending P_L + P_b ≤ S_PL; range of primary plus "
    "secondary P_L + P_b + Q ≤ S_PS. S_PL = 1.5·S (the larger of 1.5·S and S_y is allowed when the "
    "yield-to-tensile ratio is at most 0.70 and S is not time dependent). S_PS is the larger of 3·S and 2·S_y, "
    "S and S_y being averages of the values at the highest and lowest temperature of the cycle (3·S only when "
    "the yield-to-tensile ratio exceeds 0.70 or S is time dependent). The code text was not read; on "
    "2026-12-22 the limits S, 1.5·S and the larger of 3·S and 2·S_y (the latter up to a ratio of 0.70) were "
    "found in a published analysis report to these rules (Pressure Vessel Engineering, PVEfea-9128). The "
    "alternative of S_y for S_PL is not shown there and is restated from memory. GB/T 4732 (formerly JB 4732) "
    "uses the same structure with its design stress intensity S_m.",
)

PL_BASIS = ("one_and_half_s", "larger_of_1_5_s_and_yield")
PS_BASIS = ("three_s", "larger_of_3_s_and_2_yield")
NAMES = (
    ("general_membrane", "membrane_ratio", "P_m"),
    ("local_membrane", "local_ratio", "P_L"),
    ("membrane_plus_bending", "bending_ratio", "P_L + P_b"),
    ("primary_plus_secondary", "secondary_ratio", "P_L + P_b + Q"),
)


def _formula(v, ctx):
    s, yield_ = v["allowable_stress"], v["yield_strength"]
    needs_yield = v["local_limit_basis"] == PL_BASIS[1] or v["secondary_limit_basis"] == PS_BASIS[1]
    if needs_yield and yield_ is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the chosen limit basis needs the yield strength.",
            hint="Give yield_strength, or choose one_and_half_s and three_s.",
        )
    s_pl = max(1.5 * s, yield_) if v["local_limit_basis"] == PL_BASIS[1] else 1.5 * s
    s_ps = max(3.0 * s, 2.0 * yield_) if v["secondary_limit_basis"] == PS_BASIS[1] else 3.0 * s
    limits = (s, s_pl, s_pl, s_ps)
    out = {"membrane_limit": s, "local_limit": s_pl, "secondary_limit": s_ps}
    worst, failed = 0.0, []
    given = False
    for (name, ratio_name, label), limit in zip(NAMES, limits, strict=True):
        stress = v[name]
        if stress is None:
            continue
        given = True
        ratio = stress / limit
        out[ratio_name] = ratio
        worst = max(worst, ratio)
        if ratio > 1.0 + 1.0e-9:
            failed.append(f"{label} = {stress:.1f} MPa exceeds {limit:.1f} MPa")
    if not given:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one equivalent stress to check.",
            hint="general_membrane, local_membrane, membrane_plus_bending or primary_plus_secondary.",
        )
    out["governing_ratio"] = worst
    if failed:
        ctx.warn("limit_exceeded", "; ".join(failed) + ".")
    return out


def _stress(name: str, text: str, symbol: str, required: bool = False, zero: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Stress category limits in elastic analysis (ASME VIII-2 Part 5)",
        version="1.0.0",
        summary=(
            "Limits on the linearized stress categories of an elastic design-by-analysis check: general and "
            "local primary membrane, primary membrane plus bending, and the primary plus secondary range, with "
            "the utilisation of each."
        ),
        keywords=(
            "stress categorization",
            "primary membrane",
            "primary plus secondary",
            "1.5S 3S limit",
            "design by analysis",
            "应力分类",
            "一次应力",
            "二次应力",
            "应力强度限值",
        ),
        inputs=(
            _stress("allowable_stress", "Allowable stress S at design temperature.", "S", required=True, zero=False),
            _stress("yield_strength", "Yield strength S_y at temperature (optional).", "S_y", zero=False),
            _stress("general_membrane", "Equivalent general primary membrane stress (optional).", "P_m"),
            _stress("local_membrane", "Equivalent local primary membrane stress (optional).", "P_L"),
            _stress("membrane_plus_bending", "Equivalent primary membrane plus bending stress (optional).", "P_L+P_b"),
            _stress(
                "primary_plus_secondary",
                "Equivalent stress range of primary plus secondary stress (optional).",
                "P_L+P_b+Q",
            ),
            Param(
                "local_limit_basis",
                "S_PL as 1.5·S, or the larger of 1.5·S and S_y.",
                kind="choice",
                choices=PL_BASIS,
                default=PL_BASIS[0],
                default_reason="1.5·S applies to every material; the S_y alternative needs a yield-to-tensile "
                "ratio of at most 0.70",
            ),
            Param(
                "secondary_limit_basis",
                "S_PS as 3·S, or the larger of 3·S and 2·S_y.",
                kind="choice",
                choices=PS_BASIS,
                default=PS_BASIS[0],
                default_reason="3·S applies to every material; the 2·S_y alternative needs a yield-to-tensile "
                "ratio of at most 0.70",
            ),
        ),
        outputs=(
            Output("governing_ratio", "Largest stress over its limit.", "1", "η"),
            Output("membrane_ratio", "P_m over S.", "1", "P_m/S"),
            Output("local_ratio", "P_L over S_PL.", "1", "P_L/S_PL"),
            Output("bending_ratio", "P_L + P_b over S_PL.", "1", "(P_L+P_b)/S_PL"),
            Output("secondary_ratio", "P_L + P_b + Q over S_PS.", "1", "(P_L+P_b+Q)/S_PS"),
            Output("membrane_limit", "Limit on general membrane stress.", "MPa", "S"),
            Output("local_limit", "Limit on local membrane and on membrane plus bending.", "MPa", "S_PL"),
            Output("secondary_limit", "Limit on the primary plus secondary range.", "MPa", "S_PS"),
        ),
        formulas=(
            "P_m ≤ S",
            "P_L ≤ S_PL, P_L + P_b ≤ S_PL, S_PL = 1.5·S (or max(1.5·S, S_y))",
            "P_L + P_b + Q ≤ S_PS, S_PS = 3·S (or max(3·S, 2·S_y))",
        ),
        assumptions=(
            "The stresses are equivalent (von Mises) stresses of the linearized components, already assigned to "
            "their categories (V-7102 linearizes, V-7103 gives the equivalent stress).",
        ),
        limitations=(
            "Assigning a stress to a category is a judgement the code guides with a table by location and load; "
            "it is not done here.",
            "Local failure (triaxial limit), buckling, fatigue and the simplified elastic-plastic route when "
            "S_PS is exceeded are separate checks.",
        ),
        sources=(PART_5,),
        related=("mechanical/V-7102", "mechanical/V-7103", "mechanical/V-7013"),
        formula=_formula,
    )
)
