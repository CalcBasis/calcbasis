"""mechanical/R-8104 — Shear keys and rough surfaces of precast members (JGJ 1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    need_together,
)
from .r8301_lifting_loads import jgj1

CALC_ID = "mechanical/R-8104"
# least depth of a key and least roughness in mm (6.5.5)
PLACES = {
    "beam_end": (30.0, 6.0),
    "column_foot": (30.0, 6.0),
    "wall_side": (20.0, None),
    "wall_top_or_bottom": (None, 6.0),
    "slab_top": (None, 4.0),
}


def _formula(v, ctx):
    place = v["surface"]
    least, rough = PLACES[place]
    faults = 0
    result = {"least_rough_share": 80.0}
    if rough is not None:
        result["least_roughness"] = rough
    if v["rough_share"] is not None and v["rough_share"] < 80.0 * (1.0 - 1e-9):
        faults += 1
        ctx.warn("small_rough_area", "At least 80 % of the surface should be rough.")
    if rough is not None and v["roughness"] is not None and v["roughness"] < rough * (1.0 - 1e-9):
        faults += 1
        ctx.warn("too_smooth", f"The surface must be at least {rough:.0f} mm rough.")
    keyed = need_together(
        CALC_ID,
        "Give depth, width and length of the row together.",
        key_depth=v["key_depth"],
        key_width=v["key_width"],
        row_length=v["row_length"],
    )
    if keyed and least is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: this surface is made rough and has no keys.",
            hint="Leave out the sizes of the keys.",
        )
    if not keyed and least is not None and place != "wall_side":
        ctx.warn("keys_needed", "The end of a precast beam and the foot of a precast column must have shear keys.")
    if keyed:
        depth, width, spacing = v["key_depth"], v["key_width"], v["key_spacing"]
        if spacing is None:
            spacing = width
        edge = 0.0 if v["through"] == "yes" else v["edge_distance"]
        free = v["row_length"] - 2.0 * edge
        if free < width * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: not even one key fits.",
                hint="row_length must be above width plus two edge distances.",
            )
        count = math.floor((free + spacing) / (width + spacing) + 1e-9)
        if depth < least * (1.0 - 1e-9):
            faults += 1
            ctx.warn("shallow_keys", f"The keys should be at least {least:.0f} mm deep here.")
        if place != "column_foot" and not 3.0 * depth * (1.0 - 1e-9) <= width <= 10.0 * depth * (1.0 + 1e-9):
            faults += 1
            ctx.warn("key_width", "The width of a key should be 3 to 10 times its depth.")
        if place != "column_foot" and abs(spacing - width) > 1e-6 * width:
            faults += 1
            ctx.warn("key_spacing", "The gap between keys should be equal to their width.")
        if place == "beam_end" and v["through"] == "no" and edge < 50.0 * (1.0 - 1e-9):
            faults += 1
            ctx.warn("near_edge", "Keys that do not run through should stay 50 mm away from the edge.")
        if v["slope"] > 30.0 * (1.0 + 1e-9):
            faults += 1
            ctx.warn("steep_slope", "The sloping face of a key should be at most 30° off the direction of its depth.")
        result.update(
            {
                "least_depth": least,
                "keys": float(count),
                "root_length": count * width,
                "root_share": 100.0 * count * width / v["row_length"],
            }
        )
        root = width - 2.0 * depth * math.tan(math.radians(v["slope"]))
        if v["root_width"] is not None:
            result["root_area"] = count * width * v["root_width"]
        if root <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the sloping faces meet inside the key.",
                hint="Use wider keys or a smaller slope.",
            )
        result["bottom_width"] = root
        if place != "column_foot":
            result.update({"least_width": 3.0 * depth, "largest_width": 10.0 * depth})
    result["faults"] = float(faults)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear keys and rough surfaces of precast members (JGJ 1)",
        version="1.0.0",
        summary="Checks depth, width, spacing, slope and edge distance of shear keys and the area and depth of rough surfaces at the joints of precast beams, columns, walls and slabs, and counts the keys that fit, to JGJ 1, 6.5.5.",
        keywords=(
            "shear key",
            "precast concrete",
            "rough surface",
            "joint surface",
            "beam end",
            "column foot",
            "roughness",
            "键槽",
            "粗糙面",
            "预制构件",
            "结合面",
            "装配式混凝土",
            "凹凸深度",
            "JGJ 1",
        ),
        inputs=(
            Param(
                "surface",
                "beam_end: end of a beam. column_foot: foot of a column. wall_side: upright edge of a wall. wall_top_or_bottom. slab_top: top of a slab or a beam under the topping.",
                kind="choice",
                choices=("beam_end", "column_foot", "wall_side", "wall_top_or_bottom", "slab_top"),
            ),
            positive("rough_share", "Rough part of the surface.", "percent", "A_r", False),
            positive("roughness", "Height between the peaks and valleys of the rough surface.", "mm", "t_r", False),
            positive("key_depth", "Depth of a key.", "mm", "t", False),
            positive("key_width", "Width of a key at its mouth, along the row.", "mm", "w", False),
            positive(
                "key_spacing", "Gap between two keys at the mouth. Left out: equal to the width.", "mm", "s_k", False
            ),
            positive("row_length", "Length of the surface along the row of keys.", "mm", "L", False),
            positive("root_width", "Length of a key across the row, for the root area.", "mm", "b_k", False),
            Param(
                "through",
                "yes: the keys run through the whole width of the surface.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the usual key",
            ),
            Param(
                "edge_distance",
                "From the first and last key to the edge.",
                unit="mm",
                symbol="e_k",
                default=50.0,
                default_reason="the least for keys that do not run through",
                hard_min=0.0,
            ),
            Param(
                "slope",
                "Angle of the sloping face of a key to the direction of its depth.",
                unit="deg",
                symbol="α",
                default=30.0,
                default_reason="the largest angle",
                hard_min=0.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("faults", "Number of rules that are not met.", "1", "n_f"),
            Output("keys", "Number of keys that fit in the row.", "1", "n_k"),
            Output("least_depth", "Least depth of a key.", "mm", "t_min"),
            Output("least_width", "Least width of a key.", "mm", "w_min"),
            Output("largest_width", "Largest width of a key.", "mm", "w_max"),
            Output("bottom_width", "Width at the bottom of the key.", "mm", "w_b"),
            Output("root_length", "Length of all keys at the mouth.", "mm", "L_k"),
            Output("root_share", "That length over the length of the row.", "percent", "r_k"),
            Output("root_area", "Area of all keys at the mouth, for the shear strength of the joint.", "mm**2", "A_k"),
            Output("least_roughness", "Least roughness.", "mm", "t_rmin"),
            Output("least_rough_share", "Least rough part of the surface.", "percent", "A_rmin"),
        ),
        formulas=(
            "Beam end and column foot: t_min = 30 mm; side of a wall: t_min = 20 mm",
            "w_min = 3·t, w_max = 10·t, s_k = w, α ≤ 30°, e_k ≥ 50 mm",
            "n_k = floor[(L − 2·e_k + s_k)/(w + s_k)]",
            "w_b = w − 2·t·tan(α), L_k = n_k·w, r_k = L_k/L, A_k = L_k·b_k",
            "t_rmin = 4 mm for slabs, 6 mm for the ends of beams, columns and walls",
            "A_rmin = 80 %",
        ),
        assumptions=("The keys are alike and in one row.",),
        limitations=(
            "Follows JGJ 1-2014. No newer edition was found in December 2026; check before use.",
            "This is a check of the shape only. The number of keys also follows from the shear strength of the joint (7.2.2).",
            "The code states the slope as an angle. We measure it from the direction of the depth, as its figure shows a sloping flank.",
            "For the foot of a column the code gives only the depth and the slope.",
        ),
        sources=(jgj1("6.5.5", "Rough surfaces and shear keys."),),
        related=(
            "mechanical/R-8002",
            "mechanical/R-8304",
        ),
        formula=_formula,
    )
)
