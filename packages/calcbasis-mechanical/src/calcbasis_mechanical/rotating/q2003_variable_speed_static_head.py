"""mechanical/Q-2003 — variable speed pump against a static head."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, one_of, scope_error

CALC_ID = "mechanical/Q-2003"


def _formula(v, ctx):
    static, top, q1, h1 = v["static_head"], v["shutoff_head"], v["full_flow"], v["full_head"]
    if not static <= h1 < top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head at full speed must lie between the static head and the head at zero flow.",
            hint="The operating point is where the falling pump curve meets the rising system curve.",
        )
    least = math.sqrt(static / top)
    if one_of(CALC_ID, v, ("flow", "speed")) == "flow":
        x = v["flow"] / q1
        ratio = math.sqrt((static + (top - static) * x * x) / top)
    else:
        ratio = v["speed"] / v["full_speed"]
        if ratio < least:
            raise scope_error(
                CALC_ID,
                f"below {least * v['full_speed']:.4g} rpm the pump does not reach the static head.",
                "Raise the speed or stop the pump.",
            )
        x = math.sqrt((top * ratio * ratio - static) / (top - static))
    if ratio > 1.0 + 1e-9:
        ctx.warn("above_full_speed", "The pump would run above its full speed; ask the maker about shaft and motor.")
    if 0.0 < ratio - least < 0.05 and static > 0.0:
        ctx.warn(
            "near_least_speed",
            "The speed is within 5 % of the one where the flow stops: small changes of speed or level move the flow a lot.",
        )
    head = static + (h1 - static) * x * x
    out = {
        "speed_needed": ratio * v["full_speed"],
        "flow_delivered": x * q1,
        "system_head": head,
        "speed_ratio": ratio,
        "least_speed": least * v["full_speed"],
        "hydraulic_power_ratio": x * head / h1,
    }
    if x <= 1.0:
        out["throttled_head"] = (top - static) * (1.0 - x * x)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable speed pump against a static head",
        version="1.0.0",
        summary="Speed that a pump needs for a reduced flow in a system with static head, or the flow at a given speed, with the speed below which nothing is delivered and the head that throttling would waste instead.",
        keywords=(
            "variable speed pump",
            "static head",
            "minimum speed",
            "VFD pump flow",
            "speed control of pumps",
            "变频泵",
            "静扬程",
            "最低转速",
            "变速调节",
            "水泵调速",
        ),
        inputs=(
            Param("static_head", "Static head of the system.", unit="m", symbol="H_s", hard_min=0.0),
            Param(
                "shutoff_head",
                "Head of the pump at zero flow and full speed.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_flow",
                "Flow of the operating point at full speed.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_head",
                "Head of the operating point at full speed.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("full_speed", "Full speed.", unit="rpm", symbol="N_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flow", "Wanted flow. Give this or the speed.", unit="m**3/h", symbol="Q", required=False, hard_min=0.0
            ),
            Param(
                "speed",
                "Speed. Give this or the flow.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_needed", "Speed for the flow.", "rpm", "N_2"),
            Output("flow_delivered", "Flow at the speed.", "m**3/h", "Q_2"),
            Output("system_head", "Head of pump and system at this flow.", "m", "H_2"),
            Output("speed_ratio", "Speed over full speed.", "1", "r_N"),
            Output("least_speed", "Speed below which the pump delivers nothing.", "rpm", "N_0"),
            Output("hydraulic_power_ratio", "Hydraulic power over that at full speed.", "1", "r_P"),
            Output(
                "throttled_head",
                "Head at full speed that a throttle valve would have to destroy at this flow.",
                "m",
                "H_v",
            ),
        ),
        formulas=(
            "H_sys = H_s + (H_1 − H_s)·(Q/Q_1)²",
            "H_pump = H_0·r_N² − (H_0 − H_1)·(Q/Q_1)²",
            "r_N = √([H_s + (H_0 − H_s)·(Q/Q_1)²]/H_0)",
            "N_0 = N_1·√(H_s/H_0)",
            "r_P = Q_2·H_2/(Q_1·H_1)",
            "H_v = (H_0 − H_s)·[1 − (Q_2/Q_1)²]",
        ),
        assumptions=(
            "Head of the pump and friction of the system change with the square of the flow.",
            "The similarity laws hold over the change of speed.",
        ),
        limitations=(
            "Efficiency falls a little at reduced speed and moves away from the best point when the static head is large. The power ratio leaves that out.",
            "A pump curve with a maximum at a flow above zero does not fit.",
        ),
        sources=(CURVE,),
        related=(
            "mechanical/P-341",
            "mechanical/P-339",
            "mechanical/Q-2004",
        ),
        formula=_formula,
    )
)
