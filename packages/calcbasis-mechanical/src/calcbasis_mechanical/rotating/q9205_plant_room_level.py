"""mechanical/Q-9205 — sound level in a plant room and the absorption it needs."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROOM_SOUND, scope_error

CALC_ID = "mechanical/Q-9205"


DIRECTIVITY = {"sphere": 1.0, "floor": 2.0, "edge": 4.0, "corner": 8.0}
SPEED_OF_SOUND = 343.0  # m/s, air at 20 °C


def _formula(v, ctx):
    factor, power = DIRECTIVITY[v["position"]], v["power_level"]
    area = sum(row["area"] for row in v["surfaces"])
    absorbed = sum(row["area"] * row["absorption"] for row in v["surfaces"])
    mean = absorbed / area
    if mean > 0.98:
        raise scope_error(
            CALC_ID, "a room that absorbs everything has no reverberant sound.", "Use mechanical/Q-9204 outdoors."
        )
    room = absorbed / (1.0 - mean)
    direct = factor / (4.0 * math.pi * v["distance"] ** 2)
    out = {
        "level": power + 10.0 * math.log10(direct + 4.0 / room),
        "direct_level": power + 10.0 * math.log10(direct),
        "reverberant_level": power + 10.0 * math.log10(4.0 / room),
        "room_constant": room,
        "mean_absorption": mean,
        "critical_distance": math.sqrt(factor * room / (16.0 * math.pi)),
    }
    if v["volume"] is not None:
        out["reverberation_time"] = 24.0 * math.log(10.0) * v["volume"] / (SPEED_OF_SOUND * absorbed)
    if v["limit"] is not None:
        left = 10.0 ** ((v["limit"] - power) / 10.0) - direct
        if left <= 0.0:
            ctx.warn(
                "direct_sound",
                "The direct sound alone reaches the limit: absorption cannot help, so quieten or enclose the machine.",
            )
        else:
            out["needed_room_constant"] = 4.0 / left
            out["needed_absorption"] = 4.0 / left / (4.0 / left + area)
            if out["level"] > v["limit"]:
                ctx.warn("limit_exceeded", "The level is above the limit; the room needs more absorption.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sound level in a plant room and the absorption it needs",
        version="1.0.0",
        summary="Sound pressure level at a distance from a machine in a room from its sound power and the absorption of the surfaces, as direct plus reverberant sound, with the radius where both are equal, the reverberation time and the absorption that a limit asks for.",
        keywords=(
            "plant room noise",
            "room constant",
            "reverberant sound",
            "sound absorption",
            "reverberation time",
            "机房噪声",
            "房间常数",
            "混响声",
            "吸声量",
            "混响时间",
        ),
        inputs=(
            Param(
                "power_level",
                "Sound power level of the machine or of all machines together.",
                unit="dB",
                symbol="L_W",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "distance",
                "Distance from the acoustic middle of the machine.",
                unit="m",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "Where the machine stands: sphere free in the room, floor, edge between floor and wall, corner.",
                kind="choice",
                choices=("sphere", "floor", "edge", "corner"),
                required=False,
                default="floor",
                default_reason="machine on the floor",
            ),
            Param(
                "surfaces",
                "Surfaces of the room.",
                kind="table",
                fields=(
                    Param("area", "Area.", unit="m**2", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "absorption",
                        "Sound absorption coefficient.",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "volume",
                "Volume of the room, for the reverberation time.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit",
                "Level allowed at this distance.",
                unit="dB",
                symbol="L_z",
                required=False,
                hard_min=-20.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("level", "Sound pressure level at the distance.", "dB", "L_p"),
            Output("direct_level", "Level of the direct sound.", "dB", "L_d"),
            Output("reverberant_level", "Level of the reverberant sound.", "dB", "L_r"),
            Output("room_constant", "Room constant.", "m**2", "R"),
            Output("mean_absorption", "Mean absorption coefficient.", "1", "α_m"),
            Output("critical_distance", "Distance where direct and reverberant sound are equal.", "m", "r_c"),
            Output("reverberation_time", "Reverberation time by Sabine.", "s", "T_60"),
            Output("needed_room_constant", "Room constant that keeps the limit.", "m**2", "R_z"),
            Output(
                "needed_absorption",
                "Mean absorption coefficient that keeps the limit on the same surfaces.",
                "1",
                "α_z",
            ),
        ),
        formulas=(
            "L_p = L_W + 10·lg[D/(4·π·r²) + 4/R]",
            "α_m = Σ S·α/Σ S, R = Σ S·α/(1 − α_m)",
            "r_c = √[D·R/(16·π)], T_60 = 24·ln(10)·V/(c·Σ S·α)",
            "R_z = 4/{10^[(L_z − L_W)/10] − D/(4·π·r²)}, α_z = R_z/(R_z + Σ S)",
        ),
        assumptions=(
            "The reverberant sound is even in the whole room.",
            "The machine radiates evenly in all directions that its place leaves open.",
        ),
        limitations=(
            "Long, low or crowded rooms let the level fall further with the distance.",
            "Absorption depends on the frequency: work in octave bands when the result is close to the limit.",
            "Absorption by the air is left out, which matters above 2000 Hz in large halls.",
        ),
        sources=(ROOM_SOUND,),
        related=(
            "mechanical/Q-9204",
            "mechanical/Q-9201",
            "mechanical/Q-9202",
            "mechanical/Q-9203",
        ),
        formula=_formula,
    )
)
