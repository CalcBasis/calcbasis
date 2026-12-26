"""mechanical/J-1008 — strength grade of stone from cubes of other sizes (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003

CALC_ID = "mechanical/J-1008"


_FACTOR = {"200": 1.43, "150": 1.28, "100": 1.14, "70": 1.0, "50": 0.86}  # Table A.0.2
_GRADES = (100.0, 80.0, 60.0, 50.0, 40.0, 30.0, 20.0)


def _formula(v, ctx):
    loads = [row["load"] for row in v["cubes"]]
    tested = 1000.0 * sum(loads) / len(loads) / float(v["side"]) ** 2
    strength = _FACTOR[v["side"]] * tested
    grade = next((g for g in _GRADES if strength >= g * (1.0 - 1e-9)), 0.0)
    if len(loads) < 3:
        ctx.warn("few_cubes", "The code takes the mean of three cubes.")
    if grade == 0.0:
        ctx.warn("weak_stone", "The stone is weaker than MU20, the lowest grade of the code.")
    return {"strength": strength, "cube_strength": tested, "size_factor": _FACTOR[v["side"]], "grade": grade}


register(
    Calculation(
        id=CALC_ID,
        name="Strength grade of stone from cubes of other sizes (GB 50003)",
        version="1.0.0",
        summary="Strength of building stone for its grade MU, from three cubes with sides of 50 to 200 mm, converted to the cube of 70 mm.",
        keywords=(
            "stone strength",
            "stone cube",
            "size factor",
            "strength grade",
            "rubble",
            "石材强度等级",
            "试块尺寸",
            "换算系数",
            "毛石",
            "料石",
            "MU30",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "side",
                "Side of the cubes in mm.",
                kind="choice",
                choices=("200", "150", "100", "70", "50"),
                required=False,
                default="70",
                default_reason="the standard cube",
            ),
            Param(
                "cubes",
                "Cubes of one sample, one row each. The code asks for three.",
                kind="table",
                fields=(
                    Param("load", "Load at failure.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=50,
            ),
        ),
        outputs=(
            Output("strength", "Mean strength converted to the 70 mm cube.", "MPa", "f_70"),
            Output("cube_strength", "Mean strength of the cubes as tested.", "MPa", "f_c"),
            Output("size_factor", "Factor for the size.", "1", "k_s"),
            Output(
                "grade",
                "Highest grade MU that the strength reaches: 100, 80, 60, 50, 40, 30 or 20. 0: below MU20.",
                "1",
                "MU",
            ),
        ),
        formulas=(
            "f_70 = k_s·f_c",
            "f_c = mean(F/a²)",
        ),
        assumptions=("Stone without visible weathering, cubes cut true to size.",),
        limitations=(
            SCOPE,
            "Only the five sizes of the table. The code gives nothing between them.",
        ),
        sources=(gb50003("3.1.1, A.0.2, Table A.0.2", "Factors for the size of the cube, and the grades of stone."),),
        related=(
            "mechanical/J-1004",
            "mechanical/J-4512",
        ),
        formula=_formula,
    )
)
