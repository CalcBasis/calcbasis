"""mechanical/C-9303 — Capacity and strength of one column in treated ground (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, not_negative, positive, zero
from ._treated import SCOPE, depth_gain

CALC_ID = "mechanical/C-9303"


def _formula(v, ctx):
    d = v["diameter"]
    area = math.pi * d**2 / 4.0
    shaft = math.pi * d * sum(r["shaft_resistance"] * r["thickness"] for r in v["layers"])
    tip = v["tip_factor"] * v["tip_resistance"] * area
    capacity = shaft + tip
    if capacity <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column has no resistance.", hint="Check layers and tip_resistance."
        )
    gain = depth_gain(v["depth"], v["soil_unit_weight"], CALC_ID)
    factor = 1.0
    if gain > 0.0:
        if v["corrected_capacity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: with a depth above 0.5 m the strength needs corrected_capacity.",
                hint="Take f_spa from C-9302, or set depth to 0 when the design does not use the gain from the depth.",
            )
        if v["corrected_capacity"] <= gain:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: corrected_capacity is not above the gain from the depth alone.",
                hint="It is the capacity of the composite ground with this gain.",
            )
        factor = 1.0 + gain / v["corrected_capacity"]
    needed = 4.0 * v["column_factor"] * capacity / area * factor / 1000.0
    result = {
        "column_capacity": capacity,
        "shaft_part": shaft,
        "tip_part": tip,
        "needed_strength": needed,
        "depth_increase": factor,
        "section_area": area,
        "column_length": sum(r["thickness"] for r in v["layers"]),
    }
    if v["cube_strength"] is not None:
        use = result["utilization"] = 100.0 * needed / v["cube_strength"]
        result["capacity_from_strength"] = capacity * v["cube_strength"] / needed
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "weak_column",
                f"The material needs {needed:.4g} MPa. With the given strength the column may carry only {result['capacity_from_strength']:.4g} kN.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and strength of one column in treated ground (JGJ 79)",
        version="1.0.0",
        summary="Characteristic capacity of a single bonded column from its shaft and tip, and the cube strength that its material needs, to JGJ 79-2012, 7.1.5 and 7.1.6.",
        keywords=(
            "水泥土搅拌桩",
            "一根水泥土搅拌桩",
            "one soil cement column",
            "composite ground",
            "soil cement column",
            "column capacity",
            "cube strength",
            "lean concrete column",
            "ground improvement",
            "增强体单桩承载力",
            "桩身强度",
            "复合地基",
            "桩端端阻力发挥系数",
            "立方体抗压强度",
            "单桩竖向承载力特征值",
            "水泥土桩",
            "JGJ 79",
        ),
        inputs=(
            positive("diameter", "Mean diameter of the columns.", "m", "d"),
            Param(
                "layers",
                "Soil along the column, one row for each layer.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Length of the column in the layer.", unit="m", symbol="l_pi", hard_min=0.0),
                    Param(
                        "shaft_resistance",
                        "Characteristic shaft resistance of the layer.",
                        unit="kPa",
                        symbol="q_si",
                        hard_min=0.0,
                    ),
                ),
            ),
            not_negative("tip_resistance", "Characteristic resistance of the soil at the tip.", "kPa", "q_p"),
            Param(
                "tip_factor",
                "Share of the tip resistance that the column reaches, by local records.",
                unit="1",
                symbol="α_p",
                default=1.0,
                default_reason="the value for lean concrete columns (7.7.2)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "column_factor",
                "Share of its capacity that the column reaches in the composite ground.",
                unit="1",
                symbol="λ",
                default=1.0,
                default_reason="on the safe side for the strength",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive(
                "cube_strength",
                "Mean 28-day strength of 150 mm cubes of the column material, for the check.",
                "MPa",
                "f_cu",
                False,
            ),
            zero(
                "depth",
                "Depth of the base below the ground.",
                "m",
                "d_b",
                "the gain from the depth is left out, on the safe side",
            ),
            positive(
                "soil_unit_weight",
                "Mean unit weight of the soil above the base, below water the effective one.",
                "kN/m**3",
                "γ_m",
                False,
            ),
            positive(
                "corrected_capacity",
                "Capacity of the composite ground with the gain from the depth (C-9302).",
                "kPa",
                "f_spa",
                False,
            ),
        ),
        outputs=(
            Output("column_capacity", "Characteristic capacity of the column from the soil.", "kN", "R_a"),
            Output("shaft_part", "Part from the shaft.", "kN", "R_s"),
            Output("tip_part", "Part from the tip.", "kN", "R_p"),
            Output("needed_strength", "Cube strength that the material needs.", "MPa", "f_n"),
            Output("depth_increase", "Factor on the strength from the depth of the base.", "1", "k_d"),
            Output("section_area", "Section of the column.", "m**2", "A_p"),
            Output("column_length", "Length of the column.", "m", "L_p"),
            Output("utilization", "Needed strength over the given one.", "percent", "η"),
            Output("capacity_from_strength", "Capacity of the column that the given strength allows.", "kN", "R_m"),
        ),
        formulas=(
            "A_p = π·d²/4",
            "R_s = π·d·Σ(q_si·l_pi), R_p = α_p·q_p·A_p",
            "R_a = R_s + R_p",
            "k_d = 1 + γ_m·(d_b − 0.5 m)/f_spa, 1 without the gain from the depth",
            "f_n = 4·λ·R_a·k_d/A_p",
            "η = f_n/f_cu, R_m = R_a·f_cu/f_n",
        ),
        assumptions=("The cubes are cured for 28 days under standard conditions.",),
        limitations=(
            SCOPE,
            "Soil cement columns have their own rule for the strength of the material (7.3.3 of the standard), which uses 90-day samples. This check does not replace it.",
            "For soil cement and jet grouted columns the tip resistance is the capacity of the soil there without correction.",
            "Load tests on single columns decide in the end (7.1.3).",
        ),
        sources=(jgj79("7.1.5, 7.1.6", "Capacity of a single column, and the strength of its material."),),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9304",
            "mechanical/C-9305",
        ),
        formula=_formula,
    )
)
