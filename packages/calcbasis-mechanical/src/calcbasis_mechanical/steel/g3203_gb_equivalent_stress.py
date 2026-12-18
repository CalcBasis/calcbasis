"""mechanical/G-3203 — equivalent stress under bending, shear and local compression, GB 50017 clause 6.1.5."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3203"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.1.5",
    note="Equivalent stress √(σ² + σ_c² − σ·σ_c + 3·τ²) ≤ β_1·f at a point of the web with large normal, shear and local compressive stresses; β_1 = 1.2 when σ and σ_c have opposite signs and 1.1 when they have the same sign or σ_c = 0. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    s, sc, tau = v["normal_stress"], v["local_stress"], v["shear_stress"]
    equivalent = math.sqrt(s**2 + sc**2 - s * sc + 3.0 * tau**2)
    beta = 1.2 if s * sc < 0.0 else 1.1
    out = {"equivalent_stress": equivalent, "beta_1": beta, "utilization": equivalent / (beta * v["design_strength"])}
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The equivalent stress check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent stress under bending, shear and local compression (GB 50017)",
        version="1.0.0",
        summary=(
            "Equivalent stress check by GB 50017 clause 6.1.5 at a point of a beam web where the bending "
            "stress, the shear stress and the local compressive stress are all large, such as the edge of the "
            "web at an intermediate support or under a concentrated load: √(σ² + σ_c² − σ·σ_c + 3·τ²) ≤ β_1·f. "
            "β_1 is 1.2 when σ and σ_c have opposite signs and 1.1 when they have the same sign or σ_c is zero."
        ),
        keywords=(
            "GB 50017",
            "equivalent stress",
            "combined stress",
            "bending shear local compression",
            "von Mises beam web",
            "国标",
            "折算应力",
            "弯剪共同作用",
            "局部压应力",
            "腹板计算高度边缘",
        ),
        inputs=(
            Param(
                "normal_stress",
                "Bending stress σ at the point (edge of the web depth), from M·y_1/I_n. Tension positive, "
                "compression negative.",
                unit="MPa",
                symbol="σ",
            ),
            Param(
                "shear_stress",
                "Shear stress τ at the same point, from V·S/(I·t_w).",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel for the grade and thickness, for example 215 MPa for Q235 and "
                "305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=150.0,
                soft_max=500.0,
                range_reason="Design strengths of the grades in GB 50017 (Q235 to Q460) lie in this range.",
            ),
            Param(
                "local_stress",
                "Local stress σ_c at the same point, with the same sign convention; under a load bearing on "
                "the flange it is compressive, so negative.",
                unit="MPa",
                symbol="σ_c",
                default=0.0,
                default_reason="no concentrated load at the section",
            ),
        ),
        outputs=(
            Output("utilization", "Equivalent stress over β_1·f.", "1"),
            Output("equivalent_stress", "√(σ² + σ_c² − σ·σ_c + 3·τ²).", "MPa", "σ_eq"),
            Output("beta_1", "Strength increase factor: 1.2 or 1.1.", "1", "β_1"),
        ),
        formulas=(
            "σ_eq = √(σ² + σ_c² − σ·σ_c + 3·τ²) ≤ β_1·f",
            "β_1 = 1.2 when σ and σ_c have opposite signs; β_1 = 1.1 when they have the same sign or σ_c = 0",
        ),
        assumptions=("σ, σ_c and τ act at the same point of the web, with σ and σ_c positive in tension.",),
        limitations=(
            "The stresses themselves come from clauses 6.1.1, 6.1.3 and 6.1.4 and are not calculated here.",
            "A local check: the bending, shear and local compression strengths are also checked on their own.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3202", "mechanical/G-3201", "mechanical/G-4111"),
        formula=_formula,
    )
)
