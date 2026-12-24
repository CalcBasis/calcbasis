"""mechanical/C-9302 — Bearing capacity of ground with columns (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive, zero
from ._treated import PATTERN, SCOPE, depth_gain, replacement

CALC_ID = "mechanical/C-9302"


def _formula(v, ctx):
    d, soil = v["diameter"], v["soil_capacity"]
    served, share = replacement(d, v["pattern"], v["spacing"], v["spacing_2"], CALC_ID)
    area = math.pi * d**2 / 4.0
    bonded = v["column_type"] == "bonded"
    if (v["column_capacity"] is None) == bonded:
        raise CalcError(
            "missing_input" if bonded else "invalid_value",
            f"{CALC_ID}: column_capacity belongs to bonded columns.",
            hint="Bonded columns need column_capacity (C-9303), granular ones stress_ratio.",
        )
    if (v["stress_ratio"] is None) != bonded:
        raise CalcError(
            "invalid_value" if bonded else "missing_input",
            f"{CALC_ID}: stress_ratio belongs to granular columns.",
            hint="Granular columns need stress_ratio, bonded ones column_capacity (C-9303).",
        )
    factors = (v["column_factor"], v["soil_factor"])
    if bonded and None in factors:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bonded columns need column_factor and soil_factor.",
            hint="The standard gives values for each kind of column, for lean concrete 0.8 to 0.9 and 0.9 to 1.0 (7.7.2).",
        )
    if not bonded and factors != (None, None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_factor and soil_factor belong to bonded columns.",
            hint="Leave them out for granular columns.",
        )
    if bonded:
        columns = v["column_factor"] * share * v["column_capacity"] / area
        ground = v["soil_factor"] * (1.0 - share) * soil
    else:
        if v["stress_ratio"] < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stress_ratio is below 1, so the columns would be softer than the soil.",
                hint="It is the stress on the column over the stress on the soil.",
            )
        columns = share * v["stress_ratio"] * soil
        ground = (1.0 - share) * soil
    capacity = columns + ground
    corrected = capacity + depth_gain(v["depth"], v["soil_unit_weight"], CALC_ID)
    result = {
        "composite_capacity": capacity,
        "corrected_capacity": corrected,
        "replacement_ratio": share,
        "served_diameter": served,
        "column_part": columns,
        "soil_part": ground,
        "area_per_column": area / share,
    }
    if v["pressure"] is not None:
        use = result["utilization"] = 100.0 * v["pressure"] / corrected
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "overloaded", f"The pressure of {v['pressure']:.4g} kPa is above the capacity of {corrected:.4g} kPa."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of ground with columns (JGJ 79)",
        version="1.0.0",
        summary="Bearing capacity of composite ground with stone columns or with bonded columns such as soil cement or lean concrete, from the share of the area that the columns take, to JGJ 79-2012, 7.1.5.",
        keywords=(
            "composite ground",
            "composite foundation",
            "stone column",
            "soil cement column",
            "area replacement ratio",
            "stress ratio",
            "ground improvement",
            "复合地基",
            "复合地基承载力",
            "面积置换率",
            "桩土应力比",
            "碎石桩",
            "水泥土搅拌桩",
            "散体桩",
            "等效圆直径",
            "JGJ 79",
        ),
        inputs=(
            Param(
                "column_type",
                "granular: stone or sand columns that lean on the soil. bonded: columns with a strength of their own, such as soil cement or lean concrete.",
                kind="choice",
                choices=("granular", "bonded"),
            ),
            positive("diameter", "Mean diameter of the columns.", "m", "d"),
            PATTERN,
            positive("spacing", "Distance between the columns, along the length for a rectangle.", "m", "s"),
            positive("spacing_2", "Distance across, for a rectangle only.", "m", "s_2", False),
            positive(
                "soil_capacity",
                "Characteristic bearing capacity of the soil between the columns after the treatment.",
                "kPa",
                "f_sk",
            ),
            positive(
                "stress_ratio",
                "Stress on the column over the stress on the soil. Granular columns only.",
                "1",
                "n",
                False,
            ),
            positive(
                "column_capacity",
                "Characteristic capacity of one column (C-9303). Bonded columns only.",
                "kN",
                "R_a",
                False,
            ),
            Param(
                "column_factor",
                "Share of its capacity that the column reaches, by local records. Bonded columns only.",
                unit="1",
                symbol="λ",
                required=False,
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "soil_factor",
                "Share of its capacity that the soil reaches, by local records. Bonded columns only.",
                unit="1",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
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
                "pressure",
                "Mean pressure below the base, characteristic combination, for the check.",
                "kPa",
                "p_k",
                False,
            ),
        ),
        outputs=(
            Output("composite_capacity", "Characteristic bearing capacity of the composite ground.", "kPa", "f_spk"),
            Output("corrected_capacity", "The same with the gain from the depth of the base.", "kPa", "f_spa"),
            Output("replacement_ratio", "Share of the area that the columns take.", "1", "m"),
            Output("served_diameter", "Diameter of the round area that one column serves.", "m", "d_e"),
            Output("column_part", "Part of the capacity from the columns.", "kPa", "f_p"),
            Output("soil_part", "Part of the capacity from the soil.", "kPa", "f_s"),
            Output("area_per_column", "Area that one column serves.", "m**2", "A_e"),
            Output("utilization", "Pressure over the corrected capacity.", "percent", "η"),
        ),
        formulas=(
            "triangle: d_e = 1.05·s, square: d_e = 1.13·s",
            "rectangle: d_e = 1.13·√(s·s_2)",
            "m = d²/d_e², A_p = π·d²/4, A_e = A_p/m",
            "granular: f_spk = [1 + m·(n − 1)]·f_sk",
            "bonded: f_spk = λ·m·R_a/A_p + β·(1 − m)·f_sk",
            "f_spa = f_spk + γ_m·(d_b − 0.5 m)",
            "η = p_k/f_spa",
        ),
        assumptions=(
            "The parts f_p and f_s add up to f_spk.",
            "The factor of the depth is 1.0 and that of the width 0 for treated ground (3.0.4).",
        ),
        limitations=(
            SCOPE,
            "The factors λ, β and n come from local records. For lean concrete columns see C-9305.",
            "The capacity needs load tests on site (7.1.3).",
            "For bonded columns also check the strength of the column (C-9303), and the settlement (C-9304).",
        ),
        sources=(
            jgj79("3.0.4, 7.1.5", "Area ratio, capacity with granular and with bonded columns, depth correction."),
        ),
        related=(
            "mechanical/C-9303",
            "mechanical/C-9304",
            "mechanical/C-9305",
            "mechanical/C-2104",
        ),
        formula=_formula,
    )
)
