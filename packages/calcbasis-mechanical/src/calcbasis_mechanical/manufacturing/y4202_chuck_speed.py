"""mechanical/Y-4202 — permissible speed of a lathe chuck."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCHUNK, STATICS, scope_error

CALC_ID = "mechanical/Y-4202"


def _formula(v, ctx):
    force, moment = v["standstill_force"], v["jaws"] * v["jaw_moment"]
    spare = force / v["clamping_safety"] - v["working_force"]
    if spare <= 0.0:
        raise scope_error(
            CALC_ID, "the chuck does not hold the work even at low speed.", "Raise the clamping force or cut less."
        )
    grip = 30.0 / math.pi * math.sqrt(spare / moment)
    limit = 30.0 / math.pi * math.sqrt(0.67 * force / moment)
    allowed = min(x for x in (grip, limit, v["marked_speed"]) if x is not None)
    out = {"grip_speed": grip, "limit_speed": limit, "permissible_speed": allowed}
    if v["clamping_safety"] < 1.5:
        ctx.warn("low_safety", "The safety factor is below 1.5, the least value in VDI 3106.")
    if v["speed"] is not None:
        away = moment * (math.pi * v["speed"] / 30.0) ** 2
        out |= {
            "centrifugal_force": away,
            "remaining_force": max(force - away, 0.0),
            "speed_use": v["speed"] / allowed,
        }
        if v["speed"] > allowed:
            ctx.warn("too_fast", "The planned speed is above the permissible one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible speed of a lathe chuck",
        version="1.0.0",
        summary="Grip that is left at speed after the centrifugal force of the jaws, and the highest spindle speeds that keep the grip needed and stay within 67 % of the standstill force.",
        keywords=(
            "chuck speed",
            "centrifugal force",
            "grip loss",
            "EN 1550",
            "卡盘转速",
            "离心力",
            "夹紧力损失",
            "允许转速",
        ),
        inputs=(
            Param(
                "standstill_force",
                "Total clamping force at standstill.",
                unit="N",
                symbol="F_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "jaw_moment",
                "Mass times radius of the centre of mass, for one complete set of base jaw and top jaw.",
                unit="kg*m",
                symbol="M_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "jaws",
                "Number of jaws.",
                symbol="j",
                required=False,
                default=3,
                default_reason="three-jaw chuck",
                hard_max=12.0,
                hard_min=2.0,
                whole=True,
            ),
            Param(
                "working_force",
                "Clamping force needed while turning, with its safety factor.",
                unit="N",
                symbol="F_s",
                hard_min=0.0,
            ),
            Param(
                "clamping_safety",
                "Safety factor on the clamping force, at least 1.5.",
                symbol="S_s",
                required=False,
                default=1.5,
                default_reason="VDI 3106, as cited by the chuck maker",
                hard_min=1.0,
            ),
            Param(
                "speed",
                "Spindle speed planned.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "marked_speed",
                "Highest speed marked on the chuck.",
                unit="rpm",
                symbol="n_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("grip_speed", "Speed up to which the grip suffices.", "rpm", "n_1"),
            Output(
                "limit_speed", "Speed at which the centrifugal force is 67 % of the standstill force.", "rpm", "n_2"
            ),
            Output("permissible_speed", "Lowest of the limits.", "rpm", "n_a"),
            Output("centrifugal_force", "Centrifugal force of all jaws at the planned speed.", "N", "F_f"),
            Output("remaining_force", "Clamping force left at the planned speed.", "N", "F_r"),
            Output("speed_use", "Planned speed over the permissible one.", "1", "u_n"),
        ),
        formulas=(
            "n_1 = 30/π·√((F_0/S_s − F_s)/(j·M_j))",
            "n_2 = 30/π·√(0.67·F_0/(j·M_j))",
            "F_f = j·M_j·(π·n/30)², F_r = F_0 − F_f",
        ),
        assumptions=(
            "The jaws hold from outside, so the centrifugal force opens them.",
            "The whole centrifugal force is lost from the grip; a stiff chuck and work lose a little less.",
        ),
        limitations=(
            "Never go above the speed marked on the chuck, whatever comes out here.",
            "The standard texts of VDI 3106 and DIN EN 1550 were not read; the factors come from the manual of a chuck maker.",
            "Unbalanced work needs a lower speed.",
        ),
        sources=(
            SCHUNK,
            STATICS,
        ),
        related=(
            "mechanical/Y-4201",
            "mechanical/Y-4208",
            "mechanical/Y-1001",
        ),
        formula=_formula,
    )
)
