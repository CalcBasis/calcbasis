"""Shared inputs, sources and relations of the process vessel and equipment sizing calculations.

Units inside the formulas: SI (m, s, kg, Pa) after conversion from the declared units: flow m³/h, dynamic
viscosity mPa·s, droplet and particle size µm, density kg/m³.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

G = 9.80665

FLUIDS = "https://github.com/CalebBell/fluids"
DRAG_CORRELATION = Source(
    title="Clift and Gauvin (1970) drag coefficient of a smooth sphere, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.drag, function Clift_Gauvin",
    url=FLUIDS,
    note="Read in the library documentation, which gives a range up to a Reynolds number of 200,000. The original "
    "paper was not read. The same documentation quotes example 7-1 of the GPSA handbook, used as a verification case.",
)
FLAGAN = Source(
    title="Fundamentals of Air Pollution Engineering",
    publisher="R. C. Flagan and J. H. Seinfeld; California Institute of Technology",
    year=1988,
    license_status="method_cited",
    section="Sections 5.1 and 5.3.4: drag coefficient and settling of a sphere outside Stokes' law",
    url="https://authors.library.caltech.edu/25069/1/AirPollution88.pdf",
    note="Read for the force balance on a settling sphere and the limits of Stokes' law.",
)
SEPARATOR_K = Source(
    title="York demister K values as a function of pressure, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.separator, functions K_separator_demister_York and v_Souders_Brown",
    url=FLUIDS,
    note="Read in the library documentation, which cites Svrcek and Monnery, Design two-phase separators within "
    "the right limits (Chemical Engineering Progress, October 1993). That paper was not read.",
)
PETROWIKI = Source(
    title="PEH: Oil and Gas Separators (Petroleum Engineering Handbook, online)",
    publisher="Society of Petroleum Engineers, PetroWiki",
    license_status="method_cited",
    url="https://petrowiki.spe.org/PEH:Oil_and_Gas_Separators",
    note="Read for the guide values in the text: K about 0.1 m/s for mesh pads and 0.15 to 0.25 m/s for vane packs, "
    "inlet momentum about 1,000 Pa for a plain pipe and 9 kPa for vane inlets.",
)
DECANTER_LECTURE = Source(
    title="Lecture on the design of decanters (liquid-liquid separators)",
    publisher="Al-Mustaqbal University",
    year=2024,
    license_status="method_cited",
    section="Vertical and horizontal decanter, two worked examples",
    url="https://uomus.edu.iq/img/lectures21/MUCLecture_2024_4232530.pdf",
    note="Read for the method (150 µm droplets, at most 4 mm/s, dispersion band of 10 % of the height) and the "
    "worked numbers. The lecture rounds the settling velocity to 1.2 mm/s.",
)
ZWIETERING = Source(
    title="Just-suspended speed after Zwietering (1958), as restated in later open papers and reports",
    publisher="Savannah River Site (sti.srs.gov, tr2004153); University of Alberta (mixed slurries with A310 impellers)",
    license_status="method_cited",
    url="https://sti.srs.gov/fulltext/tr2004153/tr2004153.pdf",
    note="Both were read for the exponents. X as mass of solids per 100 mass of liquid follows the Alberta paper "
    "(https://sites.ualberta.ca/~jos/pbl/ces79p163pdf). The report gives 5 to 7 as typical values of S. The paper of "
    "1958 was not read.",
)
POWER_NUMBERS = Source(
    title="Savannah River Site report on tank mixing (tr2004153), equation 2 and table 1",
    publisher="Savannah River Site",
    license_status="method_cited",
    url="https://sti.srs.gov/fulltext/tr2004153/tr2004153.pdf",
    note="Read for the definition of the power number and its turbulent values: fluid foil 0.3, propeller 0.6, "
    "pitched blade turbine 1.27, flat blade impeller 4.0, flat blade disc impeller 5.0.",
)
GRENVILLE = Source(
    title="Presentation on impeller power and flow by R. Grenville",
    publisher="Institution of Chemical Engineers",
    license_status="method_cited",
    url="https://www.icheme.org/media/9459/richard-grenville.pdf",
    note="Read for the definitions of power, torque and flow number, for Fl = 0.77·Po^0.33 of axial impellers and "
    "for Fl = 0.63 of Rushton turbines.",
)
SCALE_UP_GUIDE = Source(
    title="Mixing, agitation and agitator scale-up (study guide)",
    publisher="OpenExamPrep",
    license_status="method_cited",
    url="https://open-exam-prep.com/study-guides/pe-chemical/advanced-fluid-dynamics/mixing-agitation-scaleup",
    note="Read for the scale-up rules and its worked examples, which are used as verification cases.",
)
CYCLONE_SLIDES = Source(
    title="Cyclones (lecture slides on the Lapple method)",
    publisher="SlideShare",
    license_status="method_cited",
    url="https://www.slideshare.net/slideshow/cyclones-47222507/47222507",
    note="Read for the effective turns, the cut diameter, the grade efficiency, the proportions of standard cyclones "
    "and the worked example (D = 1 m, 150 m³/min, cut diameter 5.79 µm).",
)
CYCLONE_GUIDE = Source(
    title="Cyclone design after Leith and Licht, with the table of standard proportions",
    publisher="PowderProcess.net",
    license_status="method_cited",
    url="https://powderprocess.net/Equipments%20html/Cyclone_Design_Leith_Licht.html",
    note="Read for the proportions of standard cyclones and for the pressure drop with 16·a·b/D_e² inlet velocity heads.",
)
CYCLONE_VELOCITY = Source(
    title="Velocity effects on operating parameters of series cyclones",
    publisher="M. N. Gillum and S. E. Hughs, US Department of Agriculture; Transactions of the ASAE",
    year=1983,
    license_status="method_cited",
    url="https://gaftp.epa.gov/ap42/ch09/s07/reference/bref11_c09s07_ch2_1996.pdf",
    note="Read for the inlet velocity of 15.2 m/s, called the industry standard. The lecture slides use 20 m/s.",
)
ERGUN = Source(
    title="Ergun (1952) equation, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_bed, function Ergun",
    url=FLUIDS,
    note="Read in the library documentation, whose example is used as a cross-check. The paper of 1952 was not read.",
)
WEN_YU = Source(
    title="Determination and correlation of hydrodynamic variables in a three-phase fluidized bed (ORNL/MIT-219)",
    publisher="Oak Ridge National Laboratory",
    year=1975,
    license_status="method_cited",
    section="Equation 10, after Wen and Yu (1966)",
    url="https://www.osti.gov/servlets/purl/7358606",
    note="Read for the constants 33.7 and 0.0408.",
)
FLUIDIZATION_TEST = Source(
    title="Minimum fluidization velocity of lightweight aggregate, measured and calculated",
    publisher="Annals of Faculty Engineering Hunedoara",
    year=2015,
    license_status="method_cited",
    section="Tables 1 to 3",
    url="https://annals.fih.upt.ro/pdf-full/2015/ANNALS-2015-1-38.pdf",
    note="Read for measured velocities and those after Wen and Yu; the measured ones are 7 to 13 % lower.",
)
NPTEL_DROPS = Source(
    title="NPTEL lecture on settling of drops (course 103103033), Module 5, Lecture 3",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 5.3.1 and 5.3.2: rigid sphere and Hadamard-Rybczynski",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103033/module5/lecture3.pdf",
    note="Read for the relation and for the remark that small drops settle like rigid spheres.",
)
CYCLONE_REVIEW = Source(
    title="Cyclone performance and optimization, twelfth quarterly report (DOE/PC/79922-T5)",
    publisher="US Department of Energy",
    year=1990,
    license_status="method_cited",
    section="Tables 3 and 4: pressure drop models compared with tests on 98 cyclone designs",
    url="https://www.osti.gov/servlets/purl/6273743",
    note="Read for the scatter of the Shepherd-Lapple model.",
)
EXPANSION_TANK = Source(
    title="Expansion tank worksheet (Mathcad 11.2)",
    publisher="PTC user community",
    license_status="method_cited",
    url="https://www.ptcusercommunity.com/sejnu66972/attachments/sejnu66972/PTCMathcad/176180/1/"
    "11.2%20Expansion%20Tank.pdf",
    note="Its equations could not be read; its numbers for both kinds of tank are used as verification cases and "
    "agree with the relations derived here. The standards ASHRAE and EN 12828 were not read.",
)
MECHANICS = Source(
    title="CalcBasis derivation from continuity, geometry and the balance of forces",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def share(name: str, description: str, symbol: str, **kwargs) -> Param:
    """A fraction above 0 and up to 1."""
    text = description + " Between 0 and 1, or in percent with the unit %."
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1.0, **kwargs)


GAS_FLOW = positive("gas_flow", "Gas flow at the pressure and temperature in the vessel.", "m**3/h", "Q_g")
GAS_DENSITY = positive(
    "gas_density", "Density of the gas at the pressure and temperature in the vessel.", "kg/m**3", "ρ_g"
)
LIQUID_DENSITY = positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l")
GAS_VISCOSITY = positive("gas_viscosity", "Dynamic viscosity of the gas (air at 20 °C: 0.018 mPa·s).", "mPa*s", "μ_g")


def liquid_heavier(calc_id: str, liquid: float, gas: float) -> None:
    if liquid <= gas:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the liquid must be denser than the gas. No result is returned.",
            hint="Check whether the two densities were swapped, and that the gas density is the one at pressure.",
        )


def drag_coefficient(reynolds: float) -> float:
    """Clift and Gauvin, smooth sphere, up to Re = 2e5."""
    return 24.0 / reynolds * (1.0 + 0.152 * reynolds**0.677) + 0.417 / (1.0 + 5070.0 * reynolds**-0.94)


RE_MAX = 2e5


def _solve_reynolds(residual, calc_id: str) -> float:
    """Root of a function that rises with the logarithm of the Reynolds number."""
    low, high = math.log(1e-12), math.log(RE_MAX)
    if residual(math.exp(high)) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the Reynolds number would be above {RE_MAX:g}, beyond the drag formula. No result is returned.",
            hint="Check the size, the densities and the viscosity; droplets this large break up.",
        )
    if residual(math.exp(low)) > 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the motion is too slow to be calculated. No result is returned.",
            hint="Check the units of the size and of the viscosity.",
        )
    for _ in range(200):
        mid = 0.5 * (low + high)
        if residual(math.exp(mid)) < 0.0:
            low = mid
        else:
            high = mid
    return math.exp(0.5 * (low + high))


def terminal_velocity(d: float, delta: float, rho: float, mu: float, calc_id: str) -> tuple[float, float]:
    """Velocity (m/s) and Reynolds number of a sphere of diameter d (m) with the density difference delta."""
    target = 4.0 * G * d**3 * rho * delta / (3.0 * mu**2)
    re = _solve_reynolds(lambda x: drag_coefficient(x) * x * x - target, calc_id)
    return re * mu / (rho * d), re


def diameter_for_velocity(w: float, delta: float, rho: float, mu: float, calc_id: str) -> tuple[float, float]:
    """Diameter (m) and Reynolds number of the sphere that settles with the velocity w (m/s)."""
    target = 4.0 * G * mu * delta / (3.0 * rho**2 * w**3)
    re = _solve_reynolds(lambda x: target - drag_coefficient(x) / x, calc_id)
    return re * mu / (rho * w), re


def segment_area(diameter: float, depth: float) -> float:
    """Area of a circle filled to the given depth from its lowest point."""
    r = 0.5 * diameter
    depth = min(max(depth, 0.0), diameter)
    return r * r * math.acos((r - depth) / r) - (r - depth) * math.sqrt(depth * (diameter - depth))
