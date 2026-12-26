"""mechanical/N-6101 — effective draft temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_DRAFT, NPTEL_JETS

CALC_ID = "mechanical/N-6101"


def _formula(v, ctx):
    difference, speed = v["local_temperature"] - v["room_temperature"], v["velocity"]
    part = 8.0 * (0.15 - speed)
    draft = difference + part
    good = -1.7 - 1e-9 <= draft <= 1.1 + 1e-9 and speed < 0.35
    out = {"draft_temperature": draft, "comfortable": 1 if good else 0, "velocity_part": part}
    highest = min(0.35, 0.15 + (difference + 1.7) / 8.0)
    if highest >= 0.0:
        out["highest_velocity"] = highest
    if draft < -1.7 - 1e-9:
        ctx.warn("too_cool", "The point feels too cool.")
    elif draft > 1.1 + 1e-9:
        ctx.warn("too_warm", "The point feels too warm.")
    if speed >= 0.35:
        ctx.warn("too_fast", "The air is faster than 0.35 m/s.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective draft temperature at a point in a room",
        version="1.0.0",
        summary=(
            "Effective draft temperature from the air temperature and velocity at a point and the mean "
            "temperature of the room, whether the point is comfortable, and the highest velocity that would still "
            "be so."
        ),
        keywords=(
            "effective draft temperature",
            "EDT",
            "draught",
            "air diffusion",
            "cold draft check",
            "ADPI",
            "有效吹风温度",
            "有效温度差",
            "吹风感",
            "冷风感",
            "EDT",
        ),
        inputs=(
            Param(
                "local_temperature",
                "Air temperature at the point.",
                unit="degC",
                symbol="t_x",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "room_temperature",
                "Mean air temperature of the occupied zone.",
                unit="degC",
                symbol="t_c",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param("velocity", "Air velocity at the point.", unit="m/s", symbol="v_x", hard_min=0.0, hard_max=5.0),
        ),
        outputs=(
            Output("draft_temperature", "Effective draft temperature.", "delta_degC", "θ"),
            Output("comfortable", "1 when the point is comfortable, otherwise 0.", "1", "c_x"),
            Output("velocity_part", "Part of the draft temperature that comes from the velocity.", "delta_degC", "θ_v"),
            Output("highest_velocity", "Highest velocity that is comfortable at this temperature.", "m/s", "v_m"),
        ),
        formulas=(
            "θ_v = −8.0·(v_x − 0.15), v in m/s",
            "θ = (t_x − t_c) + θ_v",
            "c_x = 1 if −1.7 ≤ θ ≤ 1.1 K and v_x < 0.35 m/s, otherwise 0",
            "v_m = 0.15 + (t_x − t_c + 1.7)/8.0, not above 0.35 m/s",
        ),
        assumptions=(
            "Sitting persons with light work in an office.",
            "A velocity of 0.15 m/s at the mean temperature of the room counts as neutral.",
        ),
        limitations=(
            (
                "For cooling. Radiation, clothing and turbulence are not included: see mechanical/N-1101 and "
                "mechanical/N-1106."
            ),
            (
                "Lecture 39 of NPTEL prints the factor 0.1276 for m/s. That is the factor per minute; with it the "
                "velocity would hardly count."
            ),
            "The mean temperature should itself be comfortable: the index judges only differences.",
        ),
        sources=(
            NIST_DRAFT,
            NPTEL_JETS,
        ),
        related=(
            "mechanical/N-6102",
            "mechanical/N-1101",
            "mechanical/N-1106",
        ),
        formula=_formula,
    )
)
