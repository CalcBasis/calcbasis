"""mechanical/L-5303 — ice load on towers, cables and guys, GB 50135-2019 4.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import gb50135

CALC_ID = "mechanical/L-5303"


def _formula(v, ctx):
    thickness = v["ice_thickness"] * v["height_factor"]
    unit = v["ice_unit_weight"]
    if v["member"] == "other":
        if v["diameter"] is not None:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: diameter is only for round members.", hint="Other members use the load per surface area.")  # fmt: skip
        return {"area_load": 0.6 * thickness * unit * 1e-3, "local_thickness": thickness}
    if v["diameter"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a round member needs diameter.", hint="Outside diameter of the tube, cable, guy or wire.")  # fmt: skip
    t = thickness * v["diameter_factor"]
    return {
        "line_load": math.pi * t * (v["diameter"] + t) * unit * 1e-6,
        "local_thickness": t,
        "iced_diameter": v["diameter"] + 2.0 * t,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ice load on towers, masts, cables and guys (GB 50135)",
        version="1.0.0",
        summary="Ice weight on round members, cables and guys per length and on other members per area to GB 50135-2019, with the iced diameter for the wind load.",
        keywords=(
            "GB 50135",
            "ice load on tower",
            "atmospheric icing",
            "guyed mast ice",
            "cable ice load",
            "basic ice thickness",
            "高耸结构覆冰",
            "塔架覆冰荷载",
            "基本覆冰厚度",
            "拉绳覆冰",
        ),
        inputs=(
            Param(
                "ice_thickness",
                "Basic ice thickness 10 m above ground: 5 to 10 mm in light, 15 to 20 mm in medium and 20 to 50 mm in heavy ice zones.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "member",
                "Round member, cable, guy or wire, or a member with another section.",
                kind="choice",
                choices=("round", "other"),
            ),
            Param(
                "diameter",
                "Diameter of the round member.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter_factor",
                "Factor for the diameter from Table 4.3.3-1, from 1.10 at 5 mm to 0.60 from 70 mm on.",
                symbol="α_1",
                default=1.0,
                default_reason="Diameter of 10 mm; safe side for thicker members.",
                hard_min=0.6,
                hard_max=1.1,
            ),
            Param(
                "height_factor",
                "Factor for the height from Table 4.3.3-2, from 1.0 at 10 m to 2.8 from 350 m on.",
                symbol="α_2",
                hard_min=1.0,
                hard_max=2.8,
            ),
            Param(
                "ice_unit_weight",
                "Unit weight of the ice.",
                unit="kN/m^3",
                symbol="γ",
                default=9.0,
                default_reason="Usual value of 4.3.3.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("line_load", "Ice weight per length of a round member.", "kN/m", "q_l"),
            Output("area_load", "Ice weight per surface area of another member.", "kN/m^2", "q_a"),
            Output("local_thickness", "Ice thickness at the member.", "mm", "t"),
            Output("iced_diameter", "Diameter with ice, for the wind load.", "mm", "d_i"),
        ),
        formulas=(
            "Round: t = α_1 α_2 b, q_l = π t (d + t) γ",
            "Other: t = α_2 b, q_a = 0.6 α_2 b γ",
            "d_i = d + 2 t",
        ),
        assumptions=("The ice has an even thickness around a round member.",),
        limitations=(
            "The factor tables are not included.",
            "Ice that falls off one side only, and wind on the iced structure, need load cases of their own.",
            "Overhead power lines follow the rules of the power industry.",
        ),
        sources=(
            gb50135(
                "4.3.1 to 4.3.3, Eq. 4.3.3-1, 4.3.3-2",
                "Basic ice thickness ranges and the ice weight per length and per area.",
            ),
        ),
        related=(
            "mechanical/L-5302",
            "mechanical/L-4210",
        ),
        formula=_formula,
    )
)
