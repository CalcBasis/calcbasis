"""Shared inputs and sources of the oil, gap and accumulator calculations.

Units inside the formulas: gaps, diameters and lengths mm, pressure bar, flow L/min, viscosity mPa·s,
density kg/m³, bulk modulus MPa.
"""

from __future__ import annotations

import math

from calcbasis import Param, Source

SHARP_EDGE_CD = 0.6
"""Discharge coefficient of a sharp-edged orifice in turbulent flow (University of Florida lecture)."""
ORIFICE_RE_MIN = 2500.0
"""Reynolds number above which that coefficient is constant (same lecture)."""
LAMINAR_RE_MAX = 2300.0
"""Upper limit of laminar flow in a round bore (Aalto lecture)."""

UFL_ORIFICE = Source(
    title="ABE 4171 lecture notes: hydraulic systems, part 2",
    publisher="University of Florida, Agricultural and Biological Engineering",
    license_status="method_cited",
    section="Orifice flow, discharge coefficient and Reynolds number",
    url="https://abe.ufl.edu/faculty/tburks/Presentations/ABE4171/Hydraulic%20Systems_2.pdf",
    note="Read for the coefficient: about 0.6 for sharp-edged orifices above a Reynolds number of 2500; below that it "
    "changes with the Reynolds number.",
)
AALTO_FLOW = Source(
    title="Fluid power lecture slides: flow, orifices and compressibility",
    publisher="Aalto University",
    license_status="method_cited",
    url="https://mycourses.aalto.fi/mod/resource/view.php?id=408716",
    note="Read for the orifice equation, the theoretical flow coefficient 0.611, the laminar limit Re = 2300 and "
    "the pressure build-up in a closed volume.",
)
NPTEL_FILM = Source(
    title="NPTEL course 112105046, Module 2, Lecture 5: laminar flow between plates and in pipes",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Hagen-Poiseuille flow, flow between fixed plates and with one moving plate",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105046/m2L5.pdf",
    note="Read for the relations; the notes carry no numerical example of a leakage gap.",
)
NASA_PISTON = Source(
    title="Optimum step design for centering of pistons moving in an incompressible fluid (NASA TN D-8345, 1976)",
    publisher="NASA (I. Etsion, B. J. Hamrock)",
    license_status="public_domain",
    section="Introduction",
    url="https://ntrs.nasa.gov/citations/19770004459",
    note="Read for the effect of eccentricity: the leakage grows with its square and is 2.5 times the concentric "
    "value when the piston touches the bore.",
)
MATHWORKS_ANNULAR = Source(
    title="Annular Orifice block, reference page (R2021a)",
    publisher="MathWorks",
    license_status="method_cited",
    url="https://www.mathworks.com/help/releases/R2021a/physmod/hydro/ref/annularorifice.html",
    note="Read for the flow equation with the factor 1 + 1.5·ε²; the page takes it from N. D. Manring, Hydraulic "
    "Control Systems (2005), which was not read.",
)
GHOLIZADEH = Source(
    title="Modeling and experimental evaluation of the effective bulk modulus for a mixture of hydraulic oil and air "
    "(PhD thesis, 2013)",
    publisher="University of Saskatchewan (H. Gholizadeh)",
    license_status="method_cited",
    section="Chapters 2 and 3: definitions, container term and the compression-only model",
    url="https://core.ac.uk/download/226156434.pdf",
    note="Read for the model: gas modulus n·p, compliances of oil, gas and container added, dissolving of the air "
    "neglected; and for the isothermal and adiabatic values of a typical oil.",
)
SULLIVAN_12 = Source(
    title="Worked examples of chapter 12, System components, of J. Sullivan, Fluid Power: Theory and Applications, 4th ed.",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_Theory_&_Applications_by_J._Sullivan,_4th_Edition/"
    "Chapter_No_12.ipynb",
    note="Examples 12.2, 12.4 and 12.5 were read in the companion notebook; the book itself was not read.",
)
SALHYDRO = Source(
    title="Accumulator calculator",
    publisher="Salhydro",
    license_status="method_cited",
    url="https://www.salhydro.fi/en/technical-support/accumulator-calculator",
    note="Read for the usable volume, the exponent (1.4 for cycles under a minute, 1.0 for slow ones) and the "
    "precharge of 0.9 × the lowest working pressure for bladder types. The page's own numerical example does not "
    "follow from its formula and is not used.",
)
ESPOSITO_HEAT = Source(
    title="Worked examples of chapter 11, Ancillary hydraulic devices, of A. Esposito, Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_11_Ancillary_Hydraulic_Devices.ipynb",
    note="Example 11.3 (oil through a relief valve) was read in the companion notebook, with its oil data of "
    "895 kg/m³ and 1.8 kJ/(kg·K); the book itself was not read.",
)

DENSITY = Param(
    "density",
    "Density of the oil (mineral oil about 870 to 895 kg/m³).",
    unit="kg/m**3",
    symbol="ρ",
    hard_min=0.0,
    hard_min_exclusive=True,
)
VISCOSITY = Param(
    "dynamic_viscosity",
    "Dynamic viscosity of the oil at its working temperature: kinematic viscosity × density (40 mm²/s at "
    "870 kg/m³ is 34.8 mPa·s).",
    unit="mPa*s",
    symbol="μ",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def oil_modulus(description: str) -> Param:
    return Param(
        "bulk_modulus",
        description,
        unit="MPa",
        symbol="K",
        hard_min=0.0,
        hard_min_exclusive=True,
        soft_min=100.0,
        soft_max=5000.0,
        range_reason="mineral oil without air lies at about 1500 to 2400 MPa; check the unit",
    )


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def bore_reynolds(flow_lpm: float, diameter_mm: float, density: float, viscosity: float) -> float:
    """Reynolds number in a round bore."""
    velocity = flow_lpm / 6e4 / (math.pi * diameter_mm**2 / 4e6)
    return density * velocity * diameter_mm / viscosity


ATMOSPHERE = Param(
    "atmospheric_pressure",
    "Atmospheric pressure, added to the gauge pressures.",
    unit="bar",
    symbol="p_atm",
    required=False,
    default=1.01325,
    default_reason="standard atmosphere at sea level",
    hard_min=0.0,
    hard_min_exclusive=True,
)
EXPONENT = Param(
    "polytropic_exponent",
    "Exponent of the gas: 1 for a slow (isothermal) change, 1.4 for a fast (adiabatic) one.",
    symbol="n",
    hard_min=1.0,
    hard_max=2.0,
    soft_max=1.7,
    range_reason="1.4 is the ideal-gas value of nitrogen; worked examples at high pressure go up to 1.6",
)
