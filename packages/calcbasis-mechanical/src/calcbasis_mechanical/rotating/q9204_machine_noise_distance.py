"""mechanical/Q-9204 — noise of several machines at a distance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SOUND

CALC_ID = "mechanical/Q-9204"


DIRECTIVITY = {"sphere": 1.0, "free": 2.0, "edge": 4.0, "corner": 8.0}


def _formula(v, ctx):
    factor = DIRECTIVITY[v["spreading"]]
    levels = [
        row["power_level"]
        + 10.0 * math.log10(row["number"])
        + 10.0 * math.log10(factor / (4.0 * math.pi * row["distance"] ** 2))
        for row in v["machines"] or ()
    ]
    levels += [
        row["pressure_level"]
        + 10.0 * math.log10(row["number"])
        - 20.0 * math.log10(row["distance"] / row["reference_distance"])
        for row in v["measured_machines"] or ()
    ]
    if not levels:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give machines, measured_machines or both.",
            hint="Data sheets state a sound power level, or a sound pressure level at a distance such as 1 m.",
        )
    loudest = max(levels)
    total = sum(10.0 ** ((x - loudest) / 10.0) for x in levels)
    machines = loudest + 10.0 * math.log10(total)
    level = machines
    if v["background"] is not None:
        high = max(machines, v["background"])
        level = high + 10.0 * math.log10(sum(10.0 ** ((x - high) / 10.0) for x in (machines, v["background"])))
    out = {
        "level": level,
        "machines_level": machines,
        "loudest_level": loudest,
        "loudest_share": 1.0 / total,
    }
    if v["limit"] is not None:
        out["excess"] = level - v["limit"]
        if out["excess"] > 0.0:
            ctx.warn("limit_exceeded", f"The level is {out['excess']:.3g} dB above the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Noise of several machines at a distance",
        version="1.0.0",
        summary="Sound pressure level of several machines at a point, from their sound power or a level measured at a known distance, each with its own distance, with the background and the share of the loudest one.",
        keywords=(
            "noise of several machines",
            "sound level distance",
            "sound power level",
            "adding decibels",
            "pump station noise",
            "声级叠加",
            "距离衰减",
            "声功率级",
            "噪声叠加",
            "机房噪声",
        ),
        inputs=(
            Param(
                "machines",
                "Machines with a known sound power level, one row for each kind.",
                kind="table",
                fields=(
                    Param(
                        "power_level", "Sound power level of one machine.", unit="dB", hard_min=-20.0, hard_max=200.0
                    ),
                    Param("number", "Equal machines at the same distance.", hard_min=1.0, whole=True, hard_max=1000.0),
                    Param(
                        "distance",
                        "Distance from the machine to the point.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "measured_machines",
                "Machines with a sound pressure level that was measured or is stated for a distance, one row for each kind.",
                kind="table",
                fields=(
                    Param(
                        "pressure_level",
                        "Sound pressure level of one machine at the reference distance.",
                        unit="dB",
                        hard_min=-20.0,
                        hard_max=200.0,
                    ),
                    Param(
                        "reference_distance",
                        "Distance at which that level holds.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("number", "Equal machines at the same distance.", hard_min=1.0, whole=True, hard_max=1000.0),
                    Param(
                        "distance",
                        "Distance from the machine to the point.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "spreading",
                "Used with sound power levels. free: on the ground outdoors, over half a sphere. sphere: high above the ground. edge: in front of a wall. corner: in a corner of two walls.",
                kind="choice",
                choices=("free", "sphere", "edge", "corner"),
                required=False,
                default="free",
                default_reason="machine on the ground outdoors",
            ),
            Param(
                "background",
                "Level at the point without the machines.",
                unit="dB",
                symbol="L_b",
                required=False,
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "limit",
                "Level allowed at the point.",
                unit="dB",
                symbol="L_a",
                required=False,
                hard_min=-20.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("level", "Level at the point, with the background if it is given.", "dB", "L"),
            Output("machines_level", "Level of the machines alone.", "dB", "L_m"),
            Output("loudest_level", "Level of the loudest row.", "dB", "L_x"),
            Output("loudest_share", "Share of that row in the sound energy of the machines.", "1", "y_x"),
            Output("excess", "Level above the limit; negative when it is kept.", "dB", "ΔL"),
        ),
        formulas=(
            "power: L_i = L_W + 10·lg(n_i) + 10·lg(D/(4·π·r_i²)), D = 1, 2, 4 or 8",
            "pressure: L_i = L_ref + 10·lg(n_i) − 20·lg(r_i/r_ref)",
            "L_m = 10·lg Σ10^(L_i/10)",
            "L = 10·lg(10^(L_m/10) + 10^(L_b/10)), ΔL = L − L_a",
        ),
        assumptions=(
            "The machines are independent sources, so their intensities add.",
            "Each one is small against its distance and radiates evenly.",
            "Pressure level and intensity level are taken as equal, which holds within about 0.2 dB in ordinary air.",
        ),
        limitations=(
            "In a closed room reflections keep the level up and it stops falling with the distance.",
            "Barriers, soft ground and air absorption lower the level outdoors.",
            "A level measured closer than about twice the size of the machine gives too much at a distance.",
        ),
        sources=(SOUND,),
        related=(
            "mechanical/F-2021",
            "mechanical/P-920",
            "mechanical/P-630",
        ),
        formula=_formula,
    )
)
