"""mechanical/F-1102 — ISO viscosity grade of an oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

ANTON_PAAR_VG = Source(
    title="ISO viscosity classification",
    publisher="Anton Paar Wiki",
    license_status="method_cited",
    url="https://wiki.anton-paar.com/en/iso-viscosity-classification/",
    note="Read for the rules: the grade is named after the viscosity at 40 °C in the middle of its range, the range is "
    "± 10 % and each grade is about 50 % above the one before; and for the printed limits of VG 22, 46, 100 and 1500. "
    "ISO 3448 itself was not read.",
)
TOLERANCE = 0.1

CALC_ID = "mechanical/F-1102"


def _midpoint(step: int) -> float:
    """Middle of the range in mm²/s: six steps per decade, rounded to two figures."""
    decade, place = divmod(step, 6)
    return round(10.0 ** (1.0 + place / 6.0)) * 10.0 ** (decade - 1)


def _formula(v, ctx):
    viscosity = v["viscosity_40"]
    nearest = round(6.0 * math.log10(viscosity))
    step = min(range(nearest - 1, nearest + 2), key=lambda k: abs(math.log(viscosity / _midpoint(k))))
    middle = _midpoint(step)
    off = viscosity / middle - 1.0
    if not 2 <= step <= 21 or (step in (2, 21) and abs(off) > TOLERANCE + 1e-9 and (off < 0.0) == (step == 2)):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {viscosity:g} mm²/s lies outside the grades VG 2 to VG 3200. No result is returned.",
            hint="Give the kinematic viscosity at 40 °C in mm²/s (cSt).",
        )
    if abs(off) > TOLERANCE + 1e-9:
        ctx.warn(
            "between_grades",
            f"The oil is {100.0 * off:+.1f} % off the middle of the nearest grade and belongs to no ISO VG grade, whose "
            "range is ± 10 %.",
        )
    other = _midpoint(step + (1 if off >= 0.0 else -1))
    return {
        "grade": float(round(middle)),
        "midpoint": middle,
        "lower_limit": (1.0 - TOLERANCE) * middle,
        "upper_limit": (1.0 + TOLERANCE) * middle,
        "deviation": off,
        "next_midpoint": other,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ISO VG grade of a hydraulic or lubricating oil",
        version="1.0.0",
        summary=(
            "Finds the ISO viscosity grade (VG 2 to VG 3200) an oil belongs to from its kinematic viscosity at 40 "
            "°C, with the limits of the grade, the distance from its middle and a note when the oil lies between "
            "two grades."
        ),
        keywords=(
            "ISO VG grade",
            "ISO viscosity grade from viscosity",
            "ISO 3448",
            "VG 32 46 68 limits",
            "oil grade number",
            "ISO VG 粘度等级",
            "粘度牌号",
            "液压油牌号 46号 68号",
            "40度运动粘度 范围",
            "GB/T 3141",
        ),
        inputs=(
            Param(
                "viscosity_40",
                "Kinematic viscosity of the oil at 40 °C.",
                unit="mm**2/s",
                symbol="ν_40",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("grade", "Number of the nearest ISO viscosity grade.", "1", "VG"),
            Output("midpoint", "Middle of the grade.", "mm**2/s", "ν_m"),
            Output("lower_limit", "Lowest viscosity of the grade at 40 °C.", "mm**2/s", "ν_1"),
            Output("upper_limit", "Highest viscosity of the grade at 40 °C.", "mm**2/s", "ν_2"),
            Output("deviation", "Distance of the oil from the middle of the grade, as a share.", "1", "δ"),
            Output("next_midpoint", "Middle of the neighbouring grade on the side of the oil.", "mm**2/s", "ν_n"),
        ),
        formulas=(
            "ν_m = 10^(k/6) rounded to two figures, k = 2 … 21",
            "k: |ln(ν_40/ν_m)| smallest",
            "VG = ν_m rounded to a whole number",
            "ν_1 = 0.9·ν_m, ν_2 = 1.1·ν_m",
            "δ = ν_40/ν_m − 1",
        ),
        assumptions=(
            (
                "The series of six steps per decade gives the numbers of the standard: 2.2, 3.2, 4.6, 6.8, 10, "
                "15, 22, 32, 46, 68, 100 and so on."
            ),
        ),
        limitations=(
            (
                "The grade says nothing about how the viscosity changes with the temperature: use "
                "mechanical/F-1103 for that."
            ),
            ("Motor and gear oils have the classes of SAE, which are set at other temperatures."),
        ),
        sources=(ANTON_PAAR_VG,),
        related=(
            "mechanical/F-1103",
            "mechanical/F-1107",
            "mechanical/F-1108",
        ),
        formula=_formula,
    )
)
