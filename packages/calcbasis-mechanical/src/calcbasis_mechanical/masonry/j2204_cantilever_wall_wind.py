"""mechanical/J-2204 — boundary wall or parapet in the wind (CECS 281)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BED_STRENGTH, cecs281, gb50003, gb55001

CALC_ID = "mechanical/J-2204"


def _formula(v, ctx):
    load = v["wall_factor"] * v["wind_factor"] * v["wind_load"]
    height, t = v["height"], v["thickness"]
    moment, shear = load * height**2 / 2.0, load * height
    bending = v["bed_strength"] * t**2 / 6.0 / 1000.0
    sliding = v["shear_strength"] * 2.0 * t / 3.0
    use = max(moment / bending, shear / sliding)
    safety = v["unit_weight"] * height * (t / 1000.0) ** 2 / 2.0 / moment
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall fails at its foot. Make it thicker or lower, or add piers.")
    if safety < 1.0:
        ctx.warn("needs_bond", "The weight alone does not hold the wall: it stands only by the bond of the mortar.")
    return {
        "utilization": use,
        "moment": moment,
        "moment_capacity": bending,
        "shear": shear,
        "shear_capacity": sliding,
        "overturning_safety": safety,
        "highest_wall": math.sqrt(2.0 * bending / load),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boundary wall or parapet in the wind (CECS 281)",
        version="1.0.0",
        summary="Bending and shear at the foot of a free-standing wall, parapet or balcony wall under wind, and its safety against overturning by its own weight.",
        keywords=(
            "boundary wall",
            "parapet",
            "free-standing wall",
            "cantilever wall",
            "围墙",
            "女儿墙",
            "阳台栏板",
            "悬臂墙",
            "抗倾覆",
            "CECS 281",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "wind_load",
                "Characteristic wind load ω_k on the wall, with gust, shape and height factors.",
                unit="kPa",
                symbol="ω_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the wall above its foot.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            BED_STRENGTH,
            Param(
                "shear_strength",
                "Design shear strength of the masonry, from mechanical/J-1005.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_weight",
                "Unit weight of the wall.",
                unit="kN/m**3",
                symbol="γ_m",
                required=False,
                default=18.0,
                default_reason="brickwork without plaster",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_factor",
                "Partial factor of the wind load.",
                symbol="γ_Q",
                required=False,
                default=1.5,
                default_reason="GB 55001; CECS 281 of 2010 has 1.4",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_factor",
                "Factor for self-bearing walls.",
                symbol="γ_1",
                required=False,
                default=0.9,
                default_reason="CECS 281, A.1.2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment", "Design moment at the foot.", "kN*m/m", "M"),
            Output("moment_capacity", "Moment that the bond of the joints carries.", "kN*m/m", "M_u"),
            Output("shear", "Design shear force at the foot.", "kN/m", "V"),
            Output("shear_capacity", "Shear force that the masonry carries.", "kN/m", "V_u"),
            Output("overturning_safety", "Moment of the weight about the edge over the design moment.", "1", "n_o"),
            Output("highest_wall", "Greatest height for this thickness in bending.", "m", "H_u"),
        ),
        formulas=(
            "ω = γ_1·γ_Q·ω_k",
            "M = ω·H²/2 ≤ f_tm1·h²/6",
            "V = ω·H ≤ (2/3)·f_v·h",
            "n_o = γ_m·H·h²/(2·M)",
        ),
        assumptions=(
            "A strip of one metre, fixed at its foot, without piers.",
            "The weight of the wall is left out of the bending check, as in the code.",
        ),
        limitations=(
            "CECS 281:2010 is a standard of an association. Its load factors are older than GB 55001-2021 and GB 55002-2021, so the factors of today are used here.",
            "The slenderness needs a check of its own (mechanical/J-1401).",
            "The code does not cover sites of intensity 9. For earthquakes use mechanical/J-2302.",
            "The code gives no limit for the overturning; judge the safety for your case.",
        ),
        sources=(
            cecs281(
                "A.1, A.2",
                "Wind load and check of cantilever walls. The equations are pictures in the public copy, so they were set up again from the statics of a cantilever.",
            ),
            gb50003("5.4.1, 5.4.2", "Bending and shear of plain masonry."),
            gb55001("3.1.13", "Partial factor of 1.5."),
        ),
        related=(
            "mechanical/J-1005",
            "mechanical/J-2302",
            "mechanical/J-2503",
        ),
        formula=_formula,
    )
)
