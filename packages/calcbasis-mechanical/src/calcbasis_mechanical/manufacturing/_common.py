"""Shared sources, inputs and relations of the machining and manufacturing calculations (IDs Y-1xxx to Y-9xxx).

Units inside the formulas follow the declared inputs: lengths in mm, cutting speeds in m/min, feed rates in mm/min,
spindle speeds in rpm, forces in N, stresses and specific cutting forces in MPa, powers in kW.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import one_of, positive, scope_error  # noqa: F401

NPTEL_TITLE = "NPTEL course 112105127, Manufacturing Processes II"
NPTEL_URL = "https://archive.nptel.ac.in/content/storage2/courses/112105127/pdf/LM-{}.pdf"


def _own(title: str, note: str) -> Source:
    return Source(title=title, license_status="own_derivation", note=note)


def _nptel(lesson: int, name: str, section: str, note: str) -> Source:
    return Source(
        title=f"{NPTEL_TITLE}, lesson {lesson}: {name}",
        publisher="Indian Institute of Technology Kharagpur, NPTEL",
        license_status="method_cited",
        section=section,
        url=NPTEL_URL.format(f"{lesson:02d}"),
        note=note,
    )


NPTEL_CIRCLE = _nptel(
    8,
    "machining forces and Merchant's circle diagram",
    "Section iii, equations 8.5 and 8.6, problems 1 and 2",
    "Read for the relations between the forces and for the problems, which are used as verification cases.",
)
NPTEL_FORCES = _nptel(
    9,
    "analytical and experimental determination of cutting forces",
    "Equations 9.1 to 9.26, questions 1 to 4",
    "Read for the relations between the forces, for the two shear angle relations and for the shear strength from "
    "the Brinell hardness. The questions are used as verification cases.",
)
NPTEL_LIFE = _nptel(
    14,
    "failure of cutting tools and tool life",
    "Taylor's and the modified Taylor's equation, example and problems 1 and 2",
    "Read for both equations. The example and the problems are used as verification cases.",
)
NPTEL_TIME = _nptel(
    25,
    "estimation of machining time",
    "Equations 4.9.2 to 4.9.7 and the turning example",
    "Read for the turning time; the example is used as a verification case.",
)
MSU = Source(
    title="ME 478, chapter on machining: chip formation, forces and cutting temperature",
    publisher="Michigan State University, P. Kwon",
    license_status="method_cited",
    section="Chip thickness ratio, shear angle, Cook's temperature equation, problem 21.30",
    url="https://www.egr.msu.edu/~pkwon/me478/machining.pdf",
    note="Read as extracted text. The temperature equation was compared with the one of the MIT course below.",
)
MIT = Source(
    title="2.810 Manufacturing Processes and Systems, lecture 5: machining",
    publisher="Massachusetts Institute of Technology",
    year=2019,
    license_status="method_cited",
    section="Slide 39, temperature rise in cutting",
    url="https://web.mit.edu/course/2/2.810/www/files/lectures/lec5-machining-2019.pdf",
    note="Read on the slide itself: adiabatic rise u/(ρ·c) and interface rise with the factor 0.4 and exponent 0.33.",
)
ISCAR = Source(
    title="Cutting forces and power in machining",
    publisher="ISCAR",
    license_status="method_cited",
    section="Equations 6, 7 and 10a with the example of steel H13",
    url="https://www.iscar.com/lms/?p=25405",
    note="Read for the specific cutting force over the chip thickness and its correction for the rake angle. The "
    "example is used as a verification case.",
)
SANDVIK = Source(
    title="Formulas and definitions for milling (metric)",
    publisher="Sandvik Coromant",
    license_status="method_cited",
    url="https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/services/metal-cutting-e-learning/"
    "formulas-and-definitions/formulas-and-deinitions-for-milling-metric-enu.pdf",
    note="Read for spindle speed, table feed, removal rate, net power and torque.",
)
KSU = Source(
    title="Machining economics, lecture notes",
    publisher="King Saud University",
    license_status="method_cited",
    section="Cost and time per piece",
    url="https://faculty.ksu.edu.sa/sites/default/files/5_-_b_-_machining_economics_ams_apr04_16_0.pdf",
    note="Read for the shares of the cost of a piece. The optimum speeds are damaged in the text of the copy and were "
    "derived again here.",
)
MOTION = _own("Kinematics of cutting", "Derived from the definitions of speed, feed and the path of the tool.")
SHAPE = _own("Geometry of the cut", "Derived from the shape of tool and workpiece; no empirical constant is used.")
POWER = _own("Power balance of a machine tool", "Power is force times speed or torque times angular speed.")
BENDING = _own(
    "Elastic bending of beams", "Euler-Bernoulli beam of constant section with a single load; shear is neglected."
)
OPTIMUM = _own(
    "Best cutting speed with Taylor's equation",
    "The cost or time of a piece is written over the cutting speed and its derivative set to zero.",
)
TOOL_COST = _own("Cost of a cutting edge", "All money spent on a tool is spread evenly over its cutting edges.")

SPINDLE = _own(
    "Speed and torque limits of a spindle drive", "Constant torque up to the base speed, constant power above."
)


def angle(name: str, description: str, symbol: str, low: float, high: float, **kwargs) -> Param:
    return Param(name, description, unit="deg", symbol=symbol, hard_min=low, hard_max=high, **kwargs)


def edge_angle(**kwargs) -> Param:
    """Angle between the cutting edge and the direction of the feed."""
    return Param(
        "edge_angle",
        "Angle between the main cutting edge and the feed direction (entering angle; 90° less the lead angle).",
        unit="deg",
        symbol="κ",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=90.0,
        **kwargs,
    )


def spindle_speed(cutting_speed: float, diameter: float) -> float:
    """rpm from m/min and mm."""
    return 1000.0 * cutting_speed / (math.pi * diameter)


def surface_speed(rpm: float, diameter: float) -> float:
    """m/min from rpm and mm."""
    return math.pi * diameter * rpm / 1000.0


def specific_force(kc1: float, exponent: float, thickness: float, rake: float = 0.0, factor: float = 1.0) -> float:
    """Specific cutting force in MPa; thickness in mm, rake angle in degrees."""
    return kc1 * thickness**-exponent * (1.0 - rake / 100.0) * factor


KC1 = positive(
    "unit_cutting_force",
    "Specific cutting force of the material for a chip 1 mm thick and a tool with 0° rake, from the tool maker's table.",
    "MPa",
    "k_c1",
)
MC = Param(
    "thickness_exponent",
    "Exponent of the chip thickness for the material, from the same table (about 0.2 to 0.3).",
    symbol="m_c",
    hard_min=0.0,
    hard_max=0.9,
)
RAKE = Param(
    "rake_angle",
    "Rake angle of the cutting edge; negative for a negative rake.",
    unit="deg",
    symbol="γ",
    required=False,
    default=0.0,
    default_reason="the table value holds for 0°",
    hard_min=-30.0,
    hard_max=30.0,
)
WEAR = positive(
    "force_factor",
    "Factor on the force for a worn edge or other conditions.",
    "1",
    "K",
    required=False,
    default=1.0,
    default_reason="sharp edge",
)


def need(calc_id: str, v, names: tuple[str, ...], why: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"{calc_id}: {why} needs {', '.join(missing)}.", hint="Add these inputs.")


def reject_unused(calc_id: str, v, names: tuple[str, ...], why: str) -> None:
    given = [n for n in names if v[n] is not None]
    if given:
        raise CalcError(
            "invalid_value", f"{calc_id}: {', '.join(given)} has no meaning for {why}.", hint="Leave it out."
        )


def rectangle_inertia(width: float, height: float) -> float:
    return width * height**3 / 12.0


def ring_inertia(outer: float, inner: float) -> float:
    return math.pi / 64.0 * (outer**4 - inner**4)


def milling_arc(calc_id: str, v) -> tuple[float, float]:
    """Arc of contact in radians and the largest sine of the tooth position within it."""
    share = v["width_of_cut"] / v["diameter"]
    if share > 1.0:
        raise scope_error(calc_id, "the cut is wider than the cutter.", "Mill the width in several paths.")
    if v["position"] == "centred":
        return 2.0 * math.asin(share), 1.0
    arc = 2.0 * math.asin(math.sqrt(share))
    return arc, math.sin(arc) if arc < math.pi / 2.0 else 1.0
