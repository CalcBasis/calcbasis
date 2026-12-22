"""mechanical/V-7104 — protection against local failure: triaxial stress limit of elastic analysis (ASME VIII-2 5.3.2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7104"

LOCAL_FAILURE = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 2, Part 5, 5.3.2: protection against local "
    "failure, elastic analysis",
    license_status="method_cited",
    note="The algebraic sum of the three linearized primary principal stresses (local membrane plus bending) at "
    "each point is limited to four times the allowable stress: σ_1 + σ_2 + σ_3 ≤ 4·S. The code text was not "
    "read; on 2026-12-22 the limit was found in a published analysis report that applies 5.3.2 (Pressure "
    "Vessel Engineering, PVEfea-9128). It guards against ductile fracture under high hydrostatic tension; "
    "compressive principal stresses reduce the sum.",
)


def _formula(v, ctx):
    total = v["principal_stress_1"] + v["principal_stress_2"] + v["principal_stress_3"]
    limit = 4.0 * v["allowable_stress"]
    ratio = total / limit
    if ratio > 1.0 + 1.0e-9:
        ctx.warn(
            "triaxial_limit_exceeded",
            f"The sum of the principal stresses, {total:.1f} MPa, exceeds 4·S = {limit:.1f} MPa.",
        )
    return {
        "principal_sum": total,
        "triaxial_limit": limit,
        "triaxial_ratio": ratio,
        "mean_stress": total / 3.0,
    }


def _principal(n: int) -> Param:
    return Param(
        f"principal_stress_{n}",
        f"Principal stress {n} of the linearized primary stress (P_L + P_b), tension positive.",
        unit="MPa",
        symbol=f"σ_{n}",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Triaxial stress limit for local failure (ASME VIII-2 5.3.2)",
        version="1.0.0",
        summary=(
            "Elastic-analysis check against local failure: the sum of the three primary principal stresses "
            "compared with four times the allowable stress."
        ),
        keywords=(
            "local failure",
            "triaxial stress",
            "sum of principal stresses",
            "4S limit",
            "design by analysis",
            "三轴应力",
            "局部失效",
            "主应力之和",
        ),
        inputs=(
            _principal(1),
            _principal(2),
            _principal(3),
            Param(
                "allowable_stress",
                "Allowable stress S at design temperature.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("triaxial_ratio", "Sum of principal stresses over 4·S.", "1", "η_3"),
            Output("principal_sum", "Sum of the three principal stresses.", "MPa", "Σσ"),
            Output("triaxial_limit", "Limit 4·S.", "MPa", "4S"),
            Output("mean_stress", "Mean (hydrostatic) stress.", "MPa", "σ_m"),
        ),
        formulas=("σ_1 + σ_2 + σ_3 ≤ 4·S",),
        assumptions=("The principal stresses are those of the linearized primary local membrane plus bending stress.",),
        limitations=(
            "The elastic-plastic route (strain limit damage) is not covered.",
            "Plastic collapse (V-7101), buckling and fatigue are separate checks.",
        ),
        sources=(LOCAL_FAILURE,),
        related=("mechanical/V-7101", "mechanical/V-7103", "mechanical/V-7102"),
        formula=_formula,
    )
)
