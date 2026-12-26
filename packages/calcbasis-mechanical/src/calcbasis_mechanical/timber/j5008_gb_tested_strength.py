"""mechanical/J-5008 — characteristic strength of a timber product from tests (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import GB_SCOPE, gb50005, tolerance_factor

CALC_ID = "mechanical/J-5008"


def _formula(v, ctx):
    values = [row["strength"] for row in v["strengths"]]
    count = len(values)
    mean = sum(values) / count
    deviation = math.sqrt(sum((x - mean) ** 2 for x in values) / (count - 1))
    factor = tolerance_factor(count)
    out = {
        "characteristic": max(mean - factor * deviation, 0.0),
        "mean": mean,
        "deviation": deviation,
        "factor": factor,
        "scatter": deviation / mean,
        "lowest": min(values),
        "pieces": count,
    }
    if mean <= factor * deviation:
        ctx.warn(
            "too_scattered",
            "The results scatter so much that nothing is left. Look for groups that do not belong together.",
        )
    if v["moduli"]:
        out["mean_modulus"] = sum(row["modulus"] for row in v["moduli"]) / len(v["moduli"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic strength of a timber product from tests (GB 50005)",
        version="1.0.0",
        summary="Characteristic strength of laminated veneer lumber, dimension lumber or I-joists from the results of a test series: the 5 % value at a confidence of 75 %.",
        keywords=(
            "characteristic strength",
            "test series",
            "tolerance factor",
            "5 percent value",
            "LVL",
            "confidence",
            "强度标准值",
            "特征系数",
            "置信水平",
            "分位值",
            "旋切板胶合木",
            "规格材",
            "timber",
            "木结构",
            "GB 50005",
        ),
        inputs=(
            Param(
                "strengths",
                "Test results of one property, at least 10.",
                kind="table",
                fields=(
                    Param(
                        "strength",
                        "Strength of a piece.",
                        unit="MPa",
                        symbol="f_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=10,
                max_rows=300,
            ),
            Param(
                "moduli",
                "Modulus of elasticity of the pieces, if it was measured.",
                kind="table",
                fields=(
                    Param(
                        "modulus",
                        "Modulus of a piece.",
                        unit="MPa",
                        symbol="E_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=300,
                required=False,
            ),
        ),
        outputs=(
            Output("characteristic", "Characteristic strength.", "MPa", "f_k"),
            Output("mean", "Mean strength.", "MPa", "m"),
            Output("deviation", "Standard deviation.", "MPa", "S"),
            Output("factor", "Factor for the number of pieces.", "1", "k"),
            Output("scatter", "Coefficient of variation.", "1", "V"),
            Output("lowest", "Lowest result.", "MPa", "f_min"),
            Output("mean_modulus", "Mean modulus of elasticity.", "MPa", "E"),
            Output("pieces", "Number of pieces.", "1", "n"),
        ),
        formulas=(
            "f_k = m - k·S",
            "k: P(T(n-1; 1.645·√n) ≤ k·√n) = 0.75, noncentral t",
        ),
        assumptions=(
            "The strengths follow a normal distribution.",
            "The factor k comes from the noncentral t distribution. It gives back Table F.0.8 within 0.001 up to 900 pieces. From 1000 pieces on the table prints 1.645, a little less than the true value used here.",
        ),
        limitations=(
            GB_SCOPE,
            "This is the characteristic strength. The design strength needs a reliability analysis (F.0.9), which the standard does not turn into a formula.",
            "Annex F asks for an approved quality control of the factory, and for tests of each property that matters by itself.",
        ),
        sources=(
            gb50005("F.0.6 to F.0.10", "Equation F.0.7, the table of k and the rule for the modulus."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Tolerance factor",
                note="One-sided limit of a normal distribution, by numerical integration.",
            ),
        ),
        related=(
            "mechanical/J-5004",
            "mechanical/J-5005",
            "mechanical/J-5009",
        ),
        formula=_formula,
    )
)
