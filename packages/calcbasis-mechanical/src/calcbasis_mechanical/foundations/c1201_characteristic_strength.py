"""mechanical/C-1201 — Characteristic friction angle and cohesion from a set of tests (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007

CALC_ID = "mechanical/C-1201"


def _characteristic(values, name):
    """Mean, standard deviation, coefficient of variation, factor and characteristic value (Appendix E)."""
    n = len(values)
    mean = sum(values) / n
    if mean == 0.0:
        return 0.0, 0.0, 0.0, 1.0, 0.0
    spread = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))
    factor = 1.0 - (1.704 / math.sqrt(n) + 4.678 / n**2) * spread / mean
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the {name} scatters so much that no characteristic value is left.",
            hint="Check whether the samples come from one layer, take out faulty tests, or test more samples.",
        )
    return mean, spread, spread / mean, factor, factor * mean


def _formula(v, ctx):
    rows = v["tests"]
    n = len(rows)
    angle = _characteristic([row["friction_angle"] for row in rows], "friction angle")
    bond = _characteristic([row["cohesion"] for row in rows], "cohesion")
    if n < 6:
        ctx.warn("few_tests", f"There are {n} tests. The standard asks for at least 6 in each layer.")
    if max(angle[2], bond[2]) > 0.3:
        ctx.warn(
            "large_scatter",
            "One of the values scatters by more than 30 %. Check whether all samples come from the same layer.",
        )
    return {
        "friction_angle_characteristic": angle[4],
        "cohesion_characteristic": bond[4],
        "friction_angle_mean": angle[0],
        "cohesion_mean": bond[0],
        "friction_angle_variation": angle[2],
        "cohesion_variation": bond[2],
        "friction_angle_factor": angle[3],
        "cohesion_factor": bond[3],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic friction angle and cohesion from a set of tests (GB 50007)",
        version="1.0.0",
        summary="Mean, scatter, statistical factor and characteristic value of the friction angle and the cohesion from triaxial tests, by GB 50007-2011, Appendix E.",
        keywords=(
            "characteristic shear strength",
            "friction angle",
            "cohesion",
            "coefficient of variation",
            "statistical correction factor",
            "triaxial tests",
            "抗剪强度指标标准值",
            "内摩擦角标准值",
            "黏聚力标准值",
            "变异系数",
            "统计修正系数",
            "三轴试验",
            "GB 50007 附录E",
        ),
        inputs=(
            Param(
                "tests",
                "One row for each group of triaxial tests from the same layer.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    Param("friction_angle", "Friction angle of the group.", unit="deg", symbol="φ_i", hard_min=0.0),
                    Param("cohesion", "Cohesion of the group.", unit="kPa", symbol="c_i", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("friction_angle_characteristic", "Characteristic friction angle.", "deg", "φ_k"),
            Output("cohesion_characteristic", "Characteristic cohesion.", "kPa", "c_k"),
            Output("friction_angle_mean", "Mean friction angle.", "deg", "φ_m"),
            Output("cohesion_mean", "Mean cohesion.", "kPa", "c_m"),
            Output("friction_angle_variation", "Coefficient of variation of the friction angle.", "1", "δ_φ"),
            Output("cohesion_variation", "Coefficient of variation of the cohesion.", "1", "δ_c"),
            Output("friction_angle_factor", "Statistical factor of the friction angle.", "1", "ψ_φ"),
            Output("cohesion_factor", "Statistical factor of the cohesion.", "1", "ψ_c"),
        ),
        formulas=(
            "φ_m = Σφ_i/n, δ_φ = √((Σφ_i² − n·φ_m²)/(n − 1))/φ_m",
            "ψ_φ = 1 − (1.704/√n + 4.678/n²)·δ_φ, φ_k = ψ_φ·φ_m",
            "c_m = Σc_i/n, δ_c = √((Σc_i² − n·c_m²)/(n − 1))/c_m",
            "ψ_c = 1 − (1.704/√n + 4.678/n²)·δ_c, c_k = ψ_c·c_m",
        ),
        assumptions=("All tests are of the same kind, drained or undrained, and come from one layer.",),
        limitations=(
            SCOPE,
            "The friction angle and the cohesion are treated as independent. In tests on one soil a high angle often comes with a low cohesion.",
            "A layer that gets stronger with depth is not one population. Split it.",
        ),
        sources=(gb50007("Appendix E, 4.2.4", "Statistical factor for the shear strength; at least six groups."),),
        related=(
            "mechanical/C-2102",
            "mechanical/C-2201",
            "mechanical/C-1205",
        ),
        formula=_formula,
    )
)
