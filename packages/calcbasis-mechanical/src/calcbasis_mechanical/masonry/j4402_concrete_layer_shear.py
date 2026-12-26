"""mechanical/J-4402 — shear resistance of a masonry wall strengthened with a concrete layer (GB 50702)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CONCRETE, OLD_MASONRY, OLD_SHEAR, SHEAR_DESIGN, STRENGTHENING_SCOPE, gb50702, with_new_shear

CALC_ID = "mechanical/J-4402"


def _formula(v, ctx):
    use = 0.8 if v["masonry"] == "brick" else 0.7
    concrete = 0.44 * use * CONCRETE[v["concrete"]][1] * v["total_thickness"] * v["length"]
    bars = 0.8 * 0.9 * v["bar_strength"] * v["bar_area"] * v["length"] / v["bar_spacing"]
    return with_new_shear(v, ctx, (concrete + bars) / 1000.0, 0.85)


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a masonry wall strengthened with a concrete layer (GB 50702)",
        version="1.0.0",
        summary="Shear resistance, with or without an earthquake, of a masonry wall with a new layer of reinforced concrete.",
        keywords=(
            "concrete overlay",
            "shotcrete wall",
            "shear wall",
            "钢筋混凝土面层",
            "板墙加固",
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
            OLD_MASONRY,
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
                "concrete",
                "Grade of the new concrete.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40"),
                required=False,
                default="C20",
                default_reason="lowest grade allowed",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the strengthened wall.", "kN", "V_R"),
            Output(
                "added_resistance",
                "Part of the new layer, over the seismic factor of 0.85 with an earthquake.",
                "kN",
                "V_cs",
            ),
            Output("gain", "Resistance after strengthening over that of the old wall.", "1", "r_V"),
        ),
        formulas=(
            "V_cs = 0.44·α_c·f_t·b·h + 0.8·α_s·f_y·A_s·h/s",
            "α_c = 0.8 for brick, 0.7 for blocks; α_s = 0.9",
            "V_R = V_m + V_cs, with an earthquake V_m + V_cs/0.85",
            "U = V/V_R",
        ),
        assumptions=(
            "The layer is tied to the wall and to the floors above and below, so that both work together.",
            "Both reach their resistance at the same time.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "Each layer must be at least 60 mm thick, or 50 mm when sprayed.",
            "For an earthquake the code prefers layers on both faces.",
        ),
        sources=(gb50702("5.3.1, 5.3.2, 5.4.2", "Equations 5.3.1, 5.3.2 and 5.4.2."),),
        related=(
            "mechanical/J-2203",
            "mechanical/J-4005",
            "mechanical/J-4006",
            "mechanical/J-4401",
            "mechanical/J-4404",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
