"""Source and constants of the conductance of pressed and filled joints."""

from __future__ import annotations

from calcbasis import Source

SPOT_HSIEH = 30e-6  # m, radius of the contact spots
SPOT_MALKOV = 40e-6
JOINT_GUIDE = Source(
    title="A Joint Heat Transfer Data Critical Study and Design Guidelines",
    publisher="General Electric for NASA Marshall Space Flight Center, contract NAS 8-26490, document 71SD4241",
    year=1971,
    license_status="method_cited",
    section="Section 2.3, equations 2-2 to 2-8, figures 2-1 and 2-2, section 3.2.1, and the errata",
    url="https://ntrs.nasa.gov/citations/19710026870",
    note="Read for the correlations of Hsieh, Malkov, Shlykov and Boeschoten and for the gap of two thirds of the "
    "roughness. The roughness factor S between 10 and 30 µm is misprinted in the report and again in its errata; "
    "(30 µm/i)^(1/3) is used, which has the exponent of the errata and joins the values on both sides.",
)
