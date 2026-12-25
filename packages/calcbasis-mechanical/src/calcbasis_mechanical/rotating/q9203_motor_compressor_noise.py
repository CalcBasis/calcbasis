"""mechanical/Q-9203 — noise of electric motors and air compressors at 1 m."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HORSEPOWER, NOISE_MANUAL, octave_levels, scope_error

CALC_ID = "mechanical/Q-9203"


# constants up to and above 50 hp, A-weighting, octave band corrections
MOTORS = {
    "enclosed": (15.0, 27.0, 1.0, (14.0, 14.0, 11.0, 9.0, 6.0, 6.0, 7.0, 12.0, 20.0)),
    "open": (10.0, 22.0, 4.0, (9.0, 9.0, 7.0, 7.0, 6.0, 9.0, 12.0, 18.0, 27.0)),
}
# largest power in hp, A-weighted level, octave band levels
COMPRESSORS = (
    (2.0, 91.0, (82.0, 81.0, 81.0, 80.0, 83.0, 86.0, 86.0, 84.0, 81.0)),
    (9.0, 94.0, (87.0, 84.0, 84.0, 83.0, 86.0, 89.0, 89.0, 87.0, 84.0)),
    (75.0, 97.0, (92.0, 87.0, 87.0, 86.0, 89.0, 92.0, 92.0, 90.0, 87.0)),
)


def _formula(v, ctx):
    power = v["power"] / HORSEPOWER
    if power < 0.98:
        ctx.warn("small_machine", "The figures begin at 1 hp; below they are only a guess.")
    if v["machine"] == "compressor":
        row = next((r for r in COMPRESSORS if power <= r[0] * 1.01), None)
        if row is None:
            raise scope_error(
                CALC_ID, "the table ends at air compressors of 75 hp (56 kW).", "Ask the maker for the level."
            )
        overall = 10.0 * math.log10(sum(10.0 ** (x / 10.0) for x in row[2]))
        return {
            "overall_level": overall,
            "weighted_level": row[1],
            **octave_levels(0.0, [-x for x in row[2]]),
        }
    if v["speed"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a motor needs the speed.", hint="Give speed in rpm.")
    if v["machine"] == "enclosed" and power >= 1000.0:
        raise scope_error(
            CALC_ID, "the figures do not hold for fan cooled motors of 1000 hp or more.", "Ask the maker."
        )
    small, large, weighted, corrections = MOTORS[v["machine"]]
    if power > 400.0:
        ctx.warn("above_400_hp", "Above 400 hp the level of a motor of 400 hp is taken, as the manual says.")
    size = math.log10(min(power, 400.0))
    overall = (small + 17.0 * size if power <= 50.0 else large + 10.0 * size) + 15.0 * math.log10(v["speed"])
    return {
        "overall_level": overall,
        "weighted_level": overall - weighted,
        **octave_levels(overall, corrections),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Noise of electric motors and air compressors at 1 m",
        version="1.0.0",
        summary="Sound pressure level at 0.9 m from a fan cooled or drip proof electric motor or a small air compressor, overall, A-weighted and in octave bands, from power and speed by the figures of UFC 3-450-01.",
        keywords=(
            "motor noise",
            "air compressor noise",
            "TEFC motor sound level",
            "dBA motor",
            "电机噪声",
            "空压机噪声",
            "电动机声压级",
            "倍频带",
        ),
        inputs=(
            Param(
                "machine",
                "enclosed for totally enclosed fan cooled motors, open for drip proof motors, compressor for air compressors.",
                kind="choice",
                choices=("enclosed", "open", "compressor"),
            ),
            Param(
                "power",
                "Rated power of the motor.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3000.0,
            ),
            Param(
                "speed",
                "Speed of the motor, not needed for a compressor.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=450.0,
                hard_max=3600.0,
            ),
        ),
        outputs=(
            Output("overall_level", "Overall sound pressure level at 0.9 m.", "dB", "L_p"),
            Output("weighted_level", "A-weighted level at 0.9 m, in dB(A).", "dB", "L_pA"),
            Output("level_31", "Level in the octave band of 31.5 Hz.", "dB", "L_31"),
            Output("level_63", "Level in the octave band of 63 Hz.", "dB", "L_63"),
            Output("level_125", "Level in the octave band of 125 Hz.", "dB", "L_125"),
            Output("level_250", "Level in the octave band of 250 Hz.", "dB", "L_250"),
            Output("level_500", "Level in the octave band of 500 Hz.", "dB", "L_500"),
            Output("level_1000", "Level in the octave band of 1000 Hz.", "dB", "L_1000"),
            Output("level_2000", "Level in the octave band of 2000 Hz.", "dB", "L_2000"),
            Output("level_4000", "Level in the octave band of 4000 Hz.", "dB", "L_4000"),
            Output("level_8000", "Level in the octave band of 8000 Hz.", "dB", "L_8000"),
        ),
        formulas=(
            "enclosed: L_p = 15 + 17·lg(P_hp) + 15·lg(N) up to 50 hp, 27 + 10·lg(P_hp) + 15·lg(N) above",
            "open: L_p = 10 + 17·lg(P_hp) + 15·lg(N) up to 50 hp, 22 + 10·lg(P_hp) + 15·lg(N) above",
            "P_hp = P/0.7457 kW, at most 400",
        ),
        assumptions=(
            "The levels hold at 3 ft (0.914 m) in a room with a room constant of about 74 m².",
            "The compressor is an open piston machine of its time without hood.",
        ),
        limitations=(
            "Modern low noise motors are 5 to 10 dB quieter, and compressors with a hood much more.",
            "Tones of the cooling fan can add 5 to 8 dB.",
        ),
        sources=(NOISE_MANUAL,),
        related=(
            "mechanical/Q-9204",
            "mechanical/Q-9205",
            "mechanical/Q-9201",
        ),
        formula=_formula,
    )
)
