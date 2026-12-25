"""mechanical/K-4307 — lower rollers of a pillar jib crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4307"


def _formula(v, ctx):
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    own = v["jib_mass"] * GRAVITY
    down = load + own
    level = (load * v["reach"] + own * v["jib_center"]) / v["bearing_distance"]
    roller = level / (2.0 * math.cos(math.radians(v["half_angle"])))
    turning = (
        v["roller_friction"] * 2.0 * roller * v["pillar_diameter"] / 2.0
        + v["pivot_friction"] * (level * v["pivot_radius"] + down * v["thrust_radius"])
    ) / 1000.0
    result = {
        "vertical_force": down,
        "level_force": level,
        "roller_force": roller,
        "roller_side": roller * math.sin(math.radians(v["half_angle"])),
        "turning_moment": turning,
        "push_force": turning / v["reach"],
    }
    if v["roller_width"] is not None:
        result["line_load"] = roller * 1000.0 / v["roller_width"]
    if v["allowed_roller"] is not None:
        result["utilization"] = 100.0 * roller / v["allowed_roller"]
        if roller > v["allowed_roller"]:
            ctx.warn("roller_overloaded", "The rollers get more than their allowed load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pillar jib crane: lower roller loads",
        version="1.0.0",
        summary="Load on the two lower rollers and the top pivot of a jib that turns around a fixed pillar, and the push at the hook that starts it turning.",
        keywords=(
            "pillar jib crane roller load",
            "slewing rollers on column jib crane",
            "jib crane top pivot lower roller force",
            "柱式悬臂吊 滚轮 压力",
            "旋转滚轮 立柱 轮压",
            "悬臂吊 回转阻力 推力",
        ),
        inputs=(
            positive("load_mass", "Mass of load, hoist and trolley.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("reach", "Distance of the load from the pillar axis.", "m", "r"),
            optional_zero("jib_mass", "Mass of the turning part.", "t", "m_j", "left out"),
            optional_zero(
                "jib_center", "Distance of its center of mass from the pillar axis.", "m", "r_j", "on the axis"
            ),
            positive("bearing_distance", "Height between the top pivot and the rollers.", "m", "h"),
            Param(
                "half_angle",
                "Angle of each roller from the plane of the jib, seen from above.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=75.0,
            ),
            positive("pillar_diameter", "Diameter of the track on the pillar.", "mm", "D"),
            optional_zero(
                "roller_friction", "Resistance of the rollers over their load.", None, "μ_1", "left out", hard_max=0.5
            ),
            optional_zero("pivot_friction", "Friction in the top pivot.", None, "μ_2", "left out", hard_max=0.5),
            optional_zero("pivot_radius", "Radius of the side bearing of the pivot.", "mm", "r_1", "left out"),
            optional_zero("thrust_radius", "Mean radius of its thrust bearing.", "mm", "r_2", "left out"),
            positive("roller_width", "Width of a roller on the track.", "mm", "b", required=False),
            positive("allowed_roller", "Allowed load of a roller.", "kN", "N_a", required=False),
        ),
        outputs=(
            Output("vertical_force", "Force down on the top pivot.", "kN", "V"),
            Output("level_force", "Level force on the top pivot and, opposite, on the rollers together.", "kN", "H"),
            Output("roller_force", "Force on each roller.", "kN", "N"),
            Output("roller_side", "Part of it across the jib, which spreads the roller bracket.", "kN", "N_s"),
            Output("turning_moment", "Moment that turns the loaded jib.", "kN*m", "M_t"),
            Output("push_force", "Push at the load that starts the turn.", "kN", "F"),
            Output("line_load", "Roller force per width.", "N/mm", "p"),
            Output("utilization", "Roller force over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "V = (φ·m_Q + m_j)·g, H = (φ·m_Q·r + m_j·r_j)·g/h",
            "N = H/(2·cos β), N_s = N·sin β",
            "M_t = μ_1·N·D + μ_2·(H·r_1 + V·r_2), F = M_t/r",
            "p = N/b, η = N/N_a",
        ),
        assumptions=(
            "The two rollers stand alike on both sides of the jib plane, and the jib is level.",
            "The top pivot carries the whole weight.",
        ),
        limitations=(
            "The rollers press dents into a thin pillar and bend its wall. Check the wall, or use a stiffening ring there.",
            "A pillar that is out of plumb turns the jib by itself and adds to the push.",
            "Contact pressure between roller and pillar needs its own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4301", "mechanical/K-4308", "mechanical/K-4302", "mechanical/M-1402"),
        formula=_formula,
    )
)
