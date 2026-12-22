"""Shared source of the motor sizing and hydrostatic drive calculations."""

from __future__ import annotations

from calcbasis import Source

ESPOSITO_DRIVES = Source(
    title="Worked examples of chapter 7, Hydraulic motors, of A. Esposito, Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_7_Hydraulic_Motors.ipynb",
    note="Examples 7.4 and 7.7 (a pump that drives a motor) were read in the companion notebook; the book itself was "
    "not read.",
)
