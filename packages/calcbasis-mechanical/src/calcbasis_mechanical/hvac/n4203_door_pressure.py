"""mechanical/N-4203 — largest pressure at an escape door."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, GB_55036, scope_error

CALC_ID = "mechanical/N-4203"


def _formula(v, ctx):
    wide, arm = v["leaf_width"], v["leaf_width"] - v["handle_distance"]
    if arm <= 0.0:
        raise scope_error(CALC_ID, "the handle lies outside the door.", "Check the distance from the free edge.")
    push, closer = v["push"], v["closer_moment"] / arm
    if closer >= push:
        raise scope_error(
            CALC_ID,
            f"the closer alone needs {closer:.0f} N, so the door does not open.",
            "Take a closer with a smaller moment.",
        )
    load = wide * wide * v["leaf_height"] / 2.0  # moment per pressure, m³
    most = (push - closer) * arm / load
    out = {"maximum_pressure": most, "closer_force": closer}
    given = v["pressure"]
    if given is not None:
        out["push_needed"] = closer + given * load / arm
        out["maximum_closer_moment"] = push * arm - given * load
        if given > most * (1.0 + 1e-9):
            ctx.warn("door_too_heavy", "People cannot open the door at the design pressure.")
        if out["maximum_closer_moment"] < 0.0:
            ctx.warn("no_closer_possible", "At this pressure the door cannot be opened even without a closer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Largest pressure at an escape door that can still be opened (GB 51251)",
        version="1.0.0",
        summary=(
            "Largest pressure of a pressurised stair or lobby at which a person can still open the door, from the "
            "door, its closer and the push of a person, after clause 3.4.9 of GB 51251, with the push needed at a "
            "given pressure."
        ),
        keywords=(
            "door opening force",
            "maximum pressure difference stair door",
            "door closer torque",
            "pressurised stair door force",
            "疏散门最大允许压力差",
            "开门力",
            "闭门器力矩",
            "加压送风余压值",
            "门推力",
        ),
        inputs=(
            Param("leaf_width", "Width of one leaf.", unit="m", symbol="W_m", hard_min=0.0, hard_min_exclusive=True),
            Param("leaf_height", "Height of the leaf.", unit="m", symbol="H_m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "handle_distance",
                "Distance from the handle to the free edge of the leaf.",
                unit="m",
                symbol="d_m",
                hard_min=0.0,
            ),
            Param(
                "closer_moment",
                "Moment of the door closer when the door opens.",
                unit="N*m",
                symbol="M_c",
                hard_min=0.0,
            ),
            Param(
                "push",
                "Push of a person on the door.",
                unit="N",
                symbol="F_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=133.0,
                range_reason="110 N in the standard",
                default=110.0,
                default_reason="value of the standard",
            ),
            Param(
                "pressure",
                "Design pressure across the door, to be checked.",
                unit="Pa",
                symbol="p_d",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("maximum_pressure", "Largest pressure across the door.", "Pa", "p_m"),
            Output("closer_force", "Push at the handle against the closer.", "N", "F_c"),
            Output("push_needed", "Push needed at the design pressure.", "N", "F_n"),
            Output("maximum_closer_moment", "Largest moment of the closer at the design pressure.", "N*m", "M_m"),
        ),
        formulas=(
            "F_c = M_c/(W_m − d_m)",
            "p_m = 2·(F_p − F_c)·(W_m − d_m)/(W_m·A_m), A_m = W_m·H_m",
            "F_n = F_c + p_d·W_m·A_m/(2·(W_m − d_m))",
            "M_m = F_p·(W_m − d_m) − p_d·W_m·A_m/2",
        ),
        assumptions=(
            "The door opens against the pressure and turns at its edge.",
            "The hinges turn without friction.",
        ),
        limitations=(
            (
                "Lobbies need 25 to 30 Pa and stairs 40 to 50 Pa against the corridor. If the door allows less, take "
                "a weaker closer or relieve the pressure."
            ),
            ("The moment of a closer grows with the angle of the door and its setting; use the value of its maker."),
        ),
        sources=(
            GB_51251,
            GB_55036,
        ),
        related=("mechanical/N-4201",),
        formula=_formula,
    )
)
