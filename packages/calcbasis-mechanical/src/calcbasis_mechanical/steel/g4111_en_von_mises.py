"""mechanical/G-4111 — elastic yield criterion at a point of the cross-section, EN 1993-1-1 clause 6.2.1(5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4111"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.1(5) (2005 edition)",
    note="Elastic verification at the critical point of the cross-section: (σ_x/f_yd)² + (σ_z/f_yd)² − (σ_x/f_yd)·(σ_z/f_yd) + 3·(τ/f_yd)² ≤ 1 with f_yd = f_y/γ_M0. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    sx, sz, tau = v["longitudinal_stress"], v["transverse_stress"], v["shear_stress"]
    equivalent = math.sqrt(sx**2 + sz**2 - sx * sz + 3.0 * tau**2)
    limit = v["yield_strength"] / v["gamma_m0"]
    out = {"equivalent_stress": equivalent, "utilization": equivalent / limit, "criterion": (equivalent / limit) ** 2}
    if out["utilization"] > 1.0:
        ctx.warn("yield_exceeded", f"The equivalent stress is {out['utilization']:.2f} times f_y/γ_M0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic yield criterion, von Mises stress (EN 1993-1-1 6.2.1)",
        version="1.0.0",
        summary=(
            "Elastic verification at a point of a steel cross-section by EN 1993-1-1 clause 6.2.1(5): the "
            "longitudinal stress σ_x, the transverse stress σ_z and the shear stress τ at the point are "
            "combined by the von Mises criterion and compared with f_y/γ_M0. It applies to any class of "
            "section (class 4 with effective properties) and is conservative, since it allows no plastic "
            "redistribution."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "von Mises",
            "yield criterion",
            "equivalent stress",
            "elastic verification",
            "combined stress",
            "欧标",
            "折算应力",
            "等效应力",
            "屈服准则",
            "弹性校核",
        ),
        inputs=(
            Param(
                "longitudinal_stress",
                "Design longitudinal stress σ_x,Ed at the point. Tension positive, compression negative.",
                unit="MPa",
                symbol="σ_x",
            ),
            Param(
                "yield_strength",
                "Yield strength f_y for the steel grade and thickness, for example 355 MPa for S355 up to 40 mm. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
            ),
            Param(
                "transverse_stress",
                "Design transverse stress σ_z,Ed at the point, same sign convention.",
                unit="MPa",
                symbol="σ_z",
                default=0.0,
                default_reason="no transverse stress, the usual case away from concentrated loads",
            ),
            Param(
                "shear_stress",
                "Design shear stress τ_Ed at the point.",
                unit="MPa",
                symbol="τ",
                default=0.0,
                default_reason="no shear at the point",
                hard_min=0.0,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0 for cross-section resistance.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("utilization", "Equivalent stress over f_y/γ_M0.", "1"),
            Output("equivalent_stress", "Von Mises stress √(σ_x² + σ_z² − σ_x·σ_z + 3·τ²).", "MPa", "σ_eq"),
            Output(
                "criterion", "Left side of the code expression, the square of the utilization.", "1", intermediate=True
            ),
        ),
        formulas=(
            "(σ_x/f_yd)² + (σ_z/f_yd)² − (σ_x/f_yd)·(σ_z/f_yd) + 3·(τ/f_yd)² ≤ 1,   f_yd = f_y/γ_M0",
            "σ_eq = √(σ_x² + σ_z² − σ_x·σ_z + 3·τ²) ≤ f_y/γ_M0",
        ),
        assumptions=("The three stresses act at the same point and come from an elastic analysis of the section.",),
        limitations=(
            "The stresses are inputs. Class 1 and 2 sections usually gain from the plastic interaction rules instead.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3406", "mechanical/G-3101", "mechanical/G-3203"),
        formula=_formula,
    )
)
