"""mechanical/J-4412 — seismic capacity gain of a storey from added concrete columns (JGJ 116)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj116, wrong

CALC_ID = "mechanical/J-4412"


_GAIN = {  # Table 5.3.14: mortar up to M2.5, from M5
    "area_both_ends": (1.3, 1.1),
    "area_openings": (1.2, 1.1),
    "area_one_end": (1.1, 1.0),
    "area_pier": (1.2, 1.1),
}


def _formula(v, ctx):
    column, total = v["old_mortar"] == "from_M5", v["total_area"]
    area = gain = 0.0
    for name, factors in _GAIN.items():
        factor = 1.0 if name == "area_pier" and v["building"] == "B" else factors[column]
        area += v[name]
        gain += (factor - 1.0) * v[name]
    if area <= 0.0:
        raise wrong(CALC_ID, "no wall with added columns is given.", "Enter at least one of the areas.")
    if area > total * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the walls with columns have more area than all walls.", "Check the areas.")
    return {"storey_gain": 1.0 + gain / total, "area_share": area / total, "mean_gain": 1.0 + gain / area}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity gain of a storey from added concrete columns (JGJ 116)",
        version="1.0.0",
        summary="Factor by which new concrete columns outside a brick building, joined by ring beams or tie rods, raise the seismic capacity of a storey.",
        keywords=(
            "added columns",
            "tie columns",
            "ring beam",
            "tie rod",
            "seismic retrofit",
            "storey",
            "外加柱",
            "外加构造柱",
            "圈梁",
            "钢拉杆",
            "抗震加固",
            "增强系数",
            "JGJ 116",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "area_both_ends",
                "Net area at mid-height of walls without openings that get columns at both ends. All areas are for one direction of the storey.",
                unit="m**2",
                symbol="A_1",
                required=False,
                default=0.0,
                default_reason="no such wall",
                hard_min=0.0,
            ),
            Param(
                "area_openings",
                "The same for walls with openings.",
                unit="m**2",
                symbol="A_2",
                required=False,
                default=0.0,
                default_reason="no such wall",
                hard_min=0.0,
            ),
            Param(
                "area_one_end",
                "Net area of walls that get a column at one end.",
                unit="m**2",
                symbol="A_3",
                required=False,
                default=0.0,
                default_reason="no such wall",
                hard_min=0.0,
            ),
            Param(
                "area_pier",
                "Net area of piers between windows that get a column in the middle.",
                unit="m**2",
                symbol="A_4",
                required=False,
                default=0.0,
                default_reason="no such wall",
                hard_min=0.0,
            ),
            Param(
                "total_area",
                "Net area at mid-height of all old walls of the storey in this direction.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "old_mortar",
                "Mortar of the old walls: M2.5 or less, or M5 or more.",
                kind="choice",
                choices=("up_to_M2.5", "from_M5"),
            ),
            Param(
                "building",
                "Class of the building in the seismic appraisal (GB 50023). In class B a pier between windows gets no gain.",
                kind="choice",
                choices=("A", "B"),
            ),
        ),
        outputs=(
            Output("storey_gain", "Factor for the seismic capacity of the storey.", "1", "η_c"),
            Output("area_share", "Walls with added columns over all walls.", "1", "r_A"),
            Output("mean_gain", "Mean factor of the walls with added columns.", "1", "η_m"),
        ),
        formulas=(
            "η_c = 1 + ((η_1 - 1)·A_1 + (η_2 - 1)·A_2 + (η_3 - 1)·A_3 + (η_4 - 1)·A_4)/A_0",
            "up to M2.5: η_1 = 1.3, η_2 = 1.2, η_3 = 1.1, η_4 = 1.2",
            "from M5: η_1 = η_2 = η_4 = 1.1, η_3 = 1.0; class B: η_4 = 1.0",
        ),
        assumptions=(
            "The columns run over the full height of the building and are tied to the walls, with closed ring beams or tie rods at the floors.",
        ),
        limitations=(
            "Follows JGJ 116-2009, whose mandatory clauses GB 55021-2021 has replaced since 2022.",
            "For buildings that need no tie columns by the appraisal. Where they are needed, the added columns only bring the factor for the layout back to 1.0.",
        ),
        sources=(jgj116("5.3.14", "Equation 5.3.14 and Table 5.3.14, for walls of clay brick."),),
        related=(
            "mechanical/J-4005",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
