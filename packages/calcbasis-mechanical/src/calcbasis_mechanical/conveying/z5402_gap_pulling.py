"""mechanical/Z-5402 — gap between loads after a faster belt."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LOAD_BALANCE, SPACING, G, one_of, scope_error

CALC_ID = "mechanical/Z-5402"


def _formula(v, ctx):
    mean = (v["load_length"] + (v["load_length"] if v["next_length"] is None else v["next_length"])) / 2.0
    first, pitch = v["first_speed"], v["first_gap"] + mean
    if one_of(CALC_ID, v, ("second_speed", "wanted_gap")) == "second_speed":
        ratio = v["second_speed"] / first
        gap = ratio * pitch - mean
        if gap < -1e-9 * mean:
            raise scope_error(CALC_ID, "on the slower belt the loads would run into each other.", "Raise its speed.")
        gap = max(0.0, gap)
    else:
        gap = v["wanted_gap"]
        ratio = (gap + mean) / pitch
    out = {
        "speed": ratio * first,
        "speed_ratio": ratio,
        "gap": gap,
        "flow": 3.6e6 * first / pitch,
    }
    if v["friction"] is not None:
        step = abs(ratio - 1.0) * first
        out["slip_time"] = step / (v["friction"] * G)
        out["slip_distance"] = 1000.0 * step**2 / (2.0 * v["friction"] * G)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gap between loads after a faster belt",
        version="1.0.0",
        summary="Gap between two loads after they pass from one belt to a faster one, or the speed that gives a wanted gap, with the slip while the load changes speed.",
        keywords=(
            "gapping conveyor",
            "pull a gap",
            "speed ratio of two belts",
            "singulation",
            "metering belt",
            "拉开件距",
            "带速差",
            "分离输送机",
            "间距调整",
            "加速带",
        ),
        inputs=(
            Param(
                "load_length", "Length of the load ahead.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "next_length",
                "Length of the load behind; left out, the same as the load ahead.",
                unit="mm",
                symbol="l_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_gap",
                "Gap on the first belt.",
                unit="mm",
                symbol="s_1",
                required=False,
                default=0.0,
                default_reason="loads touch",
                hard_min=0.0,
            ),
            Param(
                "first_speed",
                "Speed of the first belt.",
                unit="m/s",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_speed",
                "Speed of the second belt. Give this or the wanted gap.",
                unit="m/s",
                symbol="v_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_gap",
                "Gap wanted on the second belt.",
                unit="mm",
                symbol="s_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction factor between load and belt, for the slip.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed", "Speed of the second belt.", "m/s", "v_b"),
            Output("speed_ratio", "Second speed over first speed.", "1", "i"),
            Output("gap", "Gap on the second belt.", "mm", "s_2"),
            Output("slip_time", "Time until the load moves with the second belt.", "s", "t_s"),
            Output("slip_distance", "Distance that the load slips on the belt.", "mm", "x_s"),
            Output("flow", "Loads per hour if all are alike.", "1/hour", "q"),
        ),
        formulas=(
            "s_2 = i·(s_1 + (l + l_2)/2) − (l + l_2)/2, i = v_b/v_1",
            "t_s = |v_b − v_1|/(μ·g), x_s = (v_b − v_1)²/(2·μ·g)",
            "q = 3600·v_1/(s_1 + (l + l_2)/2)",
        ),
        assumptions=(
            "A load changes speed when its centre passes from one belt to the other.",
            "All loads slip in the same way, so that the slip does not change the gap.",
        ),
        limitations=(
            "A load with its centre of gravity far from the middle changes over earlier or later, and the gap differs by this.",
            "Several small steps are gentler than one large one.",
        ),
        sources=(
            SPACING,
            LOAD_BALANCE,
        ),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5403",
            "mechanical/Z-5405",
        ),
        formula=_formula,
    )
)
