"""mechanical/Z-2008 — highest recommended speed of a belt conveyor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BELT_WIDTH, belt_code

CALC_ID = "mechanical/Z-2008"


LUMP_AND_AIR = {"dust": 4, "granular": 1, "few_large": 2, "many_large": 3, "largest": 4}
WEAR = {"none": 1, "mild": 2, "abrasive": 3, "very_abrasive": 4}
# lowest width of each column and the speeds for factors 1, 2, 3 to 4, 5 to 6 and 7 to 8
SPEEDS = (
    (0.0, (2.5, 2.3, 2.0, 1.65, 1.45)),
    (600.0, (3.0, 2.75, 2.38, 2.0, 1.75)),
    (750.0, (3.5, 3.2, 2.75, 2.35, 2.05)),
    (950.0, (4.0, 3.65, 3.15, 2.65, 2.35)),
    (1200.0, (4.5, 4.12, 3.55, 3.0, 2.62)),
)


def _formula(v, ctx):
    factor = LUMP_AND_AIR[v["lumps"]] + WEAR[v["abrasiveness"]]
    column = [speeds for width, speeds in SPEEDS if v["belt_width"] >= width][-1]
    highest = column[{1: 0, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4}[factor]]
    out = {"highest_speed": highest, "speed_factor": factor}
    if v["belt_width"] > 2000.0:
        ctx.warn("wide_belt", "The table ends at 2000 mm; its last column is used.")
    if v["speed"] is not None:
        out["speed_ratio"] = v["speed"] / highest
        if v["speed"] > highest:
            ctx.warn("fast", "The speed is above the usual limit: expect more wear, dust and spillage.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Highest recommended speed of a belt conveyor",
        version="1.0.0",
        summary="Highest recommended belt speed from the width, the lumps, the dust and the abrasiveness of the material, and a check of a chosen speed.",
        keywords=(
            "belt speed",
            "recommended conveyor speed",
            "speed factor",
            "abrasive material",
            "dusty material",
            "带速选择",
            "推荐带速",
            "最大带速",
            "磨琢性",
            "扬尘",
        ),
        inputs=(
            BELT_WIDTH,
            Param(
                "lumps",
                "Dust: fine grain below 10 mm that can fly. Granular: below 25 mm. Few large: lumps of the largest size allowed for the belt are less than 20 %. Many large: sized material with less than 60 % of them. Largest: anything up to the largest size.",
                kind="choice",
                choices=("dust", "granular", "few_large", "many_large", "largest"),
            ),
            Param(
                "abrasiveness",
                "None: grain, wood, loam. Mild: coal, salt, sand, gravel. Abrasive: slag, limestone concentrate, pellets. Very: iron ore, granite, glass, coke, sinter.",
                kind="choice",
                choices=("none", "mild", "abrasive", "very_abrasive"),
            ),
            Param(
                "speed",
                "Speed to be checked.",
                unit="m/s",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("highest_speed", "Highest recommended speed.", "m/s", "V_max"),
            Output("speed_factor", "Sum of the factors for lumps, dust and wear.", "1", "k_v"),
            Output("speed_ratio", "Speed over the highest speed.", "1", "r"),
        ),
        formulas=(
            "k_v = k_lump + k_air + k_wear",
            "V_max = f(k_v, B), r = V/V_max",
        ),
        assumptions=("Widths between two columns of the table take the speeds of the narrower belt.",),
        limitations=(
            "A recommendation, not a limit of strength. Long overland conveyors run faster with special design of the loading point and the idlers.",
            "With ploughs or trippers choose a lower speed.",
        ),
        sources=(belt_code("Clauses 7.4 and 8.2, tables 4 to 6", "Read for the factors and the speeds."),),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-2007",
            "mechanical/Z-4401",
        ),
        formula=_formula,
    )
)
