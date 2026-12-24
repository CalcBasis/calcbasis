"""ISO viscosity grades, shared by M-1420 and M-4410."""

from __future__ import annotations

import math

from calcbasis import Source

ISO_VG = Source(
    title="ISO viscosity classification",
    publisher="Anton Paar Wiki",
    license_status="method_cited",
    url="https://wiki.anton-paar.com/en/iso-viscosity-classification/",
    note="Read for the rule: each grade is named after its viscosity at 40 °C and is about 50 % above the one before, with "
    "six grades in each power of ten. ISO 3448 itself was not read.",
)
GRADES = (2, 3, 5, 7, 10, 15, 22, 32, 46, 68, 100, 150, 220, 320, 460, 680, 1000, 1500, 2200, 3200)


def nearest(viscosity: float) -> int:
    """Place of the grade that is closest in ratio to a viscosity at 40 °C in mm²/s."""
    return min(range(len(GRADES)), key=lambda k: abs(math.log(viscosity / GRADES[k])))


def at_least(viscosity: float) -> int | None:
    """The thinnest grade whose middle is not below the viscosity."""
    return next((g for g in GRADES if g >= viscosity * (1.0 - 1e-9)), None)
