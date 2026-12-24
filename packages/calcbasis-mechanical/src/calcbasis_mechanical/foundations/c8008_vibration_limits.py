"""mechanical/C-8008 — Vibration of a machine foundation against its limits: displacement, velocity and acceleration (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50040, positive
from ._machine import SCOPE, SPEED, angular

CALC_ID = "mechanical/C-8008"


def _formula(v, ctx):
    omega = angular(v["speed"])
    given = {n: v[n] for n in ("displacement", "velocity", "acceleration") if v[n] is not None}
    if not given:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give displacement, velocity or acceleration.",
            hint="One is enough. The others follow from the frequency.",
        )
    if "displacement" in given:
        base = given["displacement"] / 1e6
    elif "velocity" in given:
        base = given["velocity"] / 1e3 / omega
    else:
        base = given["acceleration"] / omega**2
    values = {
        "displacement_amplitude": given.get("displacement", base * 1e6),
        "velocity_amplitude": given.get("velocity", base * omega * 1e3),
        "acceleration_amplitude": given.get("acceleration", base * omega**2),
    }
    uses = {}
    for name in ("displacement", "velocity", "acceleration"):
        limit = v[f"{name}_limit"]
        if limit is not None:
            uses[f"{name}_use"] = 100.0 * values[f"{name}_amplitude"] / limit
    if not uses:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one limit.",
            hint="The limits come from GB 50868 (calculation G-8107) or from the maker of the machine.",
        )
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn("vibration_exceeded", f"The vibration reaches {top:.4g} % of its limit.")
    return {"utilization": top, **values, **uses, "frequency": v["speed"] / 60.0}


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of a machine foundation against its limits: displacement, velocity and acceleration (GB 50040)",
        version="1.0.0",
        summary="Displacement, velocity and acceleration of a machine foundation in a vibration of one frequency, and their comparison with the limits you give, to GB 50040-2020, 3.3.6.",
        keywords=(
            "machine foundation",
            "vibration limit",
            "vibration velocity",
            "vibration displacement",
            "acceleration",
            "amplitude",
            "动力机器基础",
            "容许振动",
            "振动位移",
            "振动速度",
            "振动加速度",
            "容许振动值",
            "振幅",
            "GB 50040",
            "GB 50868",
        ),
        inputs=(
            SPEED,
            positive("displacement", "Amplitude of the displacement, half of the full swing.", "um", "u", False),
            positive(
                "velocity",
                "Amplitude of the velocity. Give it with the displacement when several frequencies act.",
                "mm/s",
                "v",
                False,
            ),
            positive("acceleration", "Amplitude of the acceleration.", "m/s**2", "a", False),
            positive("displacement_limit", "Allowed displacement.", "um", "[u]", False),
            positive("velocity_limit", "Allowed velocity.", "mm/s", "[v]", False),
            positive("acceleration_limit", "Allowed acceleration.", "m/s**2", "[a]", False),
        ),
        outputs=(
            Output("utilization", "Largest value over its limit.", "percent", "η"),
            Output("displacement_amplitude", "Displacement.", "um", "u_m"),
            Output("velocity_amplitude", "Velocity.", "mm/s", "v_m"),
            Output("acceleration_amplitude", "Acceleration.", "m/s**2", "a_m"),
            Output("displacement_use", "Displacement over its limit.", "percent", "η_u"),
            Output("velocity_use", "Velocity over its limit.", "percent", "η_v"),
            Output("acceleration_use", "Acceleration over its limit.", "percent", "η_a"),
            Output("frequency", "Frequency of the vibration.", "Hz", "f"),
        ),
        formulas=(
            "ω = 2·π·n/60",
            "v = ω·u, a = ω²·u",
            "u ≤ [u], v ≤ [v], a ≤ [a]",
            "η = max(u/[u], v/[v], a/[a])",
        ),
        assumptions=(
            "A vibration of one frequency. Values that you give yourself are used as they are.",
            "Of two given values the displacement sets the ones that are missing, then the velocity.",
        ),
        limitations=(
            SCOPE,
            "The limits depend on the machine and stand in GB 50868 (3.3.8). They are not included here.",
            "Compare amplitudes with amplitudes. Some limits are effective values or full swings.",
        ),
        sources=(
            gb50040("3.3.6, 3.3.8", "Checks of displacement, velocity and acceleration, and where the limits stand."),
        ),
        related=(
            "mechanical/C-8101",
            "mechanical/C-8103",
            "mechanical/C-8104",
            "mechanical/G-8107",
        ),
        formula=_formula,
    )
)
