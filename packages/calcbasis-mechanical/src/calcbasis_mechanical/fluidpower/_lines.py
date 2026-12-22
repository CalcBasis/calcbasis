"""Shared inputs, sources and flow resistance of the hydraulic line calculations.

Units inside the formulas: flow L/min, bore mm, length m, kinematic viscosity mm²/s, density kg/m³, pressure bar.
"""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import NPTEL
from ._oil import positive

LAMINAR_LIMIT = 2300.0
TURBULENT_LIMIT = 4000.0
BLASIUS_LIMIT = 1.0e5

ESPOSITO_FRICTION = Source(
    title="Worked examples of chapter 4, Frictional losses in hydraulic pipelines, of A. Esposito, Fluid Power with "
    "Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_4_Frictional_Losses_in_Hydraulic_Piplines.ipynb",
    note="Examples 4.1 to 4.10 were read in the companion notebook; the book itself was not read. The notebook rounds "
    "the head loss down before it works out the pressure.",
)
IOWA_BLASIUS = Source(
    title="ME:5160 lecture notes, chapter 6: viscous flow in ducts, part 4",
    publisher="University of Iowa",
    license_status="method_cited",
    url="https://user.engineering.uiowa.edu/~me_160/2023/Lecture_notes/Chapter6/Chapter6_part4-58160-2023-fs.pdf",
    note="Read for the Blasius friction factor 0.316·Re^(-1/4) and its range, Re from 4000 to 100,000.",
)
PURDUE_LOSSES = Source(
    title="ME 309 reading: losses in pipe flows",
    publisher="Purdue University",
    license_status="method_cited",
    url="https://engineering.purdue.edu/~wassgren/teaching/ME30900/NotesAndReading/PipeFlows_Losses_Reading.pdf",
    note="Read for the laminar friction factor 64/Re below Re = 2300 and the transition range from 2300 to 4000.",
)
NPTEL_LINES = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 1, Lecture 9 (pump performance)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="1.13.2 Rules to control cavitation; Example 1.14",
    url=NPTEL + "Module%201/Lecture%209.pdf",
    note="Read for the limit of 1.2 m/s in suction lines and the worked pipe bores.",
)
MACHINE_DESIGN_VELOCITY = Source(
    title="Speed limits: relating flow velocity to hydraulic performance",
    publisher="Machine Design",
    license_status="method_cited",
    url="https://www.machinedesign.com/archive/speed-limits-relating-flow-velocity-hydraulic-performance",
    note="Read for the suggested velocities: 5 ft/s in suction lines of industrial plant, 8 ft/s on mobile machines, "
    "15 ft/s in return lines and 30 ft/s in pressure lines, as a starting point and not as hard limits.",
)

LINE_FLOW = positive("flow", "Flow in the line.", "L/min", "Q")
LINE_BORE = positive("bore", "Inside diameter of the pipe or hose.", "mm", "d")
KINEMATIC_VISCOSITY = positive(
    "kinematic_viscosity",
    "Kinematic viscosity of the oil at the working temperature, see mechanical/F-1103.",
    "mm**2/s",
    "ν",
)
FITTINGS = Param(
    "fittings_k",
    "Sum of the loss coefficients K of bends, fittings and valves, on the velocity in the line.",
    symbol="ΣK",
    required=False,
    default=0.0,
    default_reason="straight line without fittings",
    hard_min=0.0,
)


def line_length(description: str, **kwargs) -> Param:
    return Param("length", description, unit="m", symbol="L", hard_min=0.0, **kwargs)


def velocity_of(flow: float, bore: float) -> float:
    """Mean velocity in m/s."""
    return flow / 6e4 / (math.pi * bore**2 / 4e6)


def line_loss(v, ctx) -> dict[str, float]:
    """Velocity, Reynolds number, friction factor and the two pressure losses in bar."""
    speed = velocity_of(v["flow"], v["bore"])
    reynolds = 1000.0 * speed * v["bore"] / v["kinematic_viscosity"]
    if reynolds <= LAMINAR_LIMIT:
        factor = 64.0 / reynolds
    else:
        factor = 0.316 / reynolds**0.25
        if reynolds < TURBULENT_LIMIT:
            ctx.warn(
                "transition_flow",
                f"The Reynolds number {reynolds:.0f} lies between laminar and turbulent flow; the turbulent value is "
                "given, the real loss can be lower.",
            )
        elif reynolds > BLASIUS_LIMIT:
            ctx.warn(
                "above_blasius_range",
                f"The Reynolds number {reynolds:.0f} is above 100,000, where the Blasius formula gives too little. Use "
                "mechanical/P-304 with the roughness of the pipe.",
            )
    dynamic = v["density"] * speed**2 / 2e5
    return {
        "velocity": speed,
        "reynolds_number": reynolds,
        "friction_factor": factor,
        "dynamic": dynamic,
        "friction": factor * 1000.0 * v["length"] / v["bore"] * dynamic,
        "fittings": v["fittings_k"] * dynamic,
    }
