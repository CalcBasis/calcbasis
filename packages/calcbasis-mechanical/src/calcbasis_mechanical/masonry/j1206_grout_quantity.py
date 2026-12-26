"""mechanical/J-1206 — volume of grout for a wall of hollow concrete blocks."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003

CALC_ID = "mechanical/J-1206"


def _formula(v, ctx):
    ratio = v["void_ratio"] * v["grouted_share"]
    per_area = ratio * v["thickness"] / 1000.0
    net = per_area * v["area"]
    if v["grouted_share"] < 0.33:
        ctx.warn(
            "few_holes", "Below 33 % of filled holes the wall does not count as grouted masonry (GB 50003, 3.2.1)."
        )
    return {"grout": net * (1.0 + v["waste"]), "net_grout": net, "per_area": per_area, "area_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Volume of grout for a wall of hollow concrete blocks",
        version="1.0.0",
        summary="Grout that the holes of a block wall take, from the thickness of the wall, the void ratio of the blocks and the share of filled holes.",
        keywords=(
            "grout volume",
            "grout quantity",
            "grouted blocks",
            "core fill",
            "hollow block wall",
            "灌孔混凝土",
            "灌孔混凝土用量",
            "芯柱混凝土",
            "灌孔率",
            "孔洞率",
            "砌块墙",
            "masonry",
            "GB 50003",
            "砌体结构",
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
                "thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="t",
                required=False,
                default=190.0,
                default_reason="usual block",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "void_ratio",
                "Holes over the gross area of the block.",
                symbol="δ",
                required=False,
                default=0.46,
                default_reason="largest for common blocks, GB 50003, 9.2.3",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "grouted_share",
                "Filled holes over all holes. 1: every hole is filled.",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "waste",
                "Extra for loss and for grout that enters the joints, for example 0.1.",
                symbol="w",
                required=False,
                default=0.05,
                default_reason="common allowance",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("grout", "Grout to order.", "m**3", "V_o"),
            Output("net_grout", "Grout in the holes.", "m**3", "V_g"),
            Output("per_area", "Grout in the holes for one square metre of wall.", "m**3/m**2", "v_g"),
            Output("area_ratio", "Area of grout over the gross area of the wall.", "1", "α"),
        ),
        formulas=(
            "α = δ·ρ",
            "v_g = α·t, V_g = v_g·A",
            "V_o = V_g·(1 + w)",
        ),
        assumptions=(
            "The holes run through from course to course and are filled over the full height.",
            "The space of the bars in the holes is not deducted.",
        ),
        limitations=(
            SCOPE,
            "Bond beams and lintel blocks need extra concrete.",
            "The holes of blocks taper; use the mean area of the holes.",
        ),
        sources=(
            gb50003(
                "3.2.1, 9.2.3",
                "Equation 3.2.1-2 for the share of grout, the least share of 33 %, and the largest void ratio of 46 %.",
            ),
        ),
        related=(
            "mechanical/J-1003",
            "mechanical/J-1205",
            "mechanical/J-3301",
        ),
        formula=_formula,
    )
)
