"""mechanical/G-3407 — elastic shear stress check τ = V·S/(I·t), EN 1993-1-1 clause 6.2.6(4)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3407"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6(4), 6.2.6(5)",
    note="Elastic verification at a point of the cross-section: τ_Ed/(f_y/(√3·γ_M0)) ≤ 1.0 with τ_Ed = "
    "V_Ed·S/(I·t). For I- and H-sections with A_f/A_w ≥ 0.6 the web stress may be taken as V_Ed/A_w. Method "
    "cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    stress = v["design_shear"] * 1000.0 * v["first_moment"] / (v["inertia"] * v["thickness"])
    limit = v["yield_strength"] / (math.sqrt(3.0) * v["gamma_m0"])
    utilization = stress / limit
    if utilization > 1.0:
        ctx.warn(
            "shear_stress_exceeded",
            f"The shear stress is {utilization:.2f} times the limit f_y/(√3·γ_M0).",
        )
    return {"utilization": utilization, "shear_stress": stress, "limit_stress": limit}


register(
    Calculation(
        id=CALC_ID,
        name="Elastic shear stress check (EN 1993-1-1 6.2.6(4))",
        version="1.0.0",
        summary=(
            "Elastic shear check at a point of a cross-section to Eurocode 3: the shear stress V·S/(I·t) is "
            "compared with f_y/(√3·γ_M0). It is the check to use when the plastic shear resistance does not "
            "apply, for example for sections that are not I-shaped, for built-up sections or at a welded joint "
            "between plates."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.6",
            "elastic shear",
            "shear stress",
            "VS/It",
            "Jourawski",
            "first moment of area",
            "欧标",
            "弹性受剪",
            "剪应力",
            "面积矩",
        ),
        inputs=(
            Param("design_shear", "Design shear force.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param(
                "first_moment",
                "First moment of area, about the centroidal axis, of the part of the section beyond the point "
                "checked. It is largest at the centroidal axis.",
                unit="mm**3",
                symbol="S",
                **_POS,
            ),
            Param("inertia", "Second moment of area of the whole section.", unit="mm**4", symbol="I", **_POS),
            Param("thickness", "Thickness at the point checked.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "Yield strength for the thickness used. No default: it depends on the grade and thickness.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Grades S235 to S700 covered by EN 1993-1-1 and EN 1993-1-12 lie in this range.",
                **_POS,
            ),
            Param(
                "gamma_m0",
                "Partial factor for resistance of cross-sections.",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value in EN 1993-1-1 clause 6.1; the national annex may set another",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "τ_Ed·√3·γ_M0/f_y; must not exceed 1.0.", "1"),
            Output("shear_stress", "Design shear stress at the point.", "MPa", "τ_Ed"),
            Output("limit_stress", "f_y/(√3·γ_M0).", "MPa", intermediate=True),
        ),
        formulas=(
            "τ_Ed = V_Ed·S/(I·t)",
            "τ_Ed/(f_y/(√3·γ_M0)) ≤ 1.0",
        ),
        assumptions=("The section stays elastic and the shear acts through the shear centre.",),
        limitations=(
            "Shear buckling of slender webs is not checked (G-3408 gives the slenderness limits).",
            "Stresses from torsion are not included.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3406", "mechanical/G-3409", "mechanical/G-4111"),
        formula=_formula,
    )
)
