"""mechanical/L-6206 — permitted seismic analysis procedures, ASCE 7-02 Table 9.5.2.5.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6206"


def permitted(category, group, light_frame, storeys, period, t_s, irregularity):
    """(index force, simplified, equivalent lateral force); the modal and history procedures are always permitted."""
    if category == "A":
        return True, True, True
    small = group == "I" and storeys <= (3 if light_frame else 2)
    if category in ("B", "C") or small:
        return False, small, True
    short = period < 3.5 * t_s
    lateral = (irregularity == "none" and short) or light_frame or (irregularity == "minor" and short)
    return False, False, lateral


def _formula(v, ctx):
    warn_edition(ctx)
    index, simple, lateral = permitted(
        v["design_category"],
        v["seismic_use_group"],
        v["light_frame"] == "yes",
        v["storeys"],
        v["period"],
        v["short_limit"],
        v["irregularity"],
    )
    if not lateral:
        ctx.warn(
            "dynamic_analysis",
            "The equivalent lateral force procedure is not permitted: use modal or response history analysis.",
        )
    return {
        "equivalent_lateral_force": float(lateral),
        "simplified_analysis": float(simple),
        "index_force": float(index),
        "period_limit": 3.5 * v["short_limit"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Permitted seismic analysis procedure (ASCE 7-02)",
        version="1.0.0",
        summary="Which analysis procedure ASCE 7-02 permits for a building under earthquake: index force, simplified, equivalent lateral force, or only a modal or response history analysis.",
        keywords=(
            "ASCE 7-02",
            "permitted analytical procedures",
            "equivalent lateral force permitted",
            "modal analysis required",
            "3.5 Ts",
            "seismic analysis selection",
            "美标地震",
            "地震分析方法选择",
            "振型分解反应谱法",
        ),
        inputs=(
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "seismic_use_group",
                "Seismic use group (mechanical/L-6008).",
                kind="choice",
                choices=("I", "II", "III"),
                default="I",
                default_reason="Ordinary building.",
            ),
            Param(
                "light_frame",
                "Light-framed construction.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Not light-framed.",
            ),
            Param("storeys", "Number of storeys.", symbol="N", whole=True, hard_min=1, hard_max=200),
            Param(
                "period",
                "Fundamental period (mechanical/L-6103).",
                unit="s",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "short_limit",
                "Period T_S = S_D1/S_DS (mechanical/L-6004).",
                unit="s",
                symbol="T_S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "irregularity",
                "none; minor = only plan types 2 to 5 or vertical types 4 and 5; other = any other irregularity (mechanical/L-6204, L-6205).",
                kind="choice",
                choices=("none", "minor", "other"),
            ),
        ),
        outputs=(
            Output(
                "equivalent_lateral_force",
                "Equivalent lateral force procedure: 1 = permitted, 0 = not permitted.",
                "1",
                "ELF",
            ),
            Output("simplified_analysis", "Simplified analysis: 1 = permitted, 0 = not permitted.", "1", "SA"),
            Output("index_force", "Index force analysis: 1 = permitted, 0 = not permitted.", "1", "IF"),
            Output("period_limit", "Period limit 3.5 T_S.", "s", "T_lim"),
        ),
        formulas=(
            "A: all procedures",
            "B, C: all but the index force; simplified only for Seismic Use Group I with ≤ 2 storeys (light frame ≤ 3)",
            "D, E, F: equivalent lateral force for such small buildings, for light frames, and for T < 3.5 T_S when regular or with minor irregularities",
        ),
        assumptions=("The modal, linear and nonlinear response history procedures are permitted in all cases.",),
        limitations=(
            "Later editions changed the table.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.5.1, Table 9.5.2.5.1", "Permitted analytical procedures."),),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6111",
            "mechanical/L-6204",
            "mechanical/L-6205",
        ),
        formula=_formula,
    )
)
