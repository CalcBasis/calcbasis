"""mechanical/C-9309 — Ground with two kinds of columns: bearing capacity (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive

CALC_ID = "mechanical/C-9309"
SCOPE = "Follows JGJ 79-2012. The standard asks for tests on site; the formulas are for a first design."


def _formula(v, ctx):
    a1, a2 = (math.pi * v[k] ** 2 / 4.0 for k in ("diameter_1", "diameter_2"))
    layout, s1, s2 = v["layout"], v["spacing_1"], v["spacing_2"]
    counts = (v["count_1"], v["count_2"], v["area"])
    if layout == "count":
        if None in counts:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the layout count needs count_1, count_2 and area.",
                hint="Count the columns below the footing.",
            )
        m1, m2 = counts[0] * a1 / counts[2], counts[1] * a2 / counts[2]
    else:
        if s1 is None or (layout == "rectangle") != (s2 is not None):
            raise CalcError(
                "missing_input" if s1 is None or layout == "rectangle" else "invalid_value",
                f"{CALC_ID}: the pattern does not fit the spacings.",
                hint="rectangle needs spacing_1 and spacing_2, diagonal needs spacing_1 only.",
            )
        cell = 2.0 * s1 * (s1 if layout == "diagonal" else s2)
        m1, m2 = a1 / cell, a2 / cell
    if m1 + m2 >= 0.6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the columns take {100 * (m1 + m2):.3g} % of the area.",
            hint="Check diameters and spacings; both are in m.",
        )
    soil, beta, own = v["soil_capacity"], v["soil_factor"], v["natural_capacity"]
    long = m1 * v["column_factor_1"] * v["column_capacity_1"] / a1
    granular = v["second_type"] == "granular"
    if granular:
        n = v["stress_ratio"]
        if n is None or v["column_capacity_2"] is not None or v["column_factor_2"] is not None:
            raise CalcError(
                "missing_input" if n is None else "invalid_value",
                f"{CALC_ID}: granular columns need stress_ratio and no column_capacity_2 or column_factor_2.",
                hint="stress_ratio is the stress on the stone column over that on the soil.",
            )
        if n < 1.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: stress_ratio is below 1.", hint="Stone columns are stiffer than the soil."
            )
        second = beta * m2 * n * soil
    else:
        if v["column_capacity_2"] is None or v["column_factor_2"] is None or v["stress_ratio"] is not None:
            raise CalcError(
                "missing_input" if v["stress_ratio"] is None else "invalid_value",
                f"{CALC_ID}: bonded columns need column_capacity_2 and column_factor_2 and no stress_ratio.",
                hint="Take the capacity from C-9303 or from a load test.",
            )
        second = m2 * v["column_factor_2"] * v["column_capacity_2"] / a2
    ground = beta * (1.0 - m1 - m2) * soil
    total = long + second + ground
    if own is None:
        own = soil
    one = long + beta * (1.0 - m1) * soil
    result = {
        "composite_capacity": total,
        "first_part": long,
        "second_part": second,
        "soil_part": ground,
        "replacement_1": m1,
        "replacement_2": m2,
        "modulus_factor": total / own,
    }
    if not granular:
        result |= {"long_only_capacity": one, "long_only_factor": one / own}
    if v["pressure"] is not None:
        result["utilization"] = 100.0 * v["pressure"] / total
        if v["pressure"] > total * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The pressure of {v['pressure']:.4g} kPa is above the capacity of {total:.4g} kPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ground with two kinds of columns: bearing capacity (JGJ 79)",
        version="1.0.0",
        summary="Bearing capacity of composite ground with two kinds of columns, such as long and short concrete columns, or concrete columns with stone columns between them, and the gain of the soil modulus for the settlement, to JGJ 79-2012, 7.9.",
        keywords=(
            "composite ground",
            "long and short columns",
            "two column types",
            "multi-type pile composite foundation",
            "CFG",
            "stone column",
            "area replacement ratio",
            "ground improvement",
            "多桩型复合地基",
            "长短桩复合地基",
            "面积置换率",
            "复合地基承载力",
            "压缩模量提高系数",
            "CFG桩加碎石桩",
            "JGJ 79",
        ),
        inputs=(
            Param(
                "second_type",
                "Second kind of column. bonded: with a strength of its own, like concrete or soil cement. granular: stone or sand.",
                kind="choice",
                choices=("bonded", "granular"),
            ),
            Param(
                "layout",
                "rectangle: both kinds alternate on a grid of spacing_1 by spacing_2. diagonal: two square grids of side spacing_1, the second one shifted by half a spacing both ways. count: from the number of columns below the footing.",
                kind="choice",
                choices=("rectangle", "diagonal", "count"),
            ),
            positive("diameter_1", "Diameter of the first, longer columns.", "m", "d_1"),
            positive("diameter_2", "Diameter of the second columns.", "m", "d_2"),
            positive("spacing_1", "First spacing, s1 of Figure 7.9.7.", "m", "s_1", False),
            positive("spacing_2", "Second spacing, for rectangle only.", "m", "s_2", False),
            Param(
                "count_1",
                "Number of first columns below the footing, for count.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            Param(
                "count_2",
                "Number of second columns below the footing, for count.",
                unit="1",
                symbol="n_2",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("area", "Area of the footing, for count.", "m**2", "A", False),
            positive("column_capacity_1", "Characteristic capacity of one first column (C-9303).", "kN", "R_a1"),
            Param(
                "column_factor_1",
                "Share of its capacity that a first column reaches, by tests or local records.",
                unit="1",
                symbol="λ_1",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive(
                "column_capacity_2",
                "Characteristic capacity of one second column. Bonded columns only.",
                "kN",
                "R_a2",
                False,
            ),
            Param(
                "column_factor_2",
                "Share of its capacity that a second column reaches. Bonded columns only.",
                unit="1",
                symbol="λ_2",
                hard_min=0.1,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "stress_ratio",
                "Stress on a stone column over the stress on the soil. Granular columns only.",
                "1",
                "n",
                False,
            ),
            positive(
                "soil_capacity",
                "Characteristic capacity of the soil between the columns after the treatment.",
                "kPa",
                "f_sk",
            ),
            Param(
                "soil_factor",
                "Share of its capacity that the soil reaches.",
                unit="1",
                symbol="β",
                hard_min=0.1,
                hard_max=1.0,
                default=0.9,
                default_reason="the lower end of 0.9 to 1.0 in 7.9.6 for places without records",
            ),
            positive(
                "natural_capacity",
                "Characteristic capacity of the soil before the treatment. Without it soil_capacity counts.",
                "kPa",
                "f_ak",
                False,
            ),
            positive("pressure", "Mean pressure below the base for the check.", "kPa", "p_k", False),
        ),
        outputs=(
            Output(
                "composite_capacity",
                "Characteristic bearing capacity of the ground with both kinds of columns.",
                "kPa",
                "f_spk",
            ),
            Output("utilization", "Pressure over that capacity.", "percent", "η"),
            Output("first_part", "Part of the first columns.", "kPa", "f_1"),
            Output("second_part", "Part of the second columns.", "kPa", "f_2"),
            Output("soil_part", "Part of the soil.", "kPa", "f_s"),
            Output("replacement_1", "Share of the area that the first columns take.", "1", "m_1"),
            Output("replacement_2", "Share of the area that the second columns take.", "1", "m_2"),
            Output("modulus_factor", "Factor on the soil modulus where both kinds of columns stand.", "1", "ζ_1"),
            Output("long_only_capacity", "Capacity with the first columns alone.", "kPa", "f_spk1"),
            Output("long_only_factor", "Factor on the soil modulus below the short columns.", "1", "ζ_2"),
        ),
        formulas=(
            "rectangle: m_1 = π·d_1²/(8·s_1·s_2), m_2 = π·d_2²/(8·s_1·s_2)",
            "diagonal: m_1 = π·d_1²/(8·s_1²), m_2 = π·d_2²/(8·s_1²)",
            "count: m_1 = n_1·π·d_1²/(4·A), m_2 = n_2·π·d_2²/(4·A)",
            "f_1 = m_1·λ_1·R_a1/A_p1, f_s = β·(1 − m_1 − m_2)·f_sk",
            "bonded: f_2 = m_2·λ_2·R_a2/A_p2",
            "granular: f_2 = β·m_2·n·f_sk",
            "f_spk = f_1 + f_2 + f_s, η = p_k/f_spk",
            "f_spk1 = f_1 + β·(1 − m_1)·f_sk",
            "ζ_1 = f_spk/f_ak, ζ_2 = f_spk1/f_ak",
        ),
        assumptions=(
            "A cushion lets columns and soil share the load.",
            "For stone columns f_sk already holds the gain of the soil from their installation.",
        ),
        limitations=(
            SCOPE,
            "For the layout diagonal the printed formula gives half of the columns that Figure 7.9.7(b) shows. The calculation follows the formula, on the safe side. Use count for the real number.",
            "The gain from the depth of the base is not included.",
            "Check the strength of the columns too (C-9303).",
            "The standard asks for load tests on ground with both kinds of columns (7.9.6).",
            "The settlement needs its own calculation with the raised moduli (C-9304).",
        ),
        sources=(jgj79("7.9.6 to 7.9.8", "Capacity, share of the area, and factors on the modulus."),),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9303",
            "mechanical/C-9304",
            "mechanical/C-9305",
        ),
        formula=_formula,
    )
)
