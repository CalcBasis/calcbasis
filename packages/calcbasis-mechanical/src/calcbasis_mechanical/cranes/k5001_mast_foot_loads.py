"""mechanical/K-5001 — loads of a tower crane at the foot of its mast."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5001"


def _formula(v, ctx):
    masses = [(row["mass"], row["lever"]) for row in v["parts"]]
    winds = [(row["force"], row["height"]) for row in v["winds"] or ()]
    lifted = v["dynamic_factor"] * v["load_mass"]
    vertical = (sum(m for m, _ in masses) + lifted) * GRAVITY
    own = sum(m * x for m, x in masses) * GRAVITY
    weights = own + lifted * v["load_radius"] * GRAVITY
    push = sum(f * h for f, h in winds)
    # wind turns with the crane, so it adds to the moment in either direction
    moment = abs(weights) + push
    horizontal = sum(f for f, _ in winds)
    result = {
        "vertical": vertical,
        "own_moment": own,
        "weight_moment": weights,
        "wind_moment": push,
        "moment": moment,
        "horizontal": horizontal,
        "eccentricity": moment / vertical,
    }
    side = v["leg_distance"]
    if side is None:
        if v["slewing_torque"] > 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: leg_distance is missing.",
                hint="The slewing torque only acts on the legs. Enter leg_distance, or leave the torque out.",
            )
        return result
    corner = moment / (math.sqrt(2.0) * side)
    even = moment / (2.0 * side)
    result |= {
        "leg_push": vertical / 4.0 + corner,
        "leg_pull": corner - vertical / 4.0,
        "side_push": vertical / 4.0 + even,
        "leg_shear": horizontal / 4.0 + v["slewing_torque"] / (2.0 * math.sqrt(2.0) * side),
    }
    if result["leg_pull"] > 0.0:
        ctx.warn("leg_pulls", "One leg pulls upward. Its anchor must hold this force.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane: loads at the mast foot and anchors",
        version="1.0.0",
        summary="Vertical load, tipping moment, horizontal force and leg loads at the foot of a free standing tower crane, from its parts, the load, wind and slewing.",
        keywords=(
            "tower crane foundation loads",
            "tower crane base moment",
            "mast foot reaction",
            "tower crane anchor load",
            "塔式起重机 基础载荷",
            "塔吊 基础 弯矩 竖向力",
            "塔身 支腿 拉力 压力",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the crane: mast, jib, counter-jib, counterweight, cab and others.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param("mass", "Mass of the part.", unit="t", symbol="m_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "lever",
                        "Its center from the mast axis. Toward the jib is positive, toward the counterweight negative.",
                        unit="m",
                        symbol="x_i",
                    ),
                ),
            ),
            optional_zero(
                "load_mass", "Mass of load, trolley and hook block. Zero for the empty crane.", "t", "m_Q", "no load"
            ),
            optional_zero("load_radius", "Radius of the load.", "m", "R", "no load"),
            Param(
                "dynamic_factor",
                "Dynamic factor for the load.",
                symbol="φ",
                default=1.0,
                default_reason="static load",
                hard_min=1.0,
            ),
            Param(
                "winds",
                "Horizontal forces: wind on mast, jib and load, all in the worst direction.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    Param("force", "Horizontal force.", unit="kN", symbol="W_i", hard_min=0.0),
                    Param("height", "Its height above the mast foot.", unit="m", symbol="h_i", hard_min=0.0),
                ),
            ),
            optional_zero("slewing_torque", "Torque from starting or braking the slewing.", "kN*m", "T", "no slewing"),
            positive(
                "leg_distance", "Distance between two neighboring legs of the square mast.", "m", "a", required=False
            ),
        ),
        outputs=(
            Output("vertical", "Vertical load.", "kN", "V"),
            Output("own_moment", "Moment of the crane itself. Negative: toward the counterweight.", "kN*m", "M_G"),
            Output("weight_moment", "Moment of crane and load.", "kN*m", "M_V"),
            Output("wind_moment", "Moment of the horizontal forces.", "kN*m", "M_W"),
            Output("moment", "Tipping moment, without sign.", "kN*m", "M"),
            Output("horizontal", "Horizontal force.", "kN", "H"),
            Output("eccentricity", "Tipping moment over vertical load.", "m", "e"),
            Output("leg_push", "Largest load of a leg, with the jib over a corner.", "kN", "N_max"),
            Output("leg_pull", "Pull of the opposite leg. Negative: it still presses.", "kN", "N_t"),
            Output("side_push", "Largest load of a leg, with the jib along a side.", "kN", "N_s"),
            Output("leg_shear", "Largest horizontal force of a leg.", "kN", "H_l"),
        ),
        formulas=(
            "V = (Σ m_i + φ·m_Q)·g, H = Σ W_i",
            "M_G = Σ m_i·x_i·g, M_V = M_G + φ·m_Q·R·g, M_W = Σ W_i·h_i",
            "M = |M_V| + M_W, e = M/V",
            "N_max = V/4 + M/(√2·a), N_t = M/(√2·a) − V/4",
            "N_s = V/4 + M/(2·a)",
            "H_l = H/4 + T/(2·√2·a)",
        ),
        assumptions=(
            "The mast stands free, with four equal legs in a square, and the jib can point in any direction.",
            "The wind blows in the direction in which it makes the moment larger.",
        ),
        limitations=(
            "The moment grows when the mast bends. See the page for the sideways movement of the mast.",
            "A crane with wall ties loads its foundation in another way. See the page for mast ties.",
            "Loads are not multiplied by safety factors. The foundation, the soil and the anchors need their own design.",
            "The maker of the crane gives binding values in its manual.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5108",
            "mechanical/K-5009",
            "mechanical/K-5201",
            "mechanical/K-5003",
            "mechanical/K-7002",
        ),
        formula=_formula,
    )
)
