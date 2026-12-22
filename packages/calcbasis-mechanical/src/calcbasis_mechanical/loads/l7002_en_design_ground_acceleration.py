"""mechanical/L-7002 — design ground acceleration, EN 1998-1 3.2.1 and 4.2.5."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import GRAVITY, en1998_1

CALC_ID = "mechanical/L-7002"
IMPORTANCE = {"I": 0.8, "II": 1.0, "III": 1.2, "IV": 1.4}


def _formula(v, ctx):
    factor = IMPORTANCE[v["importance_class"]] if v["importance_factor"] is None else v["importance_factor"]
    ground = factor * v["reference_acceleration"]
    return {"ground_acceleration": ground, "ground_acceleration_ratio": ground / GRAVITY, "importance_used": factor}


register(
    Calculation(
        id=CALC_ID,
        name="Design ground acceleration and importance factor (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Design ground acceleration on type A ground a_g = γ_I a_gR by EN 1998-1 3.2.1(3), with the recommended "
            "importance factor of the building's importance class I to IV."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "design ground acceleration",
            "importance class",
            "importance factor",
            "欧标地震",
            "设计地面加速度",
            "欧标重要性系数",
        ),  # fmt: skip
        inputs=(
            Param(
                "reference_acceleration",
                "Reference peak ground acceleration on type A ground from the national zone map.",
                unit="m/s^2",
                symbol="a_gR",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=8.0,
            ),
            Param(
                "importance_class",
                "I minor buildings such as farm buildings; II ordinary; III schools, assembly halls; IV hospitals, fire "
                "stations, power plants.",
                kind="choice",
                choices=tuple(IMPORTANCE),
            ),
            Param(
                "importance_factor",
                "Your own importance factor, for example from a National Annex.",
                symbol="γ_I",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
                required=False,
            ),
        ),
        outputs=(
            Output("ground_acceleration", "Design ground acceleration on type A ground.", "m/s^2", "a_g"),
            Output("ground_acceleration_ratio", "Design ground acceleration over gravity.", "1", "a_g/g"),
            Output("importance_used", "Importance factor used.", "1", "γ_I,used"),
        ),
        formulas=("a_g = γ_I a_gR, γ_I = 0.8, 1.0, 1.2, 1.4 for classes I to IV",),
        assumptions=("a_gR belongs to the reference return period of the no-collapse requirement.",),
        limitations=(
            "The zone map value a_gR is an input.",
            "Buildings with dangerous installations follow EN 1998-4 for the importance factor.",
        ),
        sources=(
            en1998_1(
                "3.2.1(2), (3); 4.2.5(5) and Note, Table 4.3",
                "γ_I = 1.0 for class II by definition; 0.8, 1.2 and 1.4 recommended for classes I, III and IV.",
            ),
        ),
        related=("mechanical/L-7003", "mechanical/L-7006"),
        formula=_formula,
    )
)
