"""mechanical/G-9106 — GB 50017 criterion for a strongly braced frame."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9106"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.1, item 2, expression (8.3.1-6)",
    note="A frame is strongly braced, and its columns may use the no-sway effective length factors, when the "
    "storey sway stiffness of the bracing system satisfies S_b ≥ 4.4·[(1 + 100/f_y)·ΣN_bi − ΣN_0i], with "
    "ΣN_bi and ΣN_0i the sums of the axial buckling resistances of all frame columns of the storey computed "
    "with the no-sway and the sway effective length factors, and S_b the horizontal force divided by the "
    "storey drift angle it causes. The 2017 edition no longer gives rules for weakly braced frames. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)


def required_stiffness(braced_sum: float, sway_sum: float, yield_strength: float) -> float:
    """Right side of (8.3.1-6), in the units of the two sums."""
    return 4.4 * ((1.0 + 100.0 / yield_strength) * braced_sum - sway_sum)


def _formula(v, ctx):
    braced, sway = v["braced_resistance_sum"], v["sway_resistance_sum"]
    if sway > braced:
        raise CalcError(
            "invalid_value",
            "The resistance with sway effective lengths is larger than with no-sway effective lengths.",
            hint="ΣN_0i uses the longer, sway effective lengths, so it cannot exceed ΣN_bi. Check the two sums.",
        )
    need = required_stiffness(braced, sway, v["yield_strength"])
    out = {"required_stiffness": need}
    if v["bracing_stiffness"] is not None:
        out["utilization"] = need / v["bracing_stiffness"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "not_strongly_braced",
                "The bracing is below the limit for a strongly braced frame; use the sway effective lengths.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strongly braced frame criterion (GB 50017)",
        version="1.0.0",
        summary=(
            "Storey sway stiffness a bracing system (braced bay, shear wall) needs for the frame to count as "
            "strongly braced under GB 50017 clause 8.3.1, so that its columns may use the no-sway effective "
            "length factors, and the comparison with the stiffness provided."
        ),
        keywords=(
            "GB 50017 strongly braced frame",
            "bracing stiffness requirement frame",
            "braced frame criterion sway stiffness",
            "no-sway effective length condition",
            "强支撑框架",
            "支撑结构层侧移刚度",
            "强支撑判别",
            "有支撑框架 计算长度",
        ),
        inputs=(
            Param(
                "braced_resistance_sum",
                "Sum of the axial buckling resistances of all frame columns of the storey, with no-sway "
                "effective length factors.",
                unit="kN",
                symbol="ΣN_bi",
                **_POS,
            ),
            Param(
                "sway_resistance_sum",
                "The same sum with sway effective length factors.",
                unit="kN",
                symbol="ΣN_0i",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "bracing_stiffness",
                "Storey sway stiffness of the bracing: horizontal force divided by the storey drift angle.",
                unit="kN",
                symbol="S_b",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("required_stiffness", "Smallest S_b for a strongly braced frame.", "kN", "S_b,min"),
            Output("utilization", "S_b,min/S_b; not more than 1.0 for a strongly braced frame.", "1", "U"),
        ),
        formulas=("S_b ≥ 4.4·[(1 + 100/f_y)·ΣN_bi − ΣN_0i]",),
        assumptions=("The column resistances are φ·A·f with φ from the respective effective length.",),
        limitations=(
            "If the criterion is not met the frame is designed as unbraced; the standard gives no intermediate rule.",
            "The bracing must also be designed for strength under the lateral loads and stability forces.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2503", "mechanical/G-2508", "mechanical/G-4407"),
        formula=_formula,
    )
)
