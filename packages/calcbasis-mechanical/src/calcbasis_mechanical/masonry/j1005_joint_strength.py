"""mechanical/J-1005 — tensile, bending and shear strength of masonry along its joints (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AREA,
    CEMENT_MORTAR,
    JOINT_STRENGTH,
    REINFORCED,
    SCOPE,
    STAGE,
    WORKMANSHIP,
    adjustment,
    gb50003,
    gb55007,
    look_up,
    workmanship_factor,
    wrong,
)

CALC_ID = "mechanical/J-1005"


def _formula(v, ctx):
    kind = v["masonry"]
    tension, toothed, bed, shear = look_up(CALC_ID, {kind: JOINT_STRENGTH[kind]}, kind, v["mortar"])
    if v["special_mortar"] == "yes":
        if kind != "autoclaved_brick":
            raise wrong(CALC_ID, "special_mortar counts for autoclaved bricks only.", "Leave it out.")
        shear = JOINT_STRENGTH["fired_brick"][v["mortar"]][3]
    lap = min(v["lap_ratio"], 1.0)
    if kind == "rubble" and lap < 1.0:
        raise wrong(CALC_ID, "the lap of the units counts for units of regular shape only.", "Leave out lap_ratio.")
    factor = adjustment(CALC_ID, v, 0.8)
    scale = factor * workmanship_factor(CALC_ID, v, ctx)
    out = {
        "tension": scale * lap * tension,
        "bending_toothed": scale * lap * toothed,
        "shear": scale * shear,
        "adjustment": factor,
        "lap_factor": lap,
    }
    if bed is not None:
        out["bending_bed"] = scale * bed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tensile, bending and shear strength of masonry along its joints (GB 50003)",
        version="1.0.0",
        summary="Design strength of masonry in axial tension, in bending along toothed and along bed joints, and in shear, from the kind of unit and the mortar, with the factors for the bond of the units, small sections, cement mortar and workmanship.",
        keywords=(
            "masonry shear strength",
            "flexural tensile strength",
            "bed joint",
            "axial tension",
            "toothed joint",
            "mortar joint",
            "砌体抗剪强度",
            "弯曲抗拉强度",
            "轴心抗拉强度",
            "沿齿缝",
            "沿通缝",
            "灰缝",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "masonry",
                "Kind of masonry. block: hollow blocks of normal or lightweight concrete. rubble: undressed stone.",
                kind="choice",
                choices=("fired_brick", "concrete_brick", "autoclaved_brick", "block", "rubble"),
            ),
            Param(
                "mortar",
                "Strength grade of the mortar, M, Mb or Ms. Choose M10 for all stronger mortars too.",
                kind="choice",
                choices=("M10", "M7.5", "M5", "M2.5"),
            ),
            Param(
                "special_mortar",
                "yes: autoclaved bricks laid with a special mortar whose bond was tested and approved. The shear strength is then that of fired bricks.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain mortar",
            ),
            Param(
                "lap_ratio",
                "Lap of the units from course to course over their height. Below 1.0 it reduces the strength across toothed joints.",
                symbol="r_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="a lap of at least the height of the unit",
            ),
            WORKMANSHIP,
            AREA,
            REINFORCED,
            CEMENT_MORTAR,
            STAGE,
        ),
        outputs=(
            Output("tension", "Design strength in axial tension along toothed joints.", "MPa", "f_t"),
            Output(
                "bending_toothed",
                "Design strength in bending with a crack along toothed joints, as in a wall that spans sideways.",
                "MPa",
                "f_tm1",
            ),
            Output(
                "bending_bed",
                "Design strength in bending with a crack along a bed joint, as in a wall that spans upwards.",
                "MPa",
                "f_tm2",
            ),
            Output("shear", "Design shear strength.", "MPa", "f_v"),
            Output("adjustment", "Adjustment factor for section, mortar and stage.", "1", "γ_a"),
            Output("lap_factor", "Factor for a short lap.", "1", "k_l"),
        ),
        formulas=(
            "f_t = γ_a·(1.6/γ_f)·k_l·f_t,B, the same for f_tm1",
            "f_v = γ_a·(1.6/γ_f)·f_v,B, the same for f_tm2",
            "k_l = min(r_l, 1)",
            "γ_a = A + 0.7 for A < 0.3 m², reinforced: A + 0.8 for A < 0.2 m²; times 0.8 for cement mortar below M5, times 1.1 for the building stage",
        ),
        assumptions=("Failure runs along the joints. The units themselves are strong enough.",),
        limitations=(
            SCOPE,
            "The code gives no bending strength along bed joints for rubble.",
            "The shear strength against earthquakes needs a further factor (GB 55007, 3.4.2).",
            "Axial tension at right angles to the bed joints is not in the table, and this calculation gives no value for it.",
        ),
        sources=(
            gb50003("3.2.2, 3.2.3", "Table 3.2.2 with its notes, and the adjustment factors."),
            gb55007("2.0.4, 2.0.7, 3.4.1", "Partial factors and adjustment factors in force."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
            "mechanical/J-2202",
            "mechanical/J-2203",
        ),
        formula=_formula,
    )
)
