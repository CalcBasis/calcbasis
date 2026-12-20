"""mechanical/G-6313 — GB 50017 cast steel joints: von Mises check of the principal stresses, 12.4."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6313"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.4.2, expression (12.4.2) and its commentary; 12.4.5",
    note="√(½[(σ1 − σ2)² + (σ2 − σ3)² + (σ3 − σ1)²]) ≤ β_f·f with σ1, σ2, σ3 the principal stresses under "
    "design loads; β_f = 1.2 when all principal stresses are compressive, 1.0 when all are tensile (and then "
    "σ1 ≤ 1.1f), 1.1 otherwise. The commentary bases this on the fourth strength theory. 12.4.5: wall thickness "
    "preferably not above 150 mm and wall thickness change slope not above 1/5. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-20.",
)


def strength_factor(stresses: tuple[float, float, float]) -> float:
    """β_f of 12.4.2 (tension positive)."""
    if all(s < 0.0 for s in stresses):
        return 1.2
    if all(s > 0.0 for s in stresses):
        return 1.0
    return 1.1


def _formula(v, ctx):
    s = tuple(sorted((v["principal_stress_1"], v["principal_stress_2"], v["principal_stress_3"]), reverse=True))
    s1, s2, s3 = s
    f = v["design_strength"]
    eq = math.sqrt(0.5 * ((s1 - s2) ** 2 + (s2 - s3) ** 2 + (s3 - s1) ** 2))
    beta = strength_factor(s)
    out = {
        "equivalent_stress": eq,
        "strength_factor": beta,
        "allowable_stress": beta * f,
        "utilization": eq / (beta * f),
    }
    if out["utilization"] > 1.0 + 1e-12:
        ctx.warn("stress_exceeded", "The equivalent stress exceeds β_f·f (12.4.2).")
    if beta == 1.0:
        out["tension_utilization"] = s1 / (1.1 * f)
        if s1 > 1.1 * f * (1.0 + 1e-12):
            ctx.warn("tension_exceeded", "With all principal stresses tensile, σ1 must not exceed 1.1f.")
    if v["wall_thickness"] is not None and v["wall_thickness"] > 150.0:
        ctx.warn("wall_too_thick", "12.4.5: the wall thickness should preferably not exceed 150 mm.")
    if v["thickness_slope"] is not None and v["thickness_slope"] > 0.2:
        ctx.warn("thickness_change_steep", "12.4.5: the slope of a wall thickness change should not exceed 1/5.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="GB 50017 cast steel joint stress check (12.4.2)",
        version="1.0.0",
        summary=(
            "Checks a point of a cast steel joint by GB 50017-2017 12.4.2: the von Mises equivalent of the three "
            "principal stresses from a finite element or hand analysis against β_f·f, with β_f = 1.2 when all are "
            "compressive, 1.0 when all are tensile (plus σ1 ≤ 1.1f) and 1.1 otherwise. Flags the 12.4.5 limits "
            "on wall thickness and thickness change."
        ),
        keywords=(
            "GB 50017",
            "cast steel joint",
            "cast steel node",
            "principal stress",
            "von Mises",
            "fourth strength theory",
            "国标",
            "铸钢节点",
            "主应力",
            "折算应力",
            "强度增大系数",
            "第四强度理论",
        ),
        inputs=(
            Param(
                "principal_stress_1",
                "A principal stress σ (tension positive); order does not matter.",
                unit="MPa",
                symbol="σ_1",
            ),
            Param("principal_stress_2", "Second principal stress (tension positive).", unit="MPa", symbol="σ_2"),
            Param("principal_stress_3", "Third principal stress (tension positive).", unit="MPa", symbol="σ_3"),
            Param(
                "design_strength",
                "Design strength f of the cast steel (GB 50017 table 4.4.4 for the grade and thickness).",
                unit="MPa",
                symbol="f",
                soft_min=150.0,
                soft_max=400.0,
                range_reason="Cast steels of GB 50017 table 4.4.4 lie in this range.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness of the casting, for the 12.4.5 check (optional).",
                unit="mm",
                symbol="t_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness_slope",
                "Slope of the steepest wall thickness change, e.g. 0.2 for 1/5 (optional).",
                symbol="i_t",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("utilization", "σ_eq/(β_f·f).", "1"),
            Output("equivalent_stress", "von Mises equivalent stress σ_eq.", "MPa", "σ_eq"),
            Output("allowable_stress", "β_f·f.", "MPa"),
            Output("tension_utilization", "σ1/(1.1f), when all principal stresses are tensile.", "1"),
            Output("strength_factor", "β_f.", "1", "β_f", intermediate=True),
        ),
        formulas=(
            "σ_eq = √(½[(σ1 − σ2)² + (σ2 − σ3)² + (σ3 − σ1)²]) ≤ β_f·f   (12.4.2)",
            "β_f = 1.2 (all compressive), 1.0 (all tensile, σ1 ≤ 1.1f), 1.1 otherwise",
        ),
        assumptions=("A principal stress of exactly zero is neither tensile nor compressive, so β_f = 1.1 then.",),
        limitations=(
            "The principal stresses come from the user's analysis; 12.4.3 allows finite element analysis and tests.",
            "Welded hollow spheres and bolted spheres (JGJ 7) are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6205",),
        formula=_formula,
    )
)
