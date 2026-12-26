"""mechanical/J-2402 — concentrated load on a masonry wall (Eurocode 6)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-2402"


def _formula(v, ctx):
    thickness, near = v["wall_thickness"], v["end_distance"]
    if v["bearing_depth"] > thickness:
        raise scope_error(CALC_ID, "the bearing is deeper than the wall.", "Use at most the thickness of the wall.")
    if v["eccentricity"] > thickness / 4.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the load is off centre by more than t/4.", "Move the bearing towards the middle.")
    far = v["far_distance"]
    if far is not None and far < near:
        near, far = far, near
    height = 1000.0 * v["load_height"]
    spread = height / (2.0 * math.sqrt(3.0))
    length = v["bearing_length"] + min(near, spread) + (spread if far is None else min(far, spread))
    area = v["bearing_length"] * v["bearing_depth"]
    factor = 1.0
    if v["units"] == "group_1":
        share = min(area / (length * thickness), 0.45)
        factor = (1.0 + 0.3 * near / height) * (1.5 - 1.1 * share)
        factor = max(1.0, min(factor, 1.25 + near / (2.0 * height), 1.5))
    capacity = factor * area * v["strength"] / 1000.0
    if v["force"] > capacity:
        ctx.warn("overloaded", "The load is above what the masonry below the bearing carries.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "enhancement_factor": factor,
        "bearing_stress": 1000.0 * v["force"] / area,
        "spread_length": length,
        "spread_load": 1000.0 * v["force"] / length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Concentrated load on a masonry wall (Eurocode 6)",
        version="1.0.0",
        summary="Load that a masonry wall carries under the bearing of a beam or lintel, with the higher local strength of group 1 units.",
        keywords=(
            "concentrated load",
            "beam bearing",
            "bearing stress",
            "enhancement factor",
            "padstone",
            "局部受压",
            "集中荷载",
            "梁端支承",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "force", "Design load of the beam.", unit="kN", symbol="N_Edc", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bearing_length",
                "Length of the bearing along the wall.",
                unit="mm",
                symbol="l_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_depth",
                "Depth of the bearing across the wall.",
                unit="mm",
                symbol="b_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall, less any joint recess deeper than 5 mm.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_height",
                "Height of the wall below the load.",
                unit="m",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Distance from the nearer end of the wall to the loaded area.",
                unit="mm",
                symbol="a_1",
                hard_min=0.0,
            ),
            Param(
                "far_distance",
                "Distance from the other end of the wall to the loaded area. Without it the wall goes on far enough.",
                unit="mm",
                symbol="a_2",
                required=False,
                hard_min=0.0,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "units",
                "group_1: solid units in full mortar beds. other: units of groups 2 to 4, or shell bedding.",
                kind="choice",
                choices=("group_1", "other"),
            ),
            Param(
                "eccentricity",
                "Distance of the load from the centre line of the wall, at most t/4.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load on the centre line",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Load over the capacity.", "1", "u"),
            Output("capacity", "Load that the wall carries below the bearing.", "kN", "N_Rdc"),
            Output("enhancement_factor", "Factor for the higher local strength.", "1", "β"),
            Output("bearing_stress", "Pressure below the bearing.", "MPa", "σ_c"),
            Output("spread_length", "Length of the wall that carries the load at half height.", "mm", "l_efm"),
            Output("spread_load", "Load per metre at half height, for mechanical/J-2401.", "kN/m", "n_m"),
        ),
        formulas=(
            "N_Edc ≤ N_Rdc = β·A_b·f_d, A_b = l_b·b_b",
            "β = (1 + 0.3·a_1/h_c)·(1.5 − 1.1·A_b/A_ef), 1.0 ≤ β ≤ min(1.25 + a_1/(2·h_c), 1.5)",
            "A_ef = l_efm·t, A_b/A_ef ≤ 0.45; β = 1 for other units",
            "l_efm = l_b + min(a_1, s) + min(a_2, s), s = h_c/(2·tan 60°)",
        ),
        assumptions=(
            "The load spreads at 60 degrees to the level down to half height.",
            "The pressure below the bearing is even.",
        ),
        limitations=(
            EC_SCOPE,
            "Also check the wall at half height with the spread load and all other loads (mechanical/J-2401). Loads close together overlap there.",
            "The load must sit on a group 1 unit or other solid material that is longer than the bearing by a 60 degree spread.",
            "Below a stiff spreader beam, higher than 200 mm and longer than three bearing lengths, the limit is 1.5·f_d; that case is not in it.",
        ),
        sources=(en1996("6.1.3, Figure 6.2", "Equations 6.9 to 6.11 and the spread of the load."),),
        related=(
            "mechanical/J-2401",
            "mechanical/J-1101",
            "mechanical/J-2102",
            "mechanical/J-2103",
        ),
        formula=_formula,
    )
)
