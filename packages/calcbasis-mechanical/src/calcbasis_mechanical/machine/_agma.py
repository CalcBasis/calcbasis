"""Shared factors of the textbook AGMA gear calculations (M-43xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._drive import positive

INCH = 25.4
FPM = 196.8503937007874  # ft/min in one m/s
SHIGLEY = Source(
    title="Budynas, R. G.; Nisbett, J. K.: Shigley's Mechanical Engineering Design, chapter 14, Spur and Helical Gears",
    publisher="McGraw-Hill (chapter offered by the publisher as a free sample)",
    license_status="cite_only",
    section="equations 14-13 to 14-42, tables 14-8 to 14-10",
    url="https://highered.mheducation.com/sites/dl/free/9814595284/1054140/Budynas_Chapter_14.pdf",
    note="The textbook version of the AGMA method. The equations were read here and in the lecture notes on the same chapter. "
    "ANSI/AGMA 2001-D04 itself was not read.",
)
NOTES = Source(
    title="Lecture notes on chapter 14, Spur and Helical Gears (machine design)",
    publisher="Hashemite University, Mechanical Engineering Department",
    license_status="cite_only",
    section="load distribution, geometry and reliability factors",
    url="https://eis.hu.edu.jo/acuploads/10526/CH%2014.pdf",
    note="Read for the three branches of the pinion proportion factor and for the reliability factor.",
)
# alignment of the teeth: A, B, C of equation 14-34 with the face width in inches
ALIGNMENT = {
    "open": (0.247, 0.0167, -0.765e-4),
    "commercial_enclosed": (0.127, 0.0158, -0.930e-4),
    "precision_enclosed": (0.0675, 0.0128, -0.926e-4),
    "extra_precision_enclosed": (0.00360, 0.0102, -0.822e-4),
}
STEEL_BENDING = {"grade_1": (0.533, 88.3), "grade_2": (0.703, 113.0)}
STEEL_CONTACT = {"grade_1": (2.22, 200.0), "grade_2": (2.41, 237.0)}

QUALITY = Param(
    "quality_number",
    "AGMA quality number Q_v: 3 to 7 for commercial gears, 8 to 12 for precision gears.",
    symbol="Q_v",
    hard_min=3.0,
    hard_max=12.0,
)
ENCLOSURE = Param(
    "enclosure",
    "How well the gears are aligned: open gearing, or a commercial, precision or extra precision gear unit.",
    kind="choice",
    choices=tuple(ALIGNMENT),
    default="commercial_enclosed",
    default_reason="usual industrial gear unit",
)
GRADE = Param(
    "steel_grade",
    "Quality grade of the through-hardened steel.",
    kind="choice",
    choices=tuple(STEEL_BENDING),
    default="grade_1",
    default_reason="ordinary steel quality, on the safe side",
)
RELIABILITY = Param(
    "reliability",
    "Share of gears that must survive, as a fraction.",
    symbol="R",
    default=0.99,
    default_reason="reliability of the tabulated strengths",
    hard_min=0.5,
    hard_max=0.9999,
)
TEMPERATURE = positive(
    "temperature_factor",
    "Temperature factor; 1 up to 120 °C of the oil or the gear.",
    None,
    "K_T",
    required=False,
    default=1.0,
    default_reason="gear not above 120 °C",
)


def dynamic(quality: float, speed: float) -> tuple[float, float, float, float]:
    """B, A, K_v and the largest pitch line speed in m/s."""
    b = 0.25 * (12.0 - quality) ** (2.0 / 3.0)
    a = 50.0 + 56.0 * (1.0 - b)
    return b, a, ((a + math.sqrt(speed * FPM)) / a) ** b, (a + quality - 3.0) ** 2 / FPM


def alignment(enclosure: str, width: float) -> float:
    a, b, c = ALIGNMENT[enclosure]
    f = width / INCH
    return a + b * f + c * f * f


def proportion(width: float, diameter: float) -> float:
    """Pinion proportion factor C_pf; lengths in mm."""
    f = width / INCH
    share = max(width / (10.0 * diameter), 0.05)
    if f <= 1.0:
        return share - 0.025
    if f <= 17.0:
        return share - 0.0375 + 0.0125 * f
    return share - 0.1109 + 0.0207 * f - 0.000228 * f * f


def check_width(calc_id: str, width: float, diameter: float) -> None:
    if width > 2.0 * diameter * (1.0 + 1e-12) or width > 40.0 * INCH * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the equations hold up to a face width of twice the pinion diameter and of 1016 mm; it is {width:g} mm.",
            hint="Give a smaller face_width, or take the load distribution factor from a contact analysis.",
        )


def reliability_factor(share: float) -> float:
    if share < 0.99:
        return 0.658 - 0.0759 * math.log(1.0 - share)
    return 0.50 - 0.109 * math.log(1.0 - share)


def steel_strength(calc_id: str, hardness: float, grade: str) -> tuple[float, float]:
    """Bending and contact strength of through-hardened steel in MPa from its Brinell hardness."""
    if not 160.0 <= hardness <= 400.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the lines for through-hardened steel are used from 160 to 400 HB; the hardness is {hardness:g} HB.",
            hint="Give a hardness from 160 to 400 HB, or the strengths themselves for another steel.",
        )
    bend, touch = STEEL_BENDING[grade], STEEL_CONTACT[grade]
    return bend[0] * hardness + bend[1], touch[0] * hardness + touch[1]


def hardness_ratio_factor(pinion: float, gear: float, ratio: float) -> float:
    k = pinion / gear
    a = 0.0 if k < 1.2 else (0.00698 if k > 1.7 else 8.98e-3 * k - 8.29e-3)
    return 1.0 + a * (ratio - 1.0)
