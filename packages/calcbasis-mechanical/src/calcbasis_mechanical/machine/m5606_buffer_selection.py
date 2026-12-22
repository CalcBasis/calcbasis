"""mechanical/M-5606 — energy, force and stroke of a buffer or shock absorber."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._isolation import ENERGY, GRAVITY

CALC_ID = "mechanical/M-5606"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "speed", "drop_height")
    aim = exactly_one(CALC_ID, v, "stroke", "allowable_deceleration")
    mass, count, share = v["mass"], v["buffers"], v["efficiency"]
    push = v["drive_force"] + mass * GRAVITY * math.sin(math.radians(v["incline"]))
    if given == "speed":
        speed = v["speed"]
    else:
        speed = math.sqrt(2.0 * GRAVITY * v["drop_height"] / 1000.0)
    kinetic = mass * speed**2 / 2.0
    if aim == "stroke":
        stroke = v["stroke"] / 1000.0
    else:
        margin = share * (mass * v["allowable_deceleration"] + push) - push
        if margin <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: this buffer cannot stop the load with so small a deceleration.",
                hint="Allow a larger deceleration, use a buffer with a higher efficiency or lower the driving force.",
            )
        stroke = kinetic / margin
    work = push * stroke
    energy = kinetic + work
    if energy <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the load stops before the buffer is used up.",
            hint="The force against the motion is so large that the buffer has no work to do. Check the sign of drive_force.",
        )
    force = energy / (share * stroke)
    out = {
        "impact_speed": speed,
        "kinetic_energy": kinetic,
        "drive_energy": work,
        "energy_per_stroke": energy / count,
        "peak_force": force / count,
        "peak_deceleration": (force - push) / mass,
        "stroke_used": stroke * 1000.0,
        "effective_mass": 2.0 * energy / speed**2 / count,
        "energy_per_hour": energy / count * v["strokes_per_hour"] / 1000.0,
    }
    ratios = []
    for limit, value in (
        ("allowable_energy", out["energy_per_stroke"]),
        ("allowable_hourly_energy", out["energy_per_hour"]),
        ("allowable_force", out["peak_force"]),
    ):
        if v[limit] is not None:
            ratios.append(value / v[limit])
    if ratios:
        out["utilization"] = max(ratios)
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("buffer_too_small", "Energy, heat or force is above the limit of the buffer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buffer and shock absorber: energy, force and stroke",
        version="1.0.0",
        summary="Energy that a buffer or shock absorber has to take from a moving or falling load, the largest force and "
        "deceleration, or the stroke for an allowed deceleration.",
        keywords=(
            "shock absorber selection",
            "buffer",
            "bumper",
            "end stop",
            "energy per stroke",
            "effective mass",
            "deceleration force",
            "缓冲器选型",
            "缓冲器",
            "吸收能量",
            "液压缓冲器",
            "橡胶缓冲器",
        ),
        inputs=(
            positive("mass", "Mass of the moving load.", "kg", "m"),
            positive("speed", "Speed at the buffer. Give either speed or drop height.", "m/s", "v", required=False),
            positive("drop_height", "Free fall down to the buffer.", "mm", "h", required=False),
            Param(
                "drive_force",
                "Force of the drive along the motion while the buffer works. Negative for friction or a brake.",
                unit="N",
                symbol="F_D",
                default=0.0,
                default_reason="the drive is off",
            ),
            Param(
                "incline",
                "Slope of the path: 90° for a falling load, negative for a rising one.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="level path",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            positive("stroke", "Stroke of the buffer that is used.", "mm", "s", required=False),
            positive(
                "allowable_deceleration",
                "Largest deceleration of the load, in place of the stroke.",
                "m/s**2",
                "a_zul",
                required=False,
            ),
            Param(
                "efficiency",
                "Share of the force–stroke rectangle that the buffer fills: 1 for constant force, 0.5 for a linear spring.",
                symbol="η",
                default=0.5,
                default_reason="linear spring, on the safe side for hydraulic buffers",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "buffers",
                "Buffers that share the load.",
                symbol="z",
                whole=True,
                default=1,
                default_reason="one buffer",
                hard_min=1,
            ),
            Param(
                "strokes_per_hour",
                "Strokes per hour.",
                unit="1/h",
                symbol="c",
                default=0.0,
                default_reason="rare impact, heat not looked at",
                hard_min=0.0,
            ),
            positive("allowable_energy", "Energy per stroke that the buffer stands.", "J", "W_1", required=False),
            positive("allowable_hourly_energy", "Energy per hour that the buffer stands.", "kJ", "W_2", required=False),
            positive("allowable_force", "Force that buffer or frame stands.", "N", "F_zul", required=False),
        ),
        outputs=(
            Output("energy_per_stroke", "Energy per stroke and buffer.", "J", "W"),
            Output("peak_force", "Largest force of one buffer.", "N", "F_max"),
            Output("peak_deceleration", "Largest deceleration of the load.", "m/s**2", "a_max"),
            Output("stroke_used", "Stroke of the buffer.", "mm", "s_u"),
            Output("impact_speed", "Speed at the buffer.", "m/s", "v_i"),
            Output("kinetic_energy", "Kinetic energy of the load.", "J", "W_k"),
            Output("drive_energy", "Work of drive and weight during the stroke.", "J", "W_D"),
            Output("effective_mass", "Mass that would bring the same energy without a drive.", "kg", "m_e"),
            Output("energy_per_hour", "Energy per hour and buffer.", "kJ", "W_h"),
            Output("utilization", "Largest ratio of energy, heat or force to its limit.", "1", "u"),
        ),
        formulas=(
            "v_i = v or √(2·g·h), W_k = m·v_i²/2",
            "F_P = F_D + m·g·sin β, W_D = F_P·s_u, W = (W_k + W_D)/z",
            "F_max = W/(η·s_u), a_max = (z·F_max − F_P)/m",
            "allowed deceleration: s_u = W_k/(η·(m·a_zul + F_P) − F_P)",
            "m_e = 2·W/v_i², W_h = c·W",
        ),
        assumptions=(
            "Load and frame are rigid and the load hits the buffer squarely.",
            "All buffers share the energy evenly.",
        ),
        limitations=(
            "The efficiency of rubber and hydraulic buffers changes with speed and mass. Take it from the maker.",
            "For turning loads use J/R² as the mass, with R the radius of the buffer about the axis.",
        ),
        sources=(ENERGY,),
        related=("mechanical/M-5604", "mechanical/M-5109", "mechanical/M-7304"),
        formula=_formula,
    )
)
