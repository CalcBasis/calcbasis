"""mechanical/P-503 — pressure rise for valve closure slower than the pipe period."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY

CALC_ID = "mechanical/P-503"
G = 9.80665
_STARTS = 400  # starting instants followed within the first pipe period

SLOW_CLOSURE = Source(
    title="Slow-closure water hammer estimates: rigid-column inertia, the Michaud formula, and Allievi's "
    "interlocked equations for uniform gate closure",
    license_status="public_domain",
    note="Classical results (Michaud 1878; Allievi 1902-1913) found in hydraulic transient texts. Allievi's "
    "interlocked equations for a valve whose opening closes linearly and whose flow varies with the square root "
    "of head were re-derived here from the characteristic equations and are followed step by step, which is "
    "exact for a frictionless pipe. The original papers were not read.",
)

WAVE_SPEED = Param(
    "wave_speed",
    "Pressure wave speed in the pipe (mechanical/P-501). No default.",
    unit="m/s",
    symbol="a",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=1600.0,
    range_reason="the wave speed cannot exceed the speed of sound in the liquid, about 1480 m/s for water.",
)
LENGTH = Param(
    "length",
    "Length of pipe from the valve to the nearest reservoir, tank or other point of constant pressure.",
    unit="m",
    symbol="L",
    hard_min=0.0,
    hard_min_exclusive=True,
)
VELOCITY = Param(
    "velocity",
    "Liquid velocity before the valve starts to close.",
    unit="m/s",
    symbol="v_0",
    hard_min=0.0,
    hard_min_exclusive=True,
)
STATIC_HEAD = Param(
    "static_head",
    "Head across the valve before closure: upstream head at the valve minus downstream head, as height of the "
    "liquid. For a valve discharging to atmosphere it is the gauge pressure head at the valve.",
    unit="m",
    symbol="H_0",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def allievi_head_rise(length: float, wave: float, velocity: float, head: float, time: float) -> float:
    """Largest head rise (m) at the valve for uniform gate closure in time >= 2L/a.

    Allievi's interlocked equations tie the head at the valve at time t to the head one pipe period earlier:
    z_t² + z_(t-T)² − 2 = 2·r·(τ_(t-T)·z_(t-T) − τ_t·z_t), with z² = H/H_0 and τ the relative opening. They are
    followed from every starting instant within the first period until one period after the valve has shut,
    and the largest head is returned. This is exact for a frictionless pipe.
    """
    period = 2.0 * length / wave
    if time > 5000.0 * period:
        raise CalcError(
            "out_of_scope",
            f"The closure takes more than 5000 pipe periods (2L/a = {period:.3g} s).",
            hint="So slow a closure gives no water hammer worth the name; the rigid column rise 2·L·ρ·v/t is enough.",
        )
    rho_a = wave * velocity / (2.0 * G * head)
    best = 0.0
    for j in range(1, _STARTS + 1):
        t = period * j / _STARTS
        zeta_prev, tau_prev = 1.0, 1.0
        while t <= time + period * (1.0 + 1e-12):
            tau = max(0.0, 1.0 - t / time)
            rhs = 2.0 - zeta_prev**2 + 2.0 * rho_a * tau_prev * zeta_prev
            zeta = -rho_a * tau + math.sqrt((rho_a * tau) ** 2 + max(rhs, 0.0))
            best = max(best, head * (zeta**2 - 1.0))
            zeta_prev, tau_prev = zeta, tau
            t += period
    return best


def _formula(v, ctx):
    rho, wave, length = v["density"], v["wave_speed"], v["length"]
    velocity, time = v["velocity"], v["closure_time"]
    period = 2.0 * length / wave
    joukowsky = wave * velocity / G
    if time <= period:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the closure time ({time:g} s) is not longer than the "
            f"pipe period 2L/a ({period:.3g} s), so the closure is rapid and the full Joukowsky pressure "
            "develops. No result is returned.",
            hint="Use mechanical/P-502 for rapid closure.",
        )
    rigid = length * velocity / (G * time)
    michaud = 2.0 * rigid
    out = {
        "michaud_surge_head": michaud,
        "michaud_surge_pressure": rho * G * michaud / 1.0e3,
        "rigid_column_surge_head": rigid,
        "joukowsky_surge_pressure": rho * G * joukowsky / 1.0e3,
        "pipe_period": period,
        "closure_time_ratio": time / period,
    }
    head = v["static_head"]
    if head is not None:
        allievi = allievi_head_rise(length, wave, velocity, head, time)
        out["allievi_surge_head"] = allievi
        out["allievi_surge_pressure"] = rho * G * allievi / 1.0e3
        out["allievi_parameter"] = wave * velocity / (2.0 * G * head)
    ctx.warn(
        "effective_closure_time",
        "These estimates assume the valve area closes uniformly over the whole closure time. Most valves cut "
        "the flow only in the last part of the stroke; use the effective closure time (often 10 to 30 % of the "
        "stroke time for gate, ball and butterfly valves in long lines), or run a transient analysis.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surge pressure for slow valve closure (Michaud, Allievi)",
        version="1.1.1",
        summary=(
            "Water hammer pressure rise when a valve closes more slowly than the pipe period 2L/a: the Michaud "
            "formula 2·L·v/(g·t), the rigid-column value, and with the static head the Allievi result for "
            "uniform gate closure. Compares them with the Joukowsky pressure for instant closure."
        ),
        keywords=(
            "slow valve closure",
            "Michaud formula",
            "Allievi",
            "water hammer closure time",
            "surge pressure slow closure",
            "缓慢关阀",
            "间接水击",
            "关阀升压",
        ),
        inputs=(
            DENSITY,
            WAVE_SPEED,
            LENGTH,
            VELOCITY,
            Param(
                "closure_time",
                "Effective closure time of the valve; must exceed the pipe period 2L/a.",
                unit="s",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                STATIC_HEAD.name,
                STATIC_HEAD.description + " Optional; gives the Allievi result.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("michaud_surge_pressure", "Pressure rise by the Michaud formula.", "kPa", "Δp"),
            Output("michaud_surge_head", "The same as head of the liquid.", "m", "ΔH"),
            Output(
                "allievi_surge_pressure", "Pressure rise for uniform gate closure, when static head is given.", "kPa"
            ),
            Output("allievi_surge_head", "The same as head of the liquid.", "m"),
            Output(
                "rigid_column_surge_head",
                "Inertia head L·v/(g·t) for a linear fall of velocity.",
                "m",
                intermediate=True,
            ),
            Output(
                "joukowsky_surge_pressure",
                "Pressure rise for instant closure, for comparison.",
                "kPa",
                intermediate=True,
            ),
            Output("pipe_period", "Time for the wave to reach the reflection point and return, 2L/a.", "s", "T_r"),
            Output("closure_time_ratio", "Closure time over pipe period.", "1", intermediate=True),
            Output("allievi_parameter", "Allievi pipeline parameter a·v/(2·g·H).", "1", intermediate=True),
        ),
        formulas=(
            "T_r = 2*L/a",
            "dH_Michaud = 2*L*v_0/(g*t_c)",
            "Allievi: z(t)^2 + z(t-T_r)^2 - 2 = 2*r*(tau(t-T_r)*z(t-T_r) - tau(t)*z(t)), r = a*v_0/(2*g*H_0), tau(t) = 1 - t/t_c (0 after closure)",
            "dH_Allievi = H_0*(max z^2 - 1), followed from the start of closure until one period after it ends",
        ),
        assumptions=(
            "Single uniform pipe from a constant-head source to the valve, frictionless.",
            "The valve opening closes linearly in time and its flow varies with the square root of the head across it.",
            "The Allievi value is the largest head at the valve during the closure and the period after it; it "
            "never exceeds the Joukowsky head.",
        ),
        limitations=(
            "Estimates only: no friction, branches, changes of section, pump trips, air or column separation.",
            "Real valve characteristics make the effective closure time much shorter than the stroke time.",
            "Not for closure within the pipe period (use mechanical/P-502).",
        ),
        sources=(SLOW_CLOSURE,),
        related=("mechanical/P-501", "mechanical/P-502", "mechanical/P-504", "mechanical/P-505"),
        formula=_formula,
    )
)
