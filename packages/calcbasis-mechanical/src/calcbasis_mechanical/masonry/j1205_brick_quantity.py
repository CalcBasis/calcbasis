"""mechanical/J-1205 — number of bricks and volume of mortar for a wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import gb50924

CALC_ID = "mechanical/J-1205"


_WIDTHS = {"half": 1, "one": 2, "one_and_half": 3, "two": 4}


def _formula(v, ctx):
    length, width, height, joint = v["unit_length"], v["unit_width"], v["unit_height"], v["joint"]
    if not 8.0 <= joint <= 12.0:
        ctx.warn("joint", "Joints of ordinary mortar are 8 to 12 mm thick; other joints need a suitable mortar.")
    layers = _WIDTHS[v["thickness"]]
    thick = layers * width + (layers - 1) * joint
    per_area = 1e6 * layers / ((length + joint) * (height + joint))
    per_volume = 1000.0 * per_area / thick
    mortar = 1.0 - per_volume * length * width * height / 1e9
    volume, extra = v["area"] * thick / 1000.0, 1.0 + v["waste"]
    return {
        "units": math.ceil(per_area * v["area"] * extra - 1e-9),
        "mortar": mortar * volume * extra,
        "per_area": per_area,
        "per_volume": per_volume,
        "mortar_per_volume": mortar,
        "wall_thickness": thick,
        "wall_volume": volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of bricks and volume of mortar for a wall",
        version="1.0.0",
        summary="Bricks or blocks and mortar for a wall from the size of the unit, the joints, the thickness of the wall and its area, with an allowance for waste.",
        keywords=(
            "number of bricks",
            "brick quantity",
            "mortar volume",
            "bricks per square metre",
            "bricks per cubic metre",
            "waste",
            "用砖量",
            "砖数量",
            "砂浆用量",
            "每立方米用砖",
            "损耗",
            "masonry",
            "brick",
            "砌体",
            "砖",
        ),
        inputs=(
            Param(
                "area",
                "Area of the wall without its openings.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_length",
                "Length of the brick or block.",
                unit="mm",
                symbol="l",
                required=False,
                default=240.0,
                default_reason="standard brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_width",
                "Width of the brick or block.",
                unit="mm",
                symbol="b",
                required=False,
                default=115.0,
                default_reason="standard brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_height",
                "Height of the brick or block.",
                unit="mm",
                symbol="h",
                required=False,
                default=53.0,
                default_reason="standard brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint",
                "Thickness of the joints.",
                unit="mm",
                symbol="j",
                required=False,
                default=10.0,
                default_reason="usual joint, 8 to 12 mm",
                hard_min=0.0,
            ),
            Param(
                "thickness",
                "half: one unit width, as a wall of 115 mm or a block wall. one: 240 mm. one_and_half: 365 mm. two: 490 mm.",
                kind="choice",
                choices=("half", "one", "one_and_half", "two"),
                required=False,
                default="one",
                default_reason="wall of one brick",
            ),
            Param(
                "waste",
                "Allowance for broken and cut units and for spilt mortar.",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="net quantity",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("units", "Units to order, with waste.", "1", "N"),
            Output("mortar", "Mortar with waste, without shrinkage from dry powder.", "m**3", "V_m"),
            Output("per_area", "Net units per square metre of wall.", "1/m**2", "n_A"),
            Output("per_volume", "Net units per cubic metre of wall.", "1/m**3", "n_V"),
            Output("mortar_per_volume", "Net mortar per cubic metre of wall.", "1", "v_m"),
            Output("wall_thickness", "Thickness of the wall.", "mm", "t"),
            Output("wall_volume", "Volume of the wall.", "m**3", "V_w"),
        ),
        formulas=(
            "t = m·b + (m - 1)·j, m = 1, 2, 3, 4 unit widths",
            "n_A = m/((l + j)·(h + j)), n_V = n_A/t",
            "v_m = 1 - n_V·l·b·h",
            "N = n_A·A·(1 + w), V_m = v_m·V_w·(1 + w)",
        ),
        assumptions=(
            "All joints are full, and those along the wall, across it and in the bed are equally thick.",
            "Corners and the ends of the wall are not counted apart.",
        ),
        limitations=(
            "Plain geometry. Quotas for tenders have allowances of their own.",
            "The cavities of perforated bricks and blocks take some mortar, which is not counted. Take it into the waste.",
            "The bond of the units does not change the number, as long as headers are two widths and a joint long.",
        ),
        sources=(
            gb50924("6.1.1, 7.2.12", "Usual thickness of the joints, 8 to 12 mm. The quantities follow from geometry."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
        ),
        formula=_formula,
    )
)
