"""mechanical/C-9305 — Lean concrete columns (CFG) below a foundation (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, not_negative, positive, zero
from ._treated import PATTERN, SCOPE, depth_gain, replacement

CALC_ID = "mechanical/C-9305"


def _formula(v, ctx):
    d, area_base = v["diameter"], v["base_area"]
    served, share = replacement(d, v["pattern"], v["spacing"], v["spacing_2"], CALC_ID)
    area = math.pi * d**2 / 4.0
    single = math.pi * d * sum(r["shaft_resistance"] * r["thickness"] for r in v["layers"]) + v["tip_resistance"] * area
    if single <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column has no resistance.", hint="Check layers and tip_resistance."
        )
    capacity = v["column_factor"] * share * single / area + v["soil_factor"] * (1.0 - share) * v["soil_capacity"]
    gain = depth_gain(v["depth"], v["soil_unit_weight"], CALC_ID)
    corrected = capacity + gain
    needed = 4.0 * v["column_factor"] * single / area * (1.0 + gain / corrected) / 1000.0
    use = 100.0 * v["pressure"] / corrected
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "overloaded",
            f"The pressure of {v['pressure']:.4g} kPa is above the capacity of {corrected:.4g} kPa. Use longer or closer columns.",
        )
    widest = 6.0 if v["installation"] == "displacement" else 5.0
    closest = min(v["spacing"], v["spacing_2"] or v["spacing"]) / d
    farthest = max(v["spacing"], v["spacing_2"] or v["spacing"]) / d
    if closest < 3.0 * (1.0 - 1e-9) or farthest > widest * (1.0 + 1e-9):
        ctx.warn(
            "spacing",
            f"The columns stand {closest:.3g} to {farthest:.3g} diameters apart. The standard recommends 3 to {widest:.0f}.",
        )
    result = {
        "utilization": use,
        "composite_capacity": capacity,
        "corrected_capacity": corrected,
        "column_capacity": single,
        "replacement_ratio": share,
        "needed_strength": needed,
        "column_count": float(math.ceil(share * area_base / area * (1.0 - 1e-9))),
        "least_cushion": 400.0 * d,
        "largest_cushion": 600.0 * d,
        "column_length": sum(r["thickness"] for r in v["layers"]),
    }
    if v["cube_strength"] is not None:
        ratio = result["strength_utilization"] = 100.0 * needed / v["cube_strength"]
        if ratio > 100.0 * (1.0 + 1e-9):
            ctx.warn("weak_column", f"The mix needs a cube strength of {needed:.4g} MPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lean concrete columns (CFG) below a foundation (JGJ 79)",
        version="1.0.0",
        summary="Design of cement, fly ash and gravel columns below a raft or footing: capacity of a column, capacity of the ground, number of columns, strength of the mix and cushion, to JGJ 79-2012, 7.7.2.",
        keywords=(
            "CFG column",
            "CFG pile",
            "lean concrete column",
            "cement fly ash gravel",
            "rigid inclusion",
            "composite ground",
            "ground improvement",
            "水泥粉煤灰碎石桩",
            "CFG桩",
            "复合地基",
            "褥垫层厚度",
            "桩间距",
            "桩数",
            "面积置换率",
            "JGJ 79",
        ),
        inputs=(
            positive("pressure", "Mean pressure below the foundation, characteristic combination.", "kPa", "p_k"),
            positive("base_area", "Area of the foundation.", "m**2", "A"),
            positive("diameter", "Mean diameter of the columns.", "m", "d"),
            PATTERN,
            positive("spacing", "Distance between the columns, along the length for a rectangle.", "m", "s"),
            positive("spacing_2", "Distance across, for a rectangle only.", "m", "s_2", False),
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
            positive(
                "soil_capacity",
                "Characteristic capacity of the soil between the columns after the treatment. Without displacement take that of the natural ground.",
                "kPa",
                "f_sk",
            ),
            Param(
                "installation",
                "non_displacement: bored. displacement: driven or vibrated, also for one row below a wall.",
                kind="choice",
                choices=("non_displacement", "displacement"),
                default="non_displacement",
                default_reason="bored columns are the most common",
            ),
            Param(
                "column_factor",
                "Share of its capacity that the column reaches. Without local records 0.8 to 0.9.",
                unit="1",
                symbol="λ",
                default=0.8,
                default_reason="the lower value of the standard",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "soil_factor",
                "Share of its capacity that the soil reaches. Without local records 0.9 to 1.0.",
                unit="1",
                symbol="β",
                default=0.9,
                default_reason="the lower value of the standard",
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
                "cube_strength", "Mean 28-day strength of 150 mm cubes of the mix, for the check.", "MPa", "f_cu", False
            ),
        ),
        outputs=(
            Output("utilization", "Pressure over the corrected capacity.", "percent", "η"),
            Output("composite_capacity", "Characteristic capacity of the ground with columns.", "kPa", "f_spk"),
            Output("corrected_capacity", "The same with the gain from the depth.", "kPa", "f_spa"),
            Output("column_capacity", "Characteristic capacity of one column.", "kN", "R_a"),
            Output("replacement_ratio", "Share of the area that the columns take.", "1", "m"),
            Output("needed_strength", "Cube strength that the mix needs.", "MPa", "f_n"),
            Output("column_count", "Least number of columns.", "1", "n_c"),
            Output("least_cushion", "Lower end of the recommended cushion thickness.", "mm", "h_1"),
            Output("largest_cushion", "Upper end of the recommended cushion thickness.", "mm", "h_2"),
            Output("column_length", "Length of the columns.", "m", "L_p"),
            Output("strength_utilization", "Needed strength over the given one.", "percent", "η_c"),
        ),
        formulas=(
            "m = d²/d_e², d_e = 1.05·s in triangles, 1.13·s in squares, 1.13·√(s·s_2) in rectangles",
            "A_p = π·d²/4, R_a = π·d·Σ(q_si·l_pi) + q_p·A_p",
            "f_spk = λ·m·R_a/A_p + β·(1 − m)·f_sk",
            "f_spa = f_spk + γ_m·(d_b − 0.5 m), η = p_k/f_spa",
            "f_n = 4·λ·R_a/A_p·(1 + γ_m·(d_b − 0.5 m)/f_spa)",
            "n_c = m·A/A_p, rounded up",
            "h_1 = 0.4·d, h_2 = 0.6·d",
        ),
        assumptions=(
            "The columns stand only below the foundation, evenly over its area.",
            "The tip reaches its full resistance: α_p = 1.0 (7.7.2).",
        ),
        limitations=(
            SCOPE,
            "Usual diameters: 350 mm to 600 mm for bored and vibrated columns, 600 mm to 800 mm with slurry (7.7.2).",
            "Vibrated columns in loose sand or silt can raise the soil capacity to 1.2 to 1.5 times the natural one.",
            "Below thin rafts the columns belong near the columns and walls of the building, not evenly spread (7.7.2).",
            "Check the settlement with C-9304. Load tests decide in the end.",
        ),
        sources=(jgj79("7.1.5, 7.1.6, 7.7.2", "Capacity, strength, spacing, cushion and factors of CFG columns."),),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9303",
            "mechanical/C-9304",
            "mechanical/C-2104",
        ),
        formula=_formula,
    )
)
