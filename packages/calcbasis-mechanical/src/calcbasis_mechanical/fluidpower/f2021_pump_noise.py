"""mechanical/F-2021 — sound level of several pumps together."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-2021"

LEVELS = Source(
    title="CalcBasis derivation: sum of independent sound sources and spreading over a sphere",
    license_status="own_derivation",
    note="Sound energies add up, and the level falls with the square of the distance in the open.",
)


def _formula(v, ctx):
    rows = v["sources"]
    if (v["measured_distance"] is None) != (v["listener_distance"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: measured_distance and listener_distance belong together.",
            hint="Give both, or none to stay at the distance of the data sheet.",
        )
    top = max(row["sound_level"] for row in rows)
    # relative to the loudest source, so that no power of ten can overflow
    energy = sum(row["count"] * 10.0 ** ((row["sound_level"] - top) / 10.0) for row in rows)
    total = top + 10.0 * math.log10(energy)
    out = {
        "total_level": total,
        "loudest_source": top,
        "above_loudest": total - top,
        "loudest_share": 1.0 / energy,
    }
    if v["measured_distance"] is not None:
        out["level_at_listener"] = total - 20.0 * math.log10(v["listener_distance"] / v["measured_distance"])
    if v["allowed_level"] is not None:
        out["reduction_needed"] = max(0.0, out.get("level_at_listener", total) - v["allowed_level"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Noise of several hydraulic pumps: total sound level",
        version="1.0.0",
        summary=(
            "Sound pressure level of several pumps, motors and fans running together, the level at another "
            "distance in the open, and how many decibels are missing to an allowed level."
        ),
        keywords=(
            "pump noise",
            "sound pressure level sum",
            "add decibels",
            "noise of a power pack",
            "dB(A) several pumps",
            "噪声合成",
            "声压级叠加",
            "分贝相加",
            "泵站噪声",
            "多台泵噪声",
        ),
        inputs=(
            Param(
                "sources",
                "The machines, one row for each kind.",
                kind="table",
                fields=(
                    Param(
                        "sound_level",
                        "Sound pressure level of one machine in dB(A), all at the same distance.",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_max=160.0,
                    ),
                    Param("count", "How many of this kind run together.", symbol="N_i", hard_min=1.0, whole=True),
                ),
                min_rows=1,
                max_rows=30,
            ),
            positive("measured_distance", "Distance of the data sheet, often 1 m.", "m", "r_1", required=False),
            positive("listener_distance", "Distance of the listener.", "m", "r_2", required=False),
            Param(
                "allowed_level",
                "Level that must not be exceeded, in dB(A).",
                symbol="L_a",
                required=False,
                hard_min=0.0,
                hard_max=160.0,
            ),
        ),
        outputs=(
            Output("total_level", "Level of all machines together, dB(A).", "1", "L"),
            Output("level_at_listener", "Level at the listener in the open, dB(A).", "1", "L_2"),
            Output("reduction_needed", "Decibels to take away to reach the allowed level.", "1", "ΔL"),
            Output("above_loudest", "Total above the loudest single machine, in decibels.", "1", "ΔL_1"),
            Output("loudest_share", "Share of one loudest machine in the sound energy.", "1", "x_1"),
            Output("loudest_source", "Level of the loudest machine, dB(A).", "1", "L_m", intermediate=True),
        ),
        formulas=(
            "L = 10·lg Σ[N_i·10^(L_i/10)]",
            "ΔL_1 = L − L_m, x_1 = 10^((L_m − L)/10)",
            "L_2 = L − 20·lg(r_2/r_1)",
            "ΔL = max(0, L_2 − L_a), or with L where no distance is given",
        ),
        assumptions=(
            ("The machines are independent of each other and stand close together, seen from the listener."),
            ("The listener stands in the open: the sound spreads without walls."),
        ),
        limitations=(
            ("In a room the walls throw the sound back: the level falls much less with the distance."),
            ("Pipes, tank and frame radiate too: a pump on a stiff tank can be louder than on its test stand."),
        ),
        sources=(LEVELS,),
        related=(
            "mechanical/F-2011",
            "mechanical/F-2001",
            "mechanical/P-630",
        ),
        formula=_formula,
    )
)
