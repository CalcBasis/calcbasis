"""mechanical/J-1408 — spacing of expansion joints in masonry buildings (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, wrong

CALC_ID = "mechanical/J-1408"


_SPACING = {  # m with and without insulation, Table 6.5.1
    "cast": (50.0, 40.0),
    "precast": (60.0, 50.0),
    "purlins": (75.0, 60.0),
    "light": (100.0, 100.0),
}
_MOVEMENT = {  # 1e-6/K and mm/m, Table 3.2.5-2
    "fired_brick": (5.0, 0.1),
    "reinforced_block": (10.0, 0.2),
    "autoclaved_brick": (8.0, 0.2),
    "concrete_brick": (10.0, 0.2),
    "concrete_block": (10.0, 0.2),
    "light_block": (10.0, 0.3),
    "stone": (8.0, None),
}


def _formula(v, ctx):
    table = _SPACING[v["roof"]][v["insulated"] == "no"]
    full = v["masonry"] in ("fired_brick", "reinforced_block")
    if v["tall_storey"] == "yes":
        if not full:
            raise wrong(
                CALC_ID,
                "the longer distance holds for fired bricks and reinforced blocks only.",
                "Set tall_storey to no.",
            )
        factor = 1.3
    else:
        factor = 1.0 if full or v["outside_insulation"] == "yes" else 0.8
    spacing = factor * table
    joints = max(math.ceil(v["length"] / spacing - 1e-9) - 1, 0)
    part = v["length"] / (joints + 1)
    expansion, shrinkage = _MOVEMENT[v["masonry"]]
    out = {
        "spacing": spacing,
        "joints": joints,
        "part_length": part,
        "thermal_movement": 1e-3 * expansion * v["temperature_change"] * part,
        "table_spacing": table,
    }
    if shrinkage is not None:
        out["shrinkage_movement"] = shrinkage * part
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spacing of expansion joints in masonry buildings (GB 50003)",
        version="1.0.0",
        summary="Largest distance between the expansion joints of a masonry building for its roof and walls, the number of joints for a given length, and the change of length of one part from temperature and shrinkage.",
        keywords=(
            "expansion joint spacing",
            "thermal movement of walls",
            "shrinkage of masonry",
            "伸缩缝",
            "伸缩缝间距",
            "温度变形",
            "收缩变形",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "roof",
                "Floors and roof, Table 6.5.1. cast: cast in place or fully joined precast concrete. precast: precast slabs without purlins. purlins: precast concrete on purlins. light: tiles, timber or light steel.",
                kind="choice",
                choices=("cast", "precast", "purlins", "light"),
            ),
            Param("insulated", "yes: the roof has a layer of insulation.", kind="choice", choices=("yes", "no")),
            Param(
                "masonry",
                "Kind of masonry of the walls.",
                kind="choice",
                choices=(
                    "fired_brick",
                    "reinforced_block",
                    "autoclaved_brick",
                    "concrete_brick",
                    "concrete_block",
                    "light_block",
                    "stone",
                ),
            ),
            Param(
                "outside_insulation",
                "yes: the walls have reliable insulation outside, which lifts the reduction for blocks and stone.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the shorter distance",
            ),
            Param(
                "tall_storey",
                "yes: building of one storey higher than 5 m, of fired bricks or reinforced blocks.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the shorter distance",
            ),
            Param("length", "Length of the building.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "temperature_change",
                "Change of temperature of the walls, to get their movement.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                default=30.0,
                default_reason="a guess; take the real change of the place",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("spacing", "Largest distance between expansion joints.", "m", "L_max"),
            Output("joints", "Number of joints that the building needs.", "1", "n"),
            Output("part_length", "Length of one part with equal parts.", "m", "L_1"),
            Output("thermal_movement", "Change of length of one part from temperature.", "mm", "s_T"),
            Output("shrinkage_movement", "Shortening of one part from shrinkage. Not given for stone.", "mm", "s_s"),
            Output("table_spacing", "Distance of the table.", "m", "L_t"),
        ),
        formulas=(
            "L_max = k·L_t, k = 1.0, 0.8 or 1.3",
            "n = ⌈L/L_max⌉ - 1, L_1 = L/(n + 1)",
            "s_T = α·ΔT·L_1, s_s = ε_s·L_1",
        ),
        assumptions=(
            "Parts of equal length.",
            "The walls move freely; the ground and the floors hold them back in truth, so the real movement is smaller.",
        ),
        limitations=(
            SCOPE,
            "Take shorter distances where the temperature changes much and often, and for unheated buildings in severe cold (note 4). The code gives no number for this.",
            "Concrete roofs below tiles count as concrete roofs (note 2).",
            "These joints do not prevent the local cracks below a concrete roof. See 6.5.2 for the measures.",
            "The width of the joint must also meet the rules for settlement and earthquake joints.",
        ),
        sources=(gb50003("6.5.1, 3.2.5", "Table 6.5.1 with its notes, Table 3.2.5-2 for expansion and shrinkage."),),
        related=(
            "mechanical/J-1006",
            "mechanical/J-1106",
        ),
        formula=_formula,
    )
)
