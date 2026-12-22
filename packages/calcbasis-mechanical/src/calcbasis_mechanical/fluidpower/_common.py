"""Shared inputs, sources and geometry of the fluid power calculations.

Units inside the formulas: pressure bar (gauge), flow L/min, displacement cm³/rev, speed rpm, torque N·m,
power kW, diameter and stroke mm, area cm², force kN, velocity m/s.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Check, Param, Source

NPTEL = "https://archive.nptel.ac.in/content/storage2/courses/112106175/"

NPTEL_PUMPS = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 1, Lecture 9 (pump performance)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Definitions of volumetric, mechanical and overall efficiency; Examples 1.16 and 1.17",
    url=NPTEL + "Module%201/Lecture%209.pdf",
    note="Read for the definitions and the worked numbers; the relations are restated in our own words.",
)
NPTEL_CYLINDERS = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 2, Lecture 13 (hydraulic cylinders)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Force, velocity and power of a double-acting cylinder; Examples 1.5, 1.6, 1.8 and 1.14",
    url=NPTEL + "Module%202/Lecture%2013.pdf",
    note="Read for the relations and the worked numbers. Some printed answers of the notes do not follow from "
    "their own givens; only answers that do are used as verification cases.",
)
NPTEL_REGENERATIVE = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lecture 25 (hydraulic circuits)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Regenerative cylinder circuit; Example 1.1",
    url=NPTEL + "Module%203/Lecture%2025.pdf",
    note="Read for the relations and the worked numbers.",
)
CFI_FORMULAS = Source(
    title="CFI fluid power formulas (data sheet for cylinders, pumps and motors in US units)",
    publisher="Relevant Industrial",
    license_status="method_cited",
    url="https://relevantindustrial.bynder.com/m/77ade8911b4b0081/original/cfi-fluid-power-formulas.pdf",
    note="Used to cross-check the relations in US units: gpm = rpm × in³/231, hp = gpm × psi/(1714 × efficiency), "
    "torque = psi × in³/6.28.",
)
ESPOSITO_MOTORS = Source(
    title="Worked examples of chapter 7, Hydraulic motors, of A. Esposito, Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_7_Hydraulic_Motors.ipynb",
    note="Examples 7.2, 7.3, 7.5 and 7.6 were read in the companion notebook; the book itself was not read.",
)
SMC_SELECTION = Source(
    title="SMC Best Pneumatics technical data: air cylinder model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Theoretical output, load ratio, air consumption and required air volume",
    url="https://ca01.smcworld.com/catalog/BEST-technical-data-en/pdf/6-2-1-m21-43-tech_en.pdf",
    note="Read for the method, the advised load ratios (0.7 static, 0.5 dynamic, 1.0 on a horizontal guide) and "
    "the worked example of ten 50 mm cylinders. It rounds the atmospheric pressure to 0.1 MPa.",
)
AUTOMATIONDIRECT_AIR = Source(
    title="Cylinder air consumption calculation",
    publisher="AutomationDirect",
    license_status="method_cited",
    url="https://automationdirect.com/pneumatics/misc/air_consumption",
    note="Read for the method in US units and its worked example (2 in bore, 4 in stroke, 30 cycles/min, 80 psi).",
)
MECHANICS = Source(
    title="CalcBasis derivation from Pascal's law, continuity and conservation of energy",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)

PRESSURE_REASON = "common hydraulic systems work below about 700 bar; check the unit of the pressure"


def pressure(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description,
        unit="bar",
        symbol=symbol,
        hard_min=0.0,
        soft_max=700.0,
        range_reason=PRESSURE_REASON,
        **kwargs,
    )


DISPLACEMENT_HINT = "Write it per revolution: 28 cm3/rev, 28 cc/rev or 1.71 in3/rev; a plain volume means the same."


def displacement(what: str) -> Param:
    return Param(
        "displacement",
        f"Geometric displacement of the {what} per shaft revolution. {DISPLACEMENT_HINT}",
        unit="cm**3/rev",
        symbol="V_g",
        hard_min=0.0,
        hard_min_exclusive=True,
    )


def speed(what: str, **kwargs) -> Param:
    return Param(
        "speed",
        f"Shaft speed of the {what}.",
        unit="rpm",
        symbol="n",
        hard_min=0.0,
        hard_min_exclusive=True,
        soft_max=10000.0,
        range_reason="positive-displacement machines rarely turn faster than this; check the unit of the speed",
        **kwargs,
    )


def efficiency(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description + " Between 0 and 1, or in percent with the unit %.",
        symbol=symbol,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
        **kwargs,
    )


BORE = Param(
    "bore_diameter",
    "Bore of the cylinder, which is the piston diameter.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ROD = Param(
    "rod_diameter",
    "Diameter of the piston rod.",
    unit="mm",
    symbol="d",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ROD_FITS = Check(
    "rod_smaller_than_bore",
    "hard",
    "The rod diameter must be smaller than the bore.",
    lambda v: v["rod_diameter"] < v["bore_diameter"],
    hint="Check that the bore and the rod diameter were not swapped.",
)


def areas(bore: float, rod: float) -> tuple[float, float, float]:
    """Piston, annulus and rod area in cm² from diameters in mm."""
    piston = math.pi * bore**2 / 400.0
    rod_area = math.pi * rod**2 / 400.0
    return piston, piston - rod_area, rod_area


def exactly_one(calc_id: str, v, names: tuple[str, ...], hint: str) -> str:
    """Name of the only input of ``names`` that was given."""
    given = [n for n in names if v[n] is not None]
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "invalid_value",
            f"{calc_id}: give exactly one of {', '.join(names)}; {len(given)} were given.",
            hint=hint,
        )
    return given[0]
