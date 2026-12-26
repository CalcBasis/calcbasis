"""mechanical/Z-9203 — speed of a loaded uphill belt that runs back."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RUN_BACK, G, bisect

CALC_ID = "mechanical/Z-9203"


def _formula(v, ctx):
    length, load, rub = v["length"], v["line_load"], v["friction"]
    if v["lift"] >= length:
        raise CalcError("invalid_value", f"{CALC_ID}: the lift must be below the length.", hint="Check both.")
    fall = G * load * (v["lift"] / length - rub)  # net pull per metre of loaded belt, N/m
    drag = G * rub * v["line_mass"] * length
    empty = 1000.0 * v["moving_mass"]
    full = empty + load * length
    first = fall * length - drag
    out = {"net_force": first / 1000.0, "first_acceleration": max(0.0, first / full), "greatest_speed": 0.0}
    if first <= 0.0:
        ctx.warn("stays_put", "Friction holds the loaded belt: it does not run back with this friction coefficient.")
        return out

    def half_square(x):  # v²/2 after the way x; pull and mass both fall in a straight line
        ratio = fall / load
        return ratio * x - (drag + ratio * empty) / load * -math.log1p(-load * x / full)

    top = length - drag / fall
    out["greatest_speed"] = math.sqrt(2.0 * max(0.0, half_square(top)))
    out["way_to_greatest"] = top
    out["discharged_mass"] = load * top / 1000.0
    out["end_speed"] = math.sqrt(2.0 * max(0.0, half_square(length)))
    if v["trip_speed"] is not None:
        if v["trip_speed"] >= out["greatest_speed"] * (1.0 - 1e-9):
            ctx.warn("never_trips", "The belt does not reach the trip speed.")
        else:
            aim = v["trip_speed"] ** 2 / 2.0
            way = bisect(lambda x: half_square(x) - aim, 0.0, top)
            out["trip_way"] = way
            # dt = dx/v; with x = way·s² the start from rest is smooth. Simpson's rule
            steps, total = 400, 0.0
            for k in range(steps + 1):
                s = k / steps
                if k == 0:
                    value = math.sqrt(2.0 * way * full / first)
                else:
                    value = 2.0 * way * s / math.sqrt(2.0 * half_square(way * s**2))
                total += value * (1.0 if k in (0, steps) else 4.0 if k % 2 else 2.0)
            out["trip_time"] = total / steps / 3.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed of a loaded uphill belt that runs back",
        version="1.0.0",
        summary="Speed that a loaded uphill belt reaches when drive and holdback fail and it runs back until its load has left at the tail, with the time to a given speed and the braking force that would hold it.",
        keywords=(
            "runaway conveyor",
            "run back",
            "rollback",
            "holdback failure",
            "backstop failure",
            "overspeed",
            "飞车",
            "倒转",
            "逆止器失效",
            "反转速度",
            "超速",
        ),
        inputs=(
            Param("length", "Length of the conveyor.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("lift", "Lift of the conveyor.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "line_load",
                "Material per length of belt.",
                unit="kg/m",
                symbol="q_G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moving_mass",
                "Mass at the belt of both strands, idlers, pulleys and drive, without material.",
                unit="t",
                symbol="m_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Artificial friction coefficient while running back; take a low value.",
                symbol="f",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "line_mass",
                "Mass per length of both belt strands and rotating idler parts, for the friction.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
            ),
            Param(
                "trip_speed",
                "Speed at which a brake or alarm should act.",
                unit="m/s",
                symbol="v_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("net_force", "Force that pulls the full belt back.", "kN", "F_0"),
            Output("first_acceleration", "Acceleration at the start.", "m/s**2", "a_0"),
            Output("greatest_speed", "Greatest speed.", "m/s", "v_max"),
            Output("way_to_greatest", "Way run back until then.", "m", "x_m"),
            Output("discharged_mass", "Material thrown off at the tail until then.", "t", "m_d"),
            Output("end_speed", "Speed when the last material leaves.", "m/s", "v_e"),
            Output("trip_time", "Time until the trip speed is reached.", "s", "t_t"),
            Output("trip_way", "Way until then.", "m", "x_t"),
        ),
        formulas=(
            "F_0 = g·[q_G·H − f·L·(q_B + q_G)]/1000, a_0 = F_0/(m_0 + q_G·L/1000)",
            "v²(x)/2 = ∫_0^x N(s)/m(s) ds",
            "N(x) = g·q_G·(L − x)·(H/L − f) − g·f·q_B·L, m(x) = 1000·m_0 + q_G·(L − x)",
            "x_m = L − f·q_B·L/(q_G·(H/L − f))",
        ),
        assumptions=(
            "The slope is even over the whole length, and the belt is evenly loaded; the length is measured along the belt.",
            "Material leaves at the tail at the speed of the belt and does not jam it.",
            "Nothing brakes: drive, brake and holdback have all failed.",
        ),
        limitations=(
            "In reality the material piles up at the tail and buries it, which stops the belt violently or tears it.",
            "For a belt with several slopes use the mean slope only as a first estimate.",
        ),
        sources=(RUN_BACK,),
        related=(
            "mechanical/Z-3107",
            "mechanical/Z-3106",
            "mechanical/Z-3101",
            "mechanical/Z-9201",
        ),
        formula=_formula,
    )
)
