"""Liquid and froth on sieve trays by the equations of Bennett, Agrawal and Cook. SI units: m, s, kg."""

from __future__ import annotations

import math

from calcbasis import Source

BENNETT_NOTE = (
    "Froth density and clear liquid of D. L. Bennett, R. Agrawal and P. J. Cook, AIChE Journal 29 (1983), in inch, "
    "gal/min and ft/s."
)
FOOT, INCH, GALLON = 0.3048, 0.0254, 3.785411784e-3 / 60.0


def handbook(note: str) -> Source:
    return Source(
        title="Chemical Engineering Separations: A Handbook for Students, chapter 1.4 Absorption and Stripping",
        publisher="LibreTexts (Lamm and Jarboe)",
        license_status="method_cited",
        url=(
            "https://eng.libretexts.org/Bookshelves/Chemical_Engineering/"
            "Chemical_Engineering_Separations%3A_A_Handbook_for_Students_(Lamm_and_Jarboe)/01%3A_Chapters/"
            "1.04%3A_Absorption_and_Stripping"
        ),
        note=note,
    )


def froth_density(velocity: float, vapor_density: float, liquid_density: float) -> tuple[float, float]:
    """Capacity factor (m/s) of the active area and height of clear liquid over height of froth."""
    factor = velocity * math.sqrt(vapor_density / (liquid_density - vapor_density))
    return factor, math.exp(-4.257 * (factor / FOOT) ** 0.91)


def clear_liquid(density: float, liquid_flow: float, weir_length: float, weir_height: float) -> float:
    """Height of clear liquid (m)."""
    weir = weir_height / INCH
    crest = 0.362 + 0.317 * math.exp(-3.5 * weir)
    flow = liquid_flow / GALLON / (weir_length / INCH)
    return density * (weir + crest * (flow / density) ** (2.0 / 3.0)) * INCH
