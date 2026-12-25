"""mechanical/P-504 — valve closure time that keeps the surge within an allowable pressure rise."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from .p304_darcy_weisbach import DENSITY
from .p502_joukowsky_surge import JOUKOWSKY
from .p503_slow_closure_surge import (
    LENGTH,
    SLOW_CLOSURE,
    STATIC_HEAD,
    VELOCITY,
    WAVE_SPEED,
    allievi_head_rise,
)

CALC_ID = "mechanical/P-504"
G = 9.80665


def _formula(v, ctx):
    rho, wave, length, velocity = v["density"], v["wave_speed"], v["length"], v["velocity"]
    allow = v["allowable_surge_pressure"] * 1.0e3
    period = 2.0 * length / wave
    joukowsky = rho * wave * velocity
    out = {"pipe_period": period, "joukowsky_surge_pressure": joukowsky / 1.0e3, "surge_ratio": allow / joukowsky}
    if allow >= joukowsky:
        out["closure_time_michaud"] = 0.0
        ctx.warn(
            "any_closure_time",
            "The allowable rise is at least the Joukowsky pressure for instant closure, so the surge stays "
            "within it for any closure time (column separation aside).",
        )
        return out
    michaud = 2.0 * length * rho * velocity / allow
    out["closure_time_michaud"] = michaud
    head = v["static_head"]
    if head is not None:
        target = allow / (rho * G)

        def rise(time: float) -> float:
            return allievi_head_rise(length, wave, velocity, head, time)

        low, high = period, max(michaud, period) * 2.0
        while rise(high) > target:
            high *= 2.0
        if rise(low) > target:
            for _ in range(80):
                mid = 0.5 * (low + high)
                if rise(mid) > target:
                    low = mid
                else:
                    high = mid
            out["closure_time_allievi"] = high
        else:
            out["closure_time_allievi"] = period
    ctx.warn(
        "effective_closure_time",
        "The result is an effective closure time with the valve area closing uniformly. The stroke time of a "
        "real valve must be several times longer, because most of the flow is cut in the last part of the "
        "stroke; confirm with the valve characteristic or a transient analysis.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve closure time to limit surge pressure",
        version="1.1.1",
        summary=(
            "Minimum effective valve closure time that keeps the water hammer pressure rise within an allowable "
            "value, by inverting the Michaud formula and, with the static head, the Allievi result for uniform closure. "
            "Also gives the pipe period and the Joukowsky pressure for instant closure."
        ),
        keywords=(
            "valve closure time",
            "limit water hammer",
            "minimum closure time",
            "surge control",
            "关阀时间",
            "限制水锤",
            "最小关阀时间",
        ),
        inputs=(
            DENSITY,
            WAVE_SPEED,
            LENGTH,
            VELOCITY,
            Param(
                "allowable_surge_pressure",
                "Allowable pressure rise above the operating pressure at the valve.",
                unit="kPa",
                symbol="Δp_allow",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                STATIC_HEAD.name,
                STATIC_HEAD.description + " Optional; gives the Allievi closure time.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "closure_time_michaud",
                "Closure time by the Michaud formula; 0 when the allowable rise is at least the Joukowsky pressure, "
                "so that any closure time will do.",
                "s",
                "t_c",
            ),
            Output("closure_time_allievi", "Closure time by the Allievi result, when static head is given.", "s"),
            Output("pipe_period", "Time for the wave to reach the reflection point and return, 2L/a.", "s", "T_r"),
            Output("joukowsky_surge_pressure", "Pressure rise for instant closure.", "kPa", intermediate=True),
            Output("surge_ratio", "Allowable rise over the Joukowsky pressure.", "1", intermediate=True),
        ),
        formulas=(
            "T_r = 2*L/a; dp_J = rho*a*v_0",
            "t_c = 2*L*rho*v_0/dp_allow (Michaud)",
            "Allievi: smallest t_c >= T_r for which the head rise of mechanical/P-503 does not exceed dp_allow/(rho*g)",
        ),
        assumptions=(
            "Single uniform pipe from a constant-head source to the valve, frictionless.",
            "The valve opening closes linearly over the closure time.",
            "The Allievi time is found by bisection on the head rise of mechanical/P-503 and is not allowed below "
            "the pipe period.",
        ),
        limitations=(
            "The stroke time of a real valve must be longer than the effective closure time found here.",
            "The Allievi time holds only for uniform closure of the valve area. It is usually shorter than the "
            "Michaud time, but can be longer when the Joukowsky head is several times the static head.",
            "Not a substitute for a transient analysis of long or branched systems.",
        ),
        sources=(SLOW_CLOSURE, JOUKOWSKY),
        related=("mechanical/P-501", "mechanical/P-502", "mechanical/P-503"),
        formula=_formula,
    )
)
