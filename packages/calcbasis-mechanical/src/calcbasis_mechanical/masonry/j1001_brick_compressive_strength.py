"""mechanical/J-1001 — compressive strength of brick masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AREA,
    BRICKS,
    CEMENT_MORTAR,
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

CALC_ID = "mechanical/J-1001"


def _formula(v, ctx):
    if v["hole_ratio"] is not None and v["brick"] != "fired_perforated":
        raise wrong(CALC_ID, "hole_ratio counts for fired perforated bricks only.", "Leave it out for other bricks.")
    table = look_up(CALC_ID, BRICKS[v["brick"]], v["brick_grade"], v["mortar"])
    holes = 0.9 if v["hole_ratio"] is not None and v["hole_ratio"] > 0.30 else 1.0
    grade = workmanship_factor(CALC_ID, v, ctx)
    factor = adjustment(CALC_ID, v, 0.9)
    if v["mortar"] == "M2.5":
        ctx.warn("weak_mortar", "GB 55007, 3.3.1 asks for at least M5 where the working life is 25 years or more.")
    return {
        "strength": factor * grade * holes * table,
        "table_strength": table,
        "characteristic_strength": 1.6 * holes * table,
        "adjustment": factor,
        "material_factor": 1.6 / grade,
        "hole_factor": holes,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressive strength of brick masonry (GB 50003)",
        version="1.0.0",
        summary="Design and characteristic compressive strength of masonry of fired, concrete or autoclaved bricks from the grades of brick and mortar, with the factors for small sections, cement mortar, the building stage and the class of workmanship.",
        keywords=(
            "brick masonry",
            "compressive strength",
            "mortar grade",
            "brick grade",
            "masonry design strength",
            "adjustment factor",
            "砖砌体",
            "抗压强度设计值",
            "砂浆强度等级",
            "强度调整系数",
            "施工质量控制等级",
            "烧结普通砖",
            "多孔砖",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "brick",
                "fired_solid or fired_perforated: burnt clay, shale or fly ash bricks. concrete_brick: solid or perforated. autoclaved_brick: sand lime or fly ash bricks hardened in steam.",
                kind="choice",
                choices=("fired_solid", "fired_perforated", "concrete_brick", "autoclaved_brick"),
            ),
            Param(
                "brick_grade",
                "Strength grade of the bricks.",
                kind="choice",
                choices=("MU30", "MU25", "MU20", "MU15", "MU10"),
            ),
            Param(
                "mortar",
                "Strength grade of the mortar: M for fired, Mb for concrete, Ms for autoclaved bricks. fresh: mortar that has not hardened yet.",
                kind="choice",
                choices=("M20", "M15", "M10", "M7.5", "M5", "M2.5", "fresh"),
            ),
            Param(
                "hole_ratio",
                "Share of holes in fired perforated bricks. Above 0.30 the strength is lower.",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            WORKMANSHIP,
            AREA,
            REINFORCED,
            CEMENT_MORTAR,
            STAGE,
        ),
        outputs=(
            Output("strength", "Design compressive strength with all factors.", "MPa", "f"),
            Output("table_strength", "Value of the table for class B.", "MPa", "f_B"),
            Output(
                "characteristic_strength",
                "Characteristic compressive strength, before the adjustment factor.",
                "MPa",
                "f_k",
            ),
            Output("adjustment", "Adjustment factor for section, mortar and stage.", "1", "γ_a"),
            Output("material_factor", "Partial factor of the material for the class of workmanship.", "1", "γ_f"),
            Output("hole_factor", "Factor for bricks with many holes.", "1", "k_h"),
        ),
        formulas=(
            "f = γ_a·f_k/γ_f",
            "f_k = 1.6·k_h·f_B, k_h = 0.9 for fired perforated bricks with more than 30 % of holes, else 1.0",
            "γ_a = A + 0.7 for A < 0.3 m², reinforced: A + 0.8 for A < 0.2 m²",
            "times 0.9 for cement mortar below M5, times 1.1 for the building stage",
        ),
        assumptions=(
            "The strength holds for the gross section at an age of 28 days.",
            "If several factors apply they are multiplied.",
        ),
        limitations=(
            SCOPE,
            "The table for autoclaved bricks supposes that the mortar cubes were cast on a base of the same bricks; a base of clay bricks shows a mortar that is too strong.",
            "The least grade of the bricks depends on the environment (GB 55007, 3.2.4 to 3.2.6) and is not checked.",
        ),
        sources=(
            gb50003(
                "3.2.1, 3.2.3, 4.1.5",
                "Tables 3.2.1-1 to 3.2.1-3 with their notes, adjustment factors and characteristic strength.",
            ),
            gb55007(
                "2.0.4, 2.0.7, 3.3.1, 3.4.1",
                "Partial factors 1.5, 1.6 and 1.8, least mortar grade and adjustment factors in force.",
            ),
        ),
        related=(
            "mechanical/J-1002",
            "mechanical/J-1005",
            "mechanical/J-1006",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
