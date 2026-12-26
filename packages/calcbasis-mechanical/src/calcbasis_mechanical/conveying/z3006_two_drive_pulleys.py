"""mechanical/Z-3006 — belt tensions with two drive pulleys."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TWO_DRIVES

CALC_ID = "mechanical/Z-3006"


def _formula(v, ctx):
    total = v["drive_force"] * v["starting_factor"]
    first, second = total * v["first_share"], total * (1.0 - v["first_share"])
    grip_1 = math.expm1(v["first_friction"] * math.radians(v["first_wrap"]))
    grip_2 = math.expm1(v["second_friction"] * math.radians(v["second_wrap"]))
    both = grip_1 + grip_2 + grip_1 * grip_2  # e1·e2 - 1
    needed = max(second / grip_2, first / grip_1 - second)
    slack = needed if v["slack_tension"] is None else v["slack_tension"]
    middle = slack + second
    out = {
        "needed_slack": needed,
        "tight_tension": middle + first,
        "middle_tension": middle,
        "first_force": first,
        "second_force": second,
        "best_share": (1.0 + grip_2) * grip_1 / both,
        "best_slack": total / both,
    }
    if first > 0.0:
        out["first_reserve"] = middle * grip_1 / first
    if second > 0.0:
        out["second_reserve"] = slack * grip_2 / second
    if slack < needed * (1.0 - 1e-9):
        ctx.warn("slips", "The take-up tension is too low: a drive pulley slips.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt tensions with two drive pulleys",
        version="1.0.0",
        summary="Least slack side tension of a belt driven by two pulleys in series for a given share of the force, the tensions between them, the best share, and the safety against slip.",
        keywords=(
            "dual drive pulley",
            "tandem drive",
            "power split",
            "load sharing",
            "slack side tension",
            "双滚筒驱动",
            "双驱动滚筒",
            "功率分配",
            "功率配比",
            "打滑",
        ),
        inputs=(
            Param(
                "drive_force",
                "Total force at the two drive pulleys.",
                unit="kN",
                symbol="F_U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_share",
                "Share of the force on the first pulley, the one that meets the tight side.",
                symbol="k_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "first_wrap",
                "Wrap at the first pulley.",
                unit="deg",
                symbol="α_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "second_wrap",
                "Wrap at the second pulley.",
                unit="deg",
                symbol="α_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "first_friction",
                "Friction between belt and first pulley.",
                symbol="μ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "second_friction",
                "Friction between belt and second pulley.",
                symbol="μ_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "starting_factor",
                "Greatest force when starting over the force given.",
                symbol="p",
                required=False,
                default=1.0,
                default_reason="the force given is already the greatest one",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "slack_tension",
                "Slack side tension that the take-up gives.",
                unit="kN",
                symbol="T_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("needed_slack", "Least slack side tension at this share.", "kN", "T_2min"),
            Output(
                "tight_tension", "Tight side tension, with the given slack tension or else the least one.", "kN", "T_1"
            ),
            Output("middle_tension", "Tension between the pulleys.", "kN", "T_m"),
            Output("first_force", "Force at the first pulley.", "kN", "F_1"),
            Output("second_force", "Force at the second pulley.", "kN", "F_2"),
            Output("first_reserve", "Force that the first pulley can pass over the force it must.", "1", "S_1"),
            Output("second_reserve", "The same for the second pulley.", "1", "S_2"),
            Output("best_share", "Share of the first pulley at which both slip together.", "1", "k_opt"),
            Output("best_slack", "Slack side tension needed at this best share.", "kN", "T_2opt"),
        ),
        formulas=(
            "T_2 ≥ F_2/(e^(μ_2·α_2) − 1)",
            "T_m = T_2 + F_2 ≥ F_1/(e^(μ_1·α_1) − 1)",
            "k_opt = e_2·(e_1 − 1)/(e_1·e_2 − 1), T_2opt = p·F_U/(e_1·e_2 − 1), e_i = e^(μ_i·α_i)",
        ),
        assumptions=(
            "Each pulley can pass its share: the drives are controlled to it.",
            "Tension from speed and bending of the belt is left out.",
        ),
        limitations=(
            "The sag of the belt may need more slack side tension than the drive: see mechanical/Z-3001.",
            "If the second pulley touches the dirty side of the belt, take a low friction for it.",
        ),
        sources=(TWO_DRIVES,),
        related=(
            "mechanical/Z-3001",
            "mechanical/Z-3009",
            "mechanical/Z-2101",
            "mechanical/Z-4301",
        ),
        formula=_formula,
    )
)
