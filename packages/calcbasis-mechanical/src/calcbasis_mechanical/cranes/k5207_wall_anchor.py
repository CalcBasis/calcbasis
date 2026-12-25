"""mechanical/K-5207 — bracket and bolts of a tower crane tie at the building."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5207"


def _formula(v, ctx):
    turn = math.radians(v["rod_angle"])
    normal, along = v["rod_force"] * math.cos(turn), v["rod_force"] * math.sin(turn)
    height = v["vertical_force"]
    count = 2.0 * v["bolts_per_side"]
    long, tall = v["plate_length"], v["plate_height"]
    if v["bolt_spacing"] >= long:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolts are outside the plate.",
            hint="bolt_spacing must be smaller than plate_length.",
        )
    moment = along * v["pin_distance"]  # kN·mm
    spread = moment / (v["bolts_per_side"] * v["bolt_spacing"])
    pull = normal / count + spread
    push = max(spread - normal / count, 0.0)
    shear = math.hypot(along, height) / count
    out = {
        "normal_force": normal,
        "wall_shear": along,
        "bracket_moment": moment / 1000.0,
        "bolt_pull": pull,
        "bolt_pull_push": push,
        "bolt_shear": shear,
        "wall_pressure": 1000.0 * (normal / (long * tall) + 6.0 * moment / (tall * long**2)),
    }
    if v["pull_capacity"] is not None and v["shear_capacity"] is not None:
        out["utilization"] = 100.0 * math.hypot(pull / v["pull_capacity"], shear / v["shear_capacity"])
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "Pull and shear together are too large for the bolts.")
    if v["pressure_limit"] is not None and out["wall_pressure"] > v["pressure_limit"] * (1.0 + 1e-9):
        ctx.warn("wall_crushed", "The pressure below the plate is above the limit of the wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anchor of a tower crane tie at the building",
        version="1.0.0",
        summary="Forces that a tie rod puts on a building, the pull and shear of each bolt in the wall bracket, and the pressure below its plate, for a rod that pulls or pushes at an angle.",
        keywords=(
            "tower crane tie anchor building bolts",
            "wall bracket tower crane tie force on slab",
            "embedded plate tower crane anchorage",
            "tie rod reaction on building structure",
            "塔吊 附着 预埋件 螺栓",
            "附着支座 建筑结构 受力",
            "附墙 埋件 拉力 剪力",
        ),
        inputs=(
            positive("rod_force", "Rod force. The page checks pull and push.", "kN", "N"),
            Param(
                "rod_angle",
                "Angle in plan between the rod and a line square to the wall.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=89.0,
            ),
            optional_zero(
                "vertical_force",
                "Vertical force at the bracket, such as half the weight of the rod.",
                "kN",
                "V",
                "left out",
            ),
            positive("pin_distance", "Distance of the pin from the wall.", "mm", "e"),
            Param(
                "bolts_per_side",
                "Bolts in each of the two vertical lines.",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
            positive("bolt_spacing", "Distance of the two lines along the wall.", "mm", "s"),
            positive("plate_length", "Plate along the wall.", "mm", "L"),
            positive("plate_height", "Plate height.", "mm", "h"),
            positive("pull_capacity", "Permissible pull of one bolt.", "kN", "F_ta", required=False),
            positive("shear_capacity", "Permissible shear of one bolt.", "kN", "F_va", required=False),
            positive("pressure_limit", "Permissible pressure on the wall.", "MPa", "p_a", required=False),
        ),
        outputs=(
            Output("normal_force", "Force on the building, square to the wall.", "kN", "Z"),
            Output("wall_shear", "Force on the building, along the wall.", "kN", "Q"),
            Output("bracket_moment", "Moment of the bracket at the wall.", "kN*m", "M"),
            Output("bolt_pull", "Largest bolt pull when the rod pulls.", "kN", "F_t"),
            Output("bolt_pull_push", "Largest bolt pull when the rod pushes.", "kN", "F_t2"),
            Output("bolt_shear", "Shear of one bolt.", "kN", "F_v"),
            Output("wall_pressure", "Largest pressure below the plate when the rod pushes.", "MPa", "p"),
            Output("utilization", "Pull and shear together, in percent.", "percent", "η"),
        ),
        formulas=(
            "Z = N·cos β, Q = N·sin β, M = Q·e",
            "F_t = Z/(2·n_1) + M/(n_1·s), F_t2 = max[M/(n_1·s) − Z/(2·n_1), 0]",
            "F_v = √(Q² + V²)/(2·n_1)",
            "p = Z/(L·h) + 6·M/(h·L²)",
            "η = √[(F_t/F_ta)² + (F_v/F_va)²]",
        ),
        assumptions=(
            "The plate is stiff. When the rod pulls, the two lines of bolts carry the moment as a pair of forces.",
            "All bolts share the shear evenly.",
            "The pressure is spread in a straight line below the plate.",
        ),
        limitations=(
            "If the largest pressure is more than twice Z/(L·h), part of the plate lifts and the real pressure is a little higher.",
            "The concrete around the bolts can break out before the bolts fail. Check it with your concrete code.",
            "The slab or wall must also carry both forces as a whole. Give them to the engineer of the building.",
            "A bendable plate pries on the bolts and adds pull.",
            "The moment of the vertical force is left out, because it is small for a short bracket.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5203",
            "mechanical/K-5205",
            "mechanical/K-5201",
            "mechanical/K-5213",
        ),
        formula=_formula,
    )
)
