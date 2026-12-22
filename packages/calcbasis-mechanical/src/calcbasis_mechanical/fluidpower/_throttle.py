"""Shared inputs and sources of the throttle, servo valve and speed control calculations.

Units inside the formulas: flow L/min, pressure bar, area cm², force kN, speed m/s.
"""

from __future__ import annotations

from calcbasis import Source

from ._common import NPTEL
from ._oil import positive

MOOG_VALVES = Source(
    title="Servo and proportional valves: introduction and selection guide",
    publisher="Moog",
    license_status="method_cited",
    section="Valve selection: load pressure, no-load flow and rated flow",
    url="https://www.moog.com/literature/ICD/Valves-Introduction.pdf",
    note="Read for the steps: actuator area, loaded flow, load pressure drop, flow without load, and a rated flow with "
    "10 % margin; about one third of the supply pressure is left to the valve at the greatest speed.",
)
NPTEL_SERVO = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lecture 27 (servo valves)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Flow at another pressure drop; Example 1.4",
    url=NPTEL + "Module%203/Lecture%2027.pdf",
    note="Read for the square-root law and the greatest power at a valve drop of one third of the system pressure.",
)
ESPOSITO_VALVES = Source(
    title="Worked examples of chapters 8 and 9, Hydraulic valves and Hydraulic circuit design, of A. Esposito, Fluid "
    "Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_8_Hydraulic_Valves.ipynb",
    note="Example 8.6 (needle valve in the outlet) and Example 9.4 (valve in the inlet) were read in the companion "
    "notebooks; the book itself was not read.",
)


def rated_flow(description: str, **kwargs):
    return positive("rated_flow", description, "L/min", "Q_N", **kwargs)


def rated_drop(description: str):
    return positive("rated_pressure_drop", description, "bar", "Δp_N")
