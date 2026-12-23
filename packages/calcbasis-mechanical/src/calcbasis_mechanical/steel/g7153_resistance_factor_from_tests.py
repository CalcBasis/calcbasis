"""mechanical/G-7153 — resistance and safety factor from tests, AISI S100-16 K2.1."""

from __future__ import annotations

from math import exp, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100

CALC_ID = "mechanical/G-7153"


def _formula(v, ctx):
    rows = v["tests"]
    n = len(rows)
    tested = [row["tested"] for row in rows]
    predicted = [row["predicted"] for row in rows]
    with_model = [p > 0.0 for p in predicted]
    if any(with_model) and not all(with_model):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give a predicted strength for every test, or for none. No result is returned.",
            hint="Enter 0 in every row if there is no model. Then the mean of like tests is the nominal strength.",
        )
    mean = sum(tested) / n
    out = {"mean_tested": mean}
    if all(with_model):
        ratios = [a / b for a, b in zip(tested, predicted, strict=True)]
        pm = sum(ratios) / n
        mean_p = sum(predicted) / n
        cross = sum((a - mean) * (b - mean_p) for a, b in zip(tested, predicted, strict=True))
        spread = sqrt(sum((a - mean) ** 2 for a in tested) * sum((b - mean_p) ** 2 for b in predicted))
        if spread > 0.0:
            out["correlation"] = cross / spread
        if out.get("correlation", 0.0) < 0.80:
            ctx.warn(
                "poor_model",
                "The correlation of tests and model is below 0.80: the model may not be used on this basis.",
            )
        scatter = sqrt(sum((x - pm) ** 2 for x in ratios) / (n - 1)) / pm
    else:
        pm = 1.0
        scatter = sqrt(sum((x - mean) ** 2 for x in tested) / (n - 1)) / mean
        worst = max(abs(x / mean - 1.0) for x in tested)
        out["largest_deviation"] = worst
        if worst > 0.15 and n < 6:
            ctx.warn("more_tests", "A test is more than 15 % off the mean: at least three more tests are needed.")
    vp = max(scatter, 0.065)
    m = n - 1.0
    cp = 5.7 if n == 3 else (1.0 + 1.0 / n) * m / (m - 2.0)
    mm, vm, fm, vf = (v[key] for key in ("material_mean", "material_variation", "size_mean", "size_variation"))
    lsd = v["country"] == "canada"
    beta = v["reliability_index"]
    if beta is None:
        beta = (3.5 if v["component"] == "connection" else 2.5) + (0.5 if lsd else 0.0)
    calibration = 1.42 if lsd else 1.52
    total = sqrt(vm**2 + vf**2 + cp * vp**2 + 0.21**2)
    phi = calibration * mm * fm * pm * exp(-beta * total)
    out |= {
        "resistance_factor": phi,
        "test_scatter": scatter,
        "scatter_used": vp,
        "professional_factor": pm,
        "sample_factor": cp,
        "target_index": beta,
        "total_variation": total,
    }
    if not lsd:
        out["safety_factor"] = 1.6 / phi
    if not all(with_model):
        out["design_strength"] = phi * mean
        if not lsd:
            out["allowable_strength"] = mean * phi / 1.6
    return out


def _factor(name, text, symbol):
    return Param(
        name,
        f"{text}, from table K2.1.1-1 for the part.",
        unit="1",
        symbol=symbol,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=2.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Resistance factor and safety factor of cold-formed steel parts from tests (AISI S100 K2.1)",
        version="1.0.0",
        summary=(
            "Resistance factor φ and safety factor Ω from three or more strength tests of a cold-formed steel part or connection, "
            "with the scatter of the tests, a correction for few tests and the target reliability, alone or against a model."
        ),
        keywords=(
            "resistance factor from tests cold-formed steel",
            "safety factor from test results AISI S100 K2.1.1",
            "design by testing screws connectors",
            "correction factor CP small sample",
            "target reliability index calibration",
            "试验 确定 抗力系数 冷弯型钢 AISI S100",
            "试验结果 安全系数 可靠指标 变异系数",
            "连接件 试验 设计值 美标",
        ),
        inputs=(
            Param(
                "tests",
                "Strength tests, each with the strength that a design model predicts for the measured sizes, or 0 without a model.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    Param("tested", "Tested strength.", unit="kN", symbol="R_t", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "predicted",
                        "Strength predicted by the model, 0 in every row if there is no model.",
                        unit="kN",
                        symbol="R_n",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "component",
                "Kind of part, for the target reliability.",
                kind="choice",
                choices=("member", "connection"),
            ),
            _factor("material_mean", "Mean of the material factor", "M_m"),
            _factor("material_variation", "Coefficient of variation of the material factor", "V_M"),
            _factor("size_mean", "Mean of the fabrication factor", "F_m"),
            _factor("size_variation", "Coefficient of variation of the fabrication factor", "V_F"),
            Param(
                "country",
                "usa: factors for the United States and Mexico, with φ and Ω. canada: factors for limit states design.",
                kind="choice",
                choices=("usa", "canada"),
                default="usa",
                default_reason="LRFD and ASD.",
            ),
            Param(
                "reliability_index",
                "Target reliability index. Left out: that of the specification for the part.",
                unit="1",
                symbol="β_o",
                required=False,
                hard_min=1.0,
                hard_max=6.0,
            ),
        ),
        outputs=(
            Output("resistance_factor", "Resistance factor.", "1", "φ"),
            Output("safety_factor", "Safety factor for ASD.", "1", "Ω"),
            Output("design_strength", "Design strength of like tests.", "kN", "φ·R_n"),
            Output("allowable_strength", "Allowable strength of like tests.", "kN", "R_n/Ω"),
            Output("mean_tested", "Mean of the tests.", "kN", "R_m"),
            Output("correlation", "Correlation of tests and model.", "1", "C_c"),
            Output("largest_deviation", "Greatest deviation from the mean.", "1", "δ_max"),
            Output("test_scatter", "Coefficient of variation of the tests.", "1", "V_t", intermediate=True),
            Output("scatter_used", "The same, not below 0.065.", "1", "V_P", intermediate=True),
            Output("professional_factor", "Mean of tested over predicted.", "1", "P_m", intermediate=True),
            Output("sample_factor", "Correction for the number of tests.", "1", "C_P", intermediate=True),
            Output("target_index", "Target reliability index used.", "1", "β_o", intermediate=True),
            Output("total_variation", "Variation of strength and load together.", "1", "V", intermediate=True),
        ),
        formulas=(
            "φ = C_φ·M_m·F_m·P_m·e^(−β_o·V), Ω = 1.6/φ",
            "V = √(V_M² + V_F² + C_P·V_P² + 0.21²)",
            "C_φ = 1.52 (LRFD), 1.42 (LSD)",
            "β_o = 2.5 members, 3.5 connections (LRFD), 3.0 and 4.0 (LSD)",
            "C_P = (1 + 1/n)·m/(m − 2), m = n − 1, 5.7 for n = 3",
            "V_P = s/mean ≥ 0.065, of R_t or of R_t/R_n",
            "P_m = 1 without a model, else the mean of R_t/R_n",
        ),
        assumptions=(
            "The tests fail in the same way. The predictions use the measured sizes and strengths.",
            "The strengths are already reduced where the steel of the tests was stronger than specified.",
            "M_m, V_M, F_m and V_F come from table K2.1.1-1 of the specification, or from documented statistics.",
        ),
        limitations=(
            "Not for beams under uplift with the panel on the tension flange, which have their own factors.",
            "The model is confirmed only inside the range of sizes that was tested.",
            "Steels outside the list of AISI S100 A3.1 and very small connectors need their own material factor.",
        ),
        sources=(s100("K2.1.1, table K2.1.1-1, K2.1.2"),),
        related=("mechanical/G-7120", "mechanical/G-7123", "mechanical/G-7127"),
        formula=_formula,
    )
)
