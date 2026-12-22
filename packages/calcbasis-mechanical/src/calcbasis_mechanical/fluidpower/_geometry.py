"""Sources and helpers of the pump displacement calculations (lengths mm, displacement cm³/rev, flow L/min)."""

from __future__ import annotations

from calcbasis import Source

from ._common import NPTEL, speed

ESPOSITO_PUMPS = Source(
    title="Worked examples of chapter 5, Hydraulic pumps, of A. Esposito, Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_5_Hydraulic_Pumps_.ipynb",
    note="Examples 5.1, 5.2, 5.6 and 5.7 were read in the companion notebook; the book itself was not read. The "
    "notebook prints the tangent of the offset angle of Example 5.6 (0.147) as if it were degrees.",
)
NPTEL_DISPLACEMENT = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 1, Lecture 8 (hydraulic pumps)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Displacement of gear and axial piston pumps; Examples 1.7 and 1.8",
    url=NPTEL + "Module%201/Lecture%208.pdf",
    note="Read for the relations and the worked numbers.",
)

SPEED_OPTIONAL = speed("pump, to get the flow", required=False)


def delivered(displacement: float, v) -> dict[str, float]:
    out = {"displacement": displacement}
    if v["speed"] is not None:
        out["flow"] = displacement * v["speed"] * v["volumetric_efficiency"] / 1000.0
    return out
