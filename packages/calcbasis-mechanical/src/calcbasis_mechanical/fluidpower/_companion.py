"""Worked textbook examples used by several fluid power calculations of batch 6."""

from __future__ import annotations

from calcbasis import Source

_BASE = "https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"

ESPOSITO_POWER = Source(
    title="Worked examples of chapter 3, Energy and power in hydraulic systems, of A. Esposito, Fluid Power with "
    "Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url=_BASE + "Chapter_3_Energy_and_Power_in_Hydraulic_Systems.ipynb",
    note="Examples 3.5 (hand pump) and 3.6 (air-to-oil pressure booster) were read in the companion notebook; the "
    "book itself was not read.",
)
ESPOSITO_RELIEF = Source(
    title="Worked examples of chapters 8 and 9, Hydraulic valves and Hydraulic circuit design, of A. Esposito, Fluid "
    "Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url=_BASE + "Chapter_9__Hydraulic_Circuit_Design_and_Analysis.ipynb",
    note="Examples 8.1 and 9.3 (spring of a poppet relief valve) and 9.2 (pressures and valve settings of a punching "
    "cylinder) were read in the companion notebooks; the book itself was not read.",
)
POWER_MOTION_RELIEF = Source(
    title="Chapter 9: Relief and unloading pressure controls",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/technologies/other-technologies/article/21884234/"
    "chapter-9-relief-and-unloading-pressure-controls",
    note="Read for the behaviour of direct-acting valves: one set to 1500 psi may start to pass oil at 1350 to "
    "1400 psi, while a pilot-operated valve opens within 25 to 50 psi of its setting.",
)
