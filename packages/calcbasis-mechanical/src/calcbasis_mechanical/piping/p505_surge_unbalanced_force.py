"""mechanical/P-505 — unbalanced force on a pipe leg while a surge wave passes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-505"

UNBALANCED_FORCE = Source(
    title="Unbalanced pressure force on a straight pipe leg between two changes of direction during a pressure "
    "transient, F = Δp·A, reduced when the wave front is longer than the leg",
    license_status="own_derivation",
    note="Force balance on the fluid in the leg: while a pressure wave front lies between the two elbows the "
    "pressures on them differ. For a front that rises linearly over a time t_r and so has a length a·t_r, the "
    "largest difference across a leg of length L is Δp·L/(a·t_r) when the leg is shorter than the front. The "
    "dynamic load factor of 2 for a suddenly applied load is the standard single-degree-of-freedom result.",
)


def _formula(v, ctx):
    area = math.pi / 4.0 * (v["inside_diameter"] * 1.0e-3) ** 2
    full = v["surge_pressure"] * 1.0e3 * area
    extras = v["leg_length"], v["wave_speed"], v["rise_time"]
    given = [x is not None for x in extras]
    out = {"full_force": full / 1.0e3, "flow_area": area * 1.0e6}
    fraction = 1.0
    if any(given):
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: leg_length, wave_speed and rise_time must be given together.",
                hint="Leave all three out for the full force Δp·A, or give all three to allow for the wave "
                "front being longer than the leg.",
            )
        leg, wave, rise = extras
        front = wave * rise
        out["wave_front_length"] = front
        if front > leg:
            fraction = leg / front
    out["force_fraction"] = fraction
    out["unbalanced_force"] = full * fraction / 1.0e3
    out["design_force"] = full * fraction * v["dynamic_load_factor"] / 1.0e3
    if fraction == 1.0:
        ctx.warn(
            "full_force_applies",
            "The whole pressure step acts across the leg: either no wave data were given or the wave front is "
            "shorter than the leg.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Unbalanced force on a pipe leg from a surge wave",
        version="1.0.0",
        summary=(
            "Axial force on a straight pipe leg between two elbows while a water hammer or slug pressure wave "
            "passes: pressure step times bore area, reduced when the wave front is longer than the leg, and "
            "multiplied by a dynamic load factor for support and restraint design."
        ),
        keywords=(
            "water hammer force",
            "unbalanced force",
            "surge load on supports",
            "dynamic load factor",
            "水锤力",
            "不平衡力",
            "管道冲击载荷",
        ),
        inputs=(
            Param(
                "surge_pressure",
                "Pressure step carried by the wave (mechanical/P-502 or P-503).",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DIAMETER,
            Param(
                "leg_length",
                "Length of the straight leg between the two changes of direction. Optional.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "wave_speed",
                "Pressure wave speed (mechanical/P-501). Optional; needed with leg_length.",
                unit="m/s",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "rise_time",
                "Time over which the pressure rises at a point: the effective valve closure time, or the pipe "
                "period if the closure is faster than that. Optional; needed with leg_length.",
                unit="s",
                symbol="t_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "dynamic_load_factor",
                "Factor applied to the force for the dynamic response of the piping.",
                symbol="DLF",
                default=2.0,
                default_reason="upper bound for a suddenly applied load on an undamped elastic system; a lower "
                "value needs a dynamic analysis",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("unbalanced_force", "Largest net axial force on the leg.", "kN", "F"),
            Output("design_force", "Unbalanced force times the dynamic load factor.", "kN", "F_d"),
            Output("full_force", "Pressure step times bore area.", "kN", intermediate=True),
            Output("force_fraction", "Share of the full force that acts on the leg.", "1", intermediate=True),
            Output("wave_front_length", "Length of the wave front, a·t_r.", "m", intermediate=True),
            Output("flow_area", "Bore area.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "A = pi/4*d^2",
            "F = dp*A*min(1, L/(a*t_r))",
            "F_d = DLF*F",
        ),
        assumptions=(
            "The pressure rises linearly with time at any point as the wave passes.",
            "The force acts along the leg, on the elbow the wave has already passed, until the front leaves the leg.",
            "Friction and fluid momentum change in the leg are neglected.",
        ),
        limitations=(
            "Every leg in the line sees its own force in turn; this gives one leg at a time, not the response "
            "of the system.",
            "Column separation and slug impact give higher, sharper loads than the surge pressure alone.",
            "The dynamic load factor is an envelope, not a dynamic analysis.",
        ),
        sources=(UNBALANCED_FORCE,),
        related=("mechanical/P-502", "mechanical/P-503", "mechanical/P-603"),
        formula=_formula,
    )
)
