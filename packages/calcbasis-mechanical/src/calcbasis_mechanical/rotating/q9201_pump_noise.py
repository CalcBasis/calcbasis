"""mechanical/Q-9201 — noise of a pump at 1 m in octave bands."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HORSEPOWER, NOISE_MANUAL, octave_levels

CALC_ID = "mechanical/Q-9201"


# speeds from and to, constants of the overall and the A-weighted level under and above 100 hp
ROWS = (
    (450.0, 900.0, 67.0, 81.0, 65.0, 79.0),
    (1000.0, 1500.0, 69.0, 83.0, 67.0, 81.0),
    (1600.0, 1800.0, 74.0, 88.0, 72.0, 86.0),
    (3000.0, 3600.0, 71.0, 85.0, 69.0, 82.0),
)
BANDS = (13.0, 12.0, 11.0, 9.0, 9.0, 6.0, 9.0, 13.0, 19.0)


def _formula(v, ctx):
    speed = v["speed"]
    rows = [r for r in ROWS if r[0] <= speed <= r[1]]
    if not rows:
        above = next(i for i, r in enumerate(ROWS) if speed < r[0])
        rows = ROWS[above - 1 : above + 1]
        ctx.warn("between_ranges", "The speed lies between two ranges of the table; the louder one is used.")
    size = math.log10(v["motor_power"] / HORSEPOWER)
    large = size > 2.0
    slope = 3.0 if large else 10.0
    overall = max(r[2 + large] for r in rows) + slope * size
    if v["motor_power"] < HORSEPOWER:
        ctx.warn("small_pump", "The formula was made for larger pumps; below 1 hp it is only a guess.")
    return {
        "overall_level": overall,
        "weighted_level": max(r[4 + large] for r in rows) + slope * size,
        **octave_levels(overall, BANDS),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Noise of a pump at 1 m in octave bands",
        version="1.0.0",
        summary="Sound pressure level at 0.9 m from a pump, overall, A-weighted and in octave bands, from the power of its motor and its speed by the figures of the American noise manual UFC 3-450-01.",
        keywords=(
            "pump noise",
            "sound pressure level pump",
            "octave band",
            "dBA pump",
            "泵噪声",
            "水泵噪声",
            "声压级",
            "倍频带",
        ),
        inputs=(
            Param(
                "motor_power",
                "Rated power of the drive motor.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param("speed", "Speed of the pump.", unit="rpm", symbol="N", hard_min=450.0, hard_max=3600.0),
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
            "P ≤ 75 kW: L_p = a + 10·lg(P/0.7457 kW)",
            "P > 75 kW: L_p = a + 14 + 3·lg(P/0.7457 kW)",
            "a = 67, 69, 74 and 71 dB for 450 to 900, 1000 to 1500, 1600 to 1800 and 3000 to 3600 rpm",
        ),
        assumptions=(
            "The levels hold at 3 ft (0.914 m) in a room with a room constant of about 74 m².",
            "The noise of the motor is not separated.",
        ),
        limitations=(
            "An estimate for planning: single pumps differ by several decibels, and high pressure pumps can be 5 to 10 dB louder at 1000 and 2000 Hz.",
            "Cavitation and flow through valves add noise of their own.",
        ),
        sources=(NOISE_MANUAL,),
        related=(
            "mechanical/Q-9204",
            "mechanical/Q-9205",
            "mechanical/Q-9203",
        ),
        formula=_formula,
    )
)
