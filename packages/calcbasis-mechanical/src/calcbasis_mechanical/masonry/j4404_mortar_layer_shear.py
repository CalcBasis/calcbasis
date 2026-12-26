"""mechanical/J-4404 — shear resistance of a masonry wall strengthened with a reinforced mortar layer (GB 50702)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LAYER_MORTAR, LAYER_WORK, OLD_SHEAR, SHEAR_DESIGN, STRENGTHENING_SCOPE, gb50702, with_new_shear

CALC_ID = "mechanical/J-4404"


def _formula(v, ctx):
    hand = v["work"] == "hand"
    strength = LAYER_MORTAR[v["mortar"]][hand]
    mortar = 0.02 * strength * v["total_thickness"] * v["length"]
    bars = 0.2 * v["bar_strength"] * v["bar_area"] * v["length"] / v["bar_spacing"]
    out = with_new_shear(v, ctx, (1.0 if hand else 1.5) * (mortar + bars) / 1000.0, 0.9)
    return out | {"mortar_strength": strength}


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a masonry wall strengthened with a reinforced mortar layer (GB 50702)",
        version="1.0.0",
        summary="Shear resistance, with or without an earthquake, of a masonry wall with a new layer of mortar and steel mesh.",
        keywords=(
            "mortar overlay",
            "mesh reinforced mortar",
            "shear wall",
            "钢筋网水泥砂浆面层",
            "钢筋网砂浆",
            "shear strengthening",
            "seismic strengthening",
            "抗剪加固",
            "抗震加固",
            "受剪承载力",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design shear force in the plane of the wall.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SHEAR_DESIGN,
            OLD_SHEAR,
            Param(
                "length",
                "Length of the wall, along the force.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_thickness",
                "Thickness of the layer; for layers on both faces their sum.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_area",
                "Area of the horizontal bars at one level. The code speaks of one row: with layers on both faces, one face is the safe reading.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
            ),
            Param(
                "bar_spacing",
                "Vertical spacing of the horizontal bars.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the horizontal bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=270.0,
                default_reason="bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar of the layer. M10 and M15: plain cement mortar. From M30: polymer mortar or composite mortar.",
                kind="choice",
                choices=("M10", "M15", "M30", "M35", "M40", "M45"),
                required=False,
                default="M10",
                default_reason="lowest grade for shear",
            ),
            LAYER_WORK,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the strengthened wall.", "kN", "V_R"),
            Output(
                "added_resistance",
                "Part of the new layer, over the seismic factor of 0.9 with an earthquake.",
                "kN",
                "V_sj",
            ),
            Output("gain", "Resistance after strengthening over that of the old wall.", "1", "r_V"),
            Output("mortar_strength", "Design compressive strength of the mortar, Table 6.2.1.", "MPa", "f"),
        ),
        formulas=(
            "V_sj = k·(0.02·f·b·h + 0.2·f_y·A_s·h/s)",
            "k = 1 by hand, 1.5 for sprayed mortar",
            "V_R = V_m + V_sj, with an earthquake V_m + V_sj/0.9",
            "U = V/V_R",
        ),
        assumptions=(
            "The mesh is tied through the wall and to the floors above and below.",
            "The bars reach only 20 to 30 % of their strength, as tests showed; the factor of 0.2 stands for that.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "The old mortar should reach M1 in brick masonry (M0.4 in low buildings) and must reach M2.5 in block masonry.",
            "Each layer is 35 to 50 mm thick.",
        ),
        sources=(gb50702("6.1.2, 6.2.1, 6.3.1, 6.3.2, 6.4.2", "Equations 6.3.1, 6.3.2 and 6.4.2, and Table 6.2.1."),),
        related=(
            "mechanical/J-2203",
            "mechanical/J-4005",
            "mechanical/J-4006",
            "mechanical/J-4402",
            "mechanical/J-4403",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
