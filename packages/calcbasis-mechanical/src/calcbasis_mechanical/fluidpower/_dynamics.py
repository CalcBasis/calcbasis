"""Shared inputs and sources of the pressure build-up and natural frequency calculations.

Units inside the formulas: volumes L, bulk modulus MPa (1 MPa = 10 bar), pressure bar, flow L/min.
"""

from __future__ import annotations

from calcbasis import Param, Source

from ._oil import positive

UFL_SERVO = Source(
    title="ABE 5152 lecture notes, chapter 11: servo valves and servo systems",
    publisher="University of Florida, Agricultural and Biological Engineering",
    license_status="method_cited",
    section="Oil column stiffness and natural frequency of a cylinder",
    url="https://abe.ufl.edu/faculty/tburks/Presentations/ABE5152/Ch.%2011b.pdf",
    note="Read for ω = √(4·β·A²/(V·m)) with V the whole oil volume of an equal-area cylinder at mid-stroke.",
)
HAWE_FREQUENCY = Source(
    title="Fluid lexicon: natural frequency of a hydraulic cylinder",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/natural-frequency-of-a-hydraulic-cylinder",
    note="Read for the model: the oil columns of the two sides, each with its line volume, act as parallel springs; "
    "for a motor the inertia takes the place of the mass. The formulas on the page are pictures and were not read.",
)
ESPOSITO_SERVO = Source(
    title="Worked examples of chapter 17, Advanced electrical controls for fluid power systems, of A. Esposito, "
    "Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_17_Advanced_Electdrical_Controls_For_Fluid_Power_Systems.ipynb",
    note="Examples 17.1 and 17.2 were read in the companion notebook: ω = A·√(2·β/(V·M)) with V the oil volume of "
    "one side; the book itself was not read.",
)

POWER_MOTION_SERVO = Source(
    title="Size the cylinder right for proper servo operation",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/sensors-software/controls-instrumentation/article/21883553/"
    "size-the-cylinder-right-for-proper-servo-operation",
    note="Read for the advice that the natural frequency should be three to four times the frequency of the motion.",
)

MASS = positive("mass", "Mass moved by the cylinder, with the piston and rod.", "kg", "m")


def volume(name: str, description: str, symbol: str, **kwargs) -> Param:
    return positive(name, description, "L", symbol, **kwargs)
