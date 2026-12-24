"""mechanical/C-6709 — Settlement and tilt limits of pile foundations (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, not_negative, positive
from ._piles import SCOPE

CALC_ID = "mechanical/C-6709"

_DIFFERENCE = {
    "masonry_wall": 0.002,
    "frame": 0.002,
    "infilled_edge_columns": 0.0007,
    "free_structure": 0.005,
    "crane_rail_along": 0.004,
    "crane_rail_across": 0.003,
}
_BUILDING = (24.0, 0.004), (60.0, 0.003), (100.0, 0.0025), (math.inf, 0.002)
_TOWER = (20.0, 0.008), (50.0, 0.006), (100.0, 0.005), (150.0, 0.004), (200.0, 0.003), (250.0, 0.002)
_SINKING = (100.0, 350.0), (200.0, 250.0), (250.0, 150.0)


def _pick(table, height):
    return next(limit for top, limit in table if height <= top * (1.0 + 1e-9))


def _formula(v, ctx):
    kind, height = v["structure"], v["height"]
    most = max(v["settlement_1"], v["settlement_2"])
    change = abs(v["settlement_1"] - v["settlement_2"])
    slope = _DIFFERENCE.get(kind)
    sinking = 120.0 if kind == "single_storey_bents" else None
    if kind in ("building", "simple_shear_wall_building", "tower"):
        if height is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: this structure needs height.", hint="Measure it from the ground outside."
            )
        if kind == "tower" and height > 250.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the table ends at towers of 250 m.", hint="Set the limits for the project."
            )
        slope = _pick(_TOWER if kind == "tower" else _BUILDING, height)
        if kind != "building":
            sinking = _pick(_SINKING, height) if kind == "tower" else 200.0
    result, uses = {"difference": change, "largest_settlement": most}, []
    if slope is not None:
        if v["distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the slope needs distance.",
                hint="Give the distance between the two points.",
            )
        tilt = change / (1000.0 * v["distance"])
        result |= {"tilt": tilt, "allowed_tilt": slope, "allowed_difference": 1000.0 * slope * v["distance"]}
        uses.append(tilt / slope)
    if sinking is not None:
        result["allowed_settlement"] = sinking
        uses.append(most / sinking)
    use = 100.0 * max(uses)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", f"The movement is {use:.4g} % of the allowed value.")
    return {"utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Settlement and tilt limits of pile foundations (JGJ 94)",
        version="1.0.0",
        summary="Allowed settlement, settlement difference and tilt of structures on piles to JGJ 94-2008, Table 5.5.4, compared with calculated settlements.",
        keywords=(
            "桩基框架相邻柱沉降差",
            "allowable pile settlement",
            "settlement limit",
            "differential settlement",
            "tilt of building on piles",
            "tower tilt",
            "桩基沉降变形允许值",
            "桩基变形允许值",
            "桩基沉降差",
            "桩基整体倾斜",
            "吊车轨面倾斜",
            "高耸结构桩基倾斜",
            "表5.5.4",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "structure",
                "masonry_wall: local tilt of a bearing wall. frame: frames, also with shear walls or a core. infilled_edge_columns: edge columns with masonry between them. free_structure: uneven settlement causes no forces. single_storey_bents: columns 6 m apart. crane_rail: tilt of the rails of a bridge crane. building: whole building with several floors. simple_shear_wall_building: tall shear wall building of simple shape. tower: chimneys, masts and the like.",
                kind="choice",
                choices=(
                    "masonry_wall",
                    "frame",
                    "infilled_edge_columns",
                    "free_structure",
                    "single_storey_bents",
                    "crane_rail_along",
                    "crane_rail_across",
                    "building",
                    "simple_shear_wall_building",
                    "tower",
                ),
            ),
            not_negative("settlement_1", "Settlement at the first point.", "mm", "s_1"),
            not_negative("settlement_2", "Settlement at the second point.", "mm", "s_2"),
            positive(
                "distance",
                "Distance between the two points: column spacing, or the two edges in the direction of the tilt.",
                "m",
                "l_0",
                False,
            ),
            positive("height", "Height of the building or tower above the ground outside.", "m", "H_g", False),
        ),
        outputs=(
            Output(
                "utilization",
                "Movement over the allowed value; the larger one if there are two limits.",
                "percent",
                "η",
            ),
            Output("tilt", "Difference over the distance.", "1", "i"),
            Output("allowed_tilt", "Allowed difference over the distance.", "1", "i_lim"),
            Output("difference", "Difference of the settlements.", "mm", "Δs"),
            Output("allowed_difference", "Allowed difference.", "mm", "Δs_lim"),
            Output("largest_settlement", "Larger of the two settlements.", "mm", "s_max"),
            Output("allowed_settlement", "Allowed settlement.", "mm", "s_lim"),
        ),
        formulas=(
            "Δs = |s_1 − s_2|, i = Δs/l_0, Δs_lim = i_lim·l_0",
            "η = max(i/i_lim, s_max/s_lim)",
            "walls, frames: i_lim = 0.002; infilled edge columns 0.0007; free 0.005",
            "crane rails: i_lim = 0.004 along, 0.003 across; bents: s_lim = 120 mm",
            "building up to 24, 60, 100 m and above: i_lim = 0.004, 0.003, 0.0025, 0.002",
            "tower up to 20, 50, 100 m: i_lim = 0.008, 0.006, 0.005",
            "tower up to 150, 200, 250 m: i_lim = 0.004, 0.003, 0.002",
            "tower up to 100, 200, 250 m: s_lim = 350, 250, 150 mm",
            "simple tall shear wall building: s_lim = 200 mm",
        ),
        assumptions=("A tilt counts between the two given points as a straight line.",),
        limitations=(
            SCOPE,
            "The table does not cover every structure. For others the limits follow from what the superstructure and its use can bear.",
            "The limits differ from those for footings on soil, see mechanical/C-3301 and mechanical/C-3302.",
        ),
        sources=(jgj94("5.5.4, Table 5.5.4", "Allowed values."),),
        related=(
            "mechanical/C-3301",
            "mechanical/C-3302",
            "mechanical/C-6701",
            "mechanical/C-6702",
        ),
        formula=_formula,
    )
)
