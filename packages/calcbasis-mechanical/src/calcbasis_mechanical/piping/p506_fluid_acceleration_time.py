"""mechanical/P-506 — time to establish flow and inertia head of a liquid column (rigid water column theory)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-506"
G = 9.80665

RIGID_COLUMN = Source(
    title="Rigid water column theory: establishment of flow in a pipe",
    license_status="public_domain",
    note="Newton's second law for an incompressible liquid column in a rigid pipe of constant bore, with "
    "losses proportional to v²: (L/g)·dv/dt = H·(1 − v²/v_f²). The solution from rest is "
    "v = v_f·tanh(g·H·t/(L·v_f)), so the time to reach a fraction φ of the final velocity is "
    "t = (L·v_f/(2·g·H))·ln((1+φ)/(1−φ)). A classical result found in fluid mechanics texts (for example "
    "Streeter and Wylie, Fluid Mechanics, 'establishment of flow'); derived here, the texts were not consulted.",
)


def _formula(v, ctx):
    length = v["length"]
    out = {}
    head, vf = v["driving_head"], v["final_velocity"]
    if (head is None) != (vf is None):
        raise CalcError(
            "missing_input",
            "The driving head and the final velocity are needed together.",
            hint="Give both driving_head and final_velocity, or neither and only velocity_change with change_time.",
        )
    dv, dt = v["velocity_change"], v["change_time"]
    if (dv is None) != (dt is None):
        raise CalcError(
            "missing_input",
            "The velocity change and the time over which it happens are needed together.",
            hint="Give both velocity_change and change_time.",
        )
    if head is None and dv is None:
        raise CalcError(
            "missing_input",
            "Nothing to calculate.",
            hint="Give driving_head and final_velocity for the start-up time, or velocity_change and "
            "change_time for the inertia head.",
        )
    if head is not None:
        phi = v["velocity_fraction"]
        tau = length * vf / (G * head)
        out.update(
            time_constant=tau,
            establishment_time=0.5 * tau * math.log((1.0 + phi) / (1.0 - phi)),
            initial_acceleration=G * head / length,
        )
    if dv is not None:
        inertia = length * dv / (G * dt)
        out["inertia_head"] = inertia
        if v["wave_speed"] is not None:
            period = 2.0 * length / v["wave_speed"]
            out["wave_period"] = period
            if dt < 10.0 * period:
                ctx.warn(
                    "elastic_effects",
                    f"The change takes less than ten wave reflection times (2L/a = {period:.2f} s). The rigid "
                    "column result is then unreliable; use mechanical/P-503 or P-502.",
                )
        else:
            ctx.warn(
                "check_wave_time",
                "Rigid column theory holds only when the change is slow compared with the wave reflection time "
                "2L/a. Give the wave speed to have this checked.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid column acceleration time and inertia head",
        version="1.0.0",
        summary=(
            "Rigid water column theory for slow changes of flow in a pipe: the time for the flow to establish "
            "after a valve opens under a constant head, t = (L·v_f/(2·g·H))·ln((1+φ)/(1−φ)), and the head needed "
            "to change the velocity of the liquid column at a given rate, h_i = L·Δv/(g·Δt)."
        ),
        keywords=(
            "rigid water column",
            "flow establishment time",
            "inertia head",
            "time to accelerate liquid in pipe",
            "pipeline start-up time",
            "刚性水柱",
            "惯性水头",
            "流动建立时间",
        ),
        inputs=(
            Param(
                "length",
                "Length of the liquid column: pipe of constant bore between two points of fixed head.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "driving_head",
                "Constant head difference that drives the flow, the same head that the losses use up at the "
                "final velocity.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_velocity",
                "Steady velocity reached under the driving head (from mechanical/P-305 or P-320).",
                unit="m/s",
                symbol="v_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity_fraction",
                "Fraction of the final velocity taken as flow established. The final velocity itself is only "
                "approached, never reached.",
                symbol="φ",
                default=0.99,
                default_reason="99 % of the final velocity is the usual definition of established flow",
                hard_min=0.5,
                hard_max=0.999,
            ),
            Param(
                "velocity_change",
                "Change of velocity for the inertia head.",
                unit="m/s",
                symbol="Δv",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "change_time",
                "Time over which the velocity changes at a steady rate.",
                unit="s",
                symbol="Δt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wave_speed",
                "Pressure wave speed (mechanical/P-501), used only to check that the change is slow enough "
                "for rigid column theory.",
                unit="m/s",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("establishment_time", "Time to reach the chosen fraction of the final velocity.", "s", "t_e"),
            Output("time_constant", "L·v_f/(g·H).", "s", "τ"),
            Output("initial_acceleration", "Acceleration of the column at the start.", "m/s**2", "a_0"),
            Output("inertia_head", "Head needed to change the velocity at the given rate.", "m", "h_i"),
            Output("wave_period", "Wave reflection time 2L/a.", "s", "T_r", intermediate=True),
        ),
        formulas=(
            "(L/g)·dv/dt = H·(1 − v²/v_f²)",
            "v = v_f·tanh(t/τ), τ = L·v_f/(g·H)",
            "t_e = (τ/2)·ln((1+φ)/(1−φ))",
            "a_0 = g·H/L",
            "h_i = L·Δv/(g·Δt)",
        ),
        assumptions=(
            "Incompressible liquid and rigid pipe: the whole column moves as one body.",
            "Constant bore; for a pipe of several bores replace L by Σ(L_i·A_ref/A_i) with v on A_ref.",
            "Losses are proportional to v² and the driving head stays constant.",
        ),
        limitations=(
            "Valid only for changes slow compared with the wave reflection time 2L/a; faster changes are "
            "water hammer (mechanical/P-502, P-503).",
            "A pump start is not a constant head: the pump curve and its run-up time change the result.",
            "Column separation and entrained gas are not covered.",
        ),
        sources=(RIGID_COLUMN,),
        related=("mechanical/P-503", "mechanical/P-502", "mechanical/P-345"),
        formula=_formula,
    )
)
