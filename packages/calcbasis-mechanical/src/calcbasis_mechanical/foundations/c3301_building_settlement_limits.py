"""mechanical/C-3301 — Settlement and tilt limits of buildings (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, gb55003, not_negative, positive

CALC_ID = "mechanical/C-3301"

_COLUMNS = {"frame": (0.002, 0.003), "infilled_edge_columns": (0.0007, 0.001), "free_structure": (0.005, 0.005)}


def _formula(v, ctx):
    kind, height = v["structure"], v["building_height"]
    soft = v["ground"] == "high_compressibility"
    if kind in _COLUMNS:
        limit = _COLUMNS[kind][soft]
    elif kind == "masonry_wall":
        limit = 0.003 if soft else 0.002
        if not 6.0 * (1.0 - 1e-9) <= v["distance"] <= 10.0 * (1.0 + 1e-9):
            ctx.warn("wall_length", "The local tilt of a wall is measured between two points 6 to 10 m apart.")
    else:
        if height is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the tilt of a whole building needs building_height.",
                hint="Measure it from the ground outside.",
            )
        limit = 0.004 if height <= 24.0 else 0.003 if height <= 60.0 else 0.0025 if height <= 100.0 else 0.002
    change = abs(v["settlement_1"] - v["settlement_2"])
    tilt = change / (1000.0 * v["distance"])
    use = 100.0 * tilt / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", f"The difference of {change:.4g} mm is {use:.4g} % of the allowed value.")
    result = {
        "utilization": use,
        "tilt": tilt,
        "allowed_tilt": limit,
        "difference": change,
        "allowed_difference": 1000.0 * limit * v["distance"],
    }
    if kind == "whole_building":
        mean = (v["settlement_1"] + v["settlement_2"]) / 2.0
        result["mean_settlement"] = mean
        if mean > 200.0 * (1.0 + 1e-9):
            ctx.warn(
                "mean_settlement", "The mean settlement is above 200 mm, the limit for tall buildings of simple shape."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement and tilt limits of buildings (GB 50007)",
        version="1.0.0",
        summary="Allowed differential settlement between columns, local tilt of masonry walls and overall tilt of a building to GB 50007-2011, 5.3.4, compared with calculated settlements.",
        keywords=(
            "allowable settlement",
            "differential settlement",
            "tilt of building",
            "angular distortion",
            "地基变形允许值",
            "沉降差",
            "相邻柱基的沉降差",
            "局部倾斜",
            "整体倾斜",
            "表5.3.4",
            "GB 50007",
        ),
        inputs=(
            Param(
                "structure",
                "What is checked. frame: two columns of a frame. infilled_edge_columns: edge columns with masonry between them. free_structure: columns of a structure that uneven settlement does not strain. masonry_wall: two points of a bearing wall. whole_building: two opposite edges.",
                kind="choice",
                choices=("frame", "infilled_edge_columns", "free_structure", "masonry_wall", "whole_building"),
            ),
            Param(
                "ground",
                "Compressibility of the ground.",
                kind="choice",
                choices=("medium_or_low_compressibility", "high_compressibility"),
            ),
            not_negative("settlement_1", "Final settlement at the first point.", "mm", "s_1"),
            not_negative("settlement_2", "Final settlement at the second point.", "mm", "s_2"),
            positive("distance", "Distance between the two points.", "m", "l"),
            positive(
                "building_height",
                "Height of the building above the ground outside, for whole_building.",
                "m",
                "H_g",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Tilt over the allowed tilt.", "percent", "η"),
            Output("tilt", "Difference over the distance.", "1", "θ"),
            Output("allowed_tilt", "Allowed tilt.", "1", "θ_a"),
            Output("difference", "Difference of the two settlements.", "mm", "Δs"),
            Output("allowed_difference", "Allowed difference over this distance.", "mm", "Δs_a"),
            Output("mean_settlement", "Mean of the two settlements, for a whole building.", "mm", "s_m"),
        ),
        formulas=(
            "Δs = |s_1 − s_2|, θ = Δs/l, η = θ/θ_a, Δs_a = θ_a·l",
            "frame: θ_a = 0.002, high compressibility 0.003",
            "infilled edge columns: 0.0007, 0.001; free structure: 0.005",
            "masonry wall: 0.002, 0.003",
            "whole building: 0.004, 0.003, 0.0025, 0.002 for H_g ≤ 24, ≤ 60, ≤ 100, > 100 m",
        ),
        assumptions=("The settlements are final values from the quasi-permanent loads.",),
        limitations=(
            SCOPE,
            "Clause 5.3.4 has lost its mandatory force to GB 55003-2021, 4.2.6, which asks for limits that suit the structure. The values are still the usual ones.",
            "Sheds with cranes have further limits in Table 5.3.4. For towers and chimneys use mechanical/C-3302.",
        ),
        sources=(
            gb50007("5.3.4, Table 5.3.4", "Allowed deformation of the ground."),
            gb55003("4.2.6", "Limits that suit the structure."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3003",
            "mechanical/C-3302",
            "mechanical/C-1001",
        ),
        formula=_formula,
    )
)
