"""Shared inputs, sources and relations of the evaporation, crystallization, drying and extraction calculations.

Units inside the formulas: temperatures in °C, pressures in kPa, humidity in kg of water per kg of dry air,
enthalpies in kJ/kg (of dry air for humid air), flows in kg/h as declared.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..piping.p122_water_properties import vapour_pressure
from ..piping.p123_steam_properties import (
    P_SAT_MAX,
    P_SAT_MIN,
    region1,
    region2,
    saturation_state,
    saturation_temperature,
)

G = 9.80665
ATMOSPHERE = 101.325  # kPa
R_DRY_AIR = 0.287042  # kJ/(kg·K)
MOLAR_RATIO = 0.621945  # water over dry air
WATER_HEAT = 4.186  # kJ/(kg·K), liquid water in the humid air balances
T_LOW, T_HIGH = -100.0, 200.0

ASHRAE = Source(
    title="ASHRAE Handbook, Fundamentals (SI), chapter 6: Psychrometrics",
    publisher="ASHRAE; course copy of the University of Texas at Austin",
    year=2001,
    license_status="method_cited",
    section="Equations 3 to 38 and examples 1 to 5",
    url="http://caee.webhost.utexas.edu/prof/Novoselac/classes/ARE383/Handouts/F01_06SI.pdf",
    note="Read for the relations between the properties of humid air and for the examples, which are used as "
    "verification cases. The layout of the equations is damaged in the copy, so every constant was taken from "
    "the open source library PsychroLib instead.",
)
PSYCHROLIB = Source(
    title="PsychroLib 2.5.0, functions after ASHRAE Handbook, Fundamentals (2017), chapter 1",
    publisher="D. Thevenard and D. Meyer (open source, MIT licence)",
    year=2020,
    license_status="open_license",
    section="GetSatVapPres, GetHumRatioFromTWetBulb, GetMoistAirEnthalpy, GetMoistAirVolume, GetStandardAtmPressure",
    url="https://github.com/psychrometrics/psychrolib",
    note="Read in the source code for all constants. The handbook of 2017 itself was not read.",
)
IF97 = Source(
    title="IAPWS Industrial Formulation 1997 for water and steam, as implemented in mechanical/P-123",
    publisher="International Association for the Properties of Water and Steam",
    license_status="method_cited",
    url="http://www.iapws.org/relguide/IF97-Rev.html",
    note="Used for the boiling temperature, the latent heat and the enthalpy of the vapour.",
)
NPTEL_EVAPORATION = Source(
    title="NPTEL course 103107096, Module 4, Lecture 1: evaporators",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 21.1 to 21.6 and the example with sodium hydroxide",
    url="https://archive.nptel.ac.in/content/storage2/courses/103107096/module4/lecture1/lecture1.pdf",
    note="Read for the balances of mass, solute and heat of one effect.",
)
NPTEL_EVAPORATOR_DESIGN = Source(
    title="NPTEL course 103103027, Module 3: process design of evaporators",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Sections 4, 5.3 and 7.2",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod3.pdf",
    note="Read for the split of the temperature difference between effects of equal area, for the steam economy "
    "of about 0.8 per effect and for Dühring's rule.",
)
EARLE = Source(
    title="Unit Operations in Food Processing, chapter 8: Evaporation",
    publisher="R. L. Earle and M. D. Earle; New Zealand Institute of Food Science and Technology",
    license_status="method_cited",
    section="Boiling point elevation, example 8.5",
    url="https://nzifst.org.nz/resources/unitoperations/evaporation4.htm",
    note="Read for Dühring's rule and the example with saturated salt solution, which is used as a verification case.",
)
GEANKOPLIS = "Worked examples of Geankoplis, Transport Processes and Unit Operations"


def _companion(chapter: str, section: str, note: str) -> Source:
    return Source(
        title=f"{GEANKOPLIS}, chapter {chapter} (Python companion)",
        publisher="FOSSEE, Indian Institute of Technology Bombay",
        license_status="method_cited",
        section=section,
        url="https://tbc-python.fossee.in/convert-notebook/TRANSPORT_PROCESSES_AND_UNIT_OPERATIONS/"
        f"GeankoplisChapter{chapter}.ipynb",
        note=note + " The book itself was not read.",
    )


COMPANION_EVAPORATION = _companion(
    "08", "Example 8.4-1", "Read for the numbers of the example, which are used as a verification case."
)
COMPANION_HUMIDITY = _companion(
    "09", "Examples 9.3-2 and 9.3-4", "Read for the humidities taken from a chart, used as verification cases."
)
COMPANION_DRYING = _companion(
    "09",
    "Examples 9.6-2, 9.6-3, 9.7-2 and 9.9-1",
    "Read for the heat transfer coefficient 0.0204·G^0.8 of air along a surface, for the drying times and for "
    "the numbers, which are used as verification cases.",
)
COMPANION_EXTRACTION = _companion(
    "12",
    "Examples 12.5-2, 12.7-1 and 12.9-1",
    "Read for the balances and the numbers, which are used as verification cases.",
)
COMPANION_CRYSTALS = _companion(
    "12",
    "Examples 12.11-1 and 12.11-2",
    "Read for the yield of hydrated salts and the heat balance; the numbers are used as verification cases.",
)
INFLIBNET = Source(
    title="Food engineering, module 16: drying rate, drying time and efficiency of dryers",
    publisher="INFLIBNET Centre, e-PG Pathshala",
    license_status="method_cited",
    section="Sections 16.2 to 16.7, example 16.2 and the potato dryer example",
    url="https://epgp.inflibnet.ac.in/epgpdata/uploads/epgp_content/S000015FT/P000058/M000131/ET/"
    "1454409472P04_M16E-TextNew.pdf",
    note="Read for the constant and falling rate periods, the efficiencies and the numbers of the examples, "
    "which are used as verification cases.",
)
NPTEL_DRYER = Source(
    title="NPTEL course 103103027, Module 4: process design of dryers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Example 2.1, rotary dryer",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod4.pdf",
    note="Read for the balances of mass and heat; the numbers are used as a verification case.",
)
MSMPR = Source(
    title="MSMPR crystallizer (notebook on particulate processes)",
    publisher="M. Salvalaglio, University College London",
    license_status="method_cited",
    section="Equations 110 to 122",
    url="https://msalvalaglio.github.io/PSSP_notebook/MSMPR_crystallizer.html",
    note="Read for the population density, its moments, the mass distribution and the dominant size 3·G·τ.",
)
ABBOTT_MSMPR = Source(
    title="MSMPR crystallizer (Practical Solubility)",
    publisher="S. Abbott",
    license_status="method_cited",
    url="https://www.stevenabbott.co.uk/practical-solubility/MSMPR.php",
    note="Second source, read for the median size 3.67·G·t and the values of its example.",
)
KREMSER = Source(
    title="NPTEL course 103103035, Module 4, Lecture 4: number of ideal stages, Kremser equations",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 4.33 to 4.37",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec4.pdf",
    note="Read for stripping with straight lines; extraction from a carrier into a solvent follows the same relation.",
)
BUFFALO_EXTRACTION = Source(
    title="CE 407 lecture 16b: liquid-liquid extraction",
    publisher="University at Buffalo",
    license_status="method_cited",
    section="Example with acetic acid, water and isopropyl ether",
    url="https://wwwcourses.sens.buffalo.edu/ce407/notes/ce407_notes_Lecture16b.pdf",
    note="Read for the mixture point and the lever rule; the numbers are used as a verification case.",
)


def _own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


BALANCE = _own(
    "Balances of mass and heat",
    "Derived from the conservation of mass, solute and energy; no empirical constant is used.",
)
EQUILIBRIUM = _own(
    "Boiling point from the water activity",
    "Derived from the condition that the water activity times the vapour pressure of pure water equals the pressure.",
)
SUPERSATURATION = _own(
    "Definitions of supersaturation",
    "Definitions of the difference, the ratio and the relative excess over the solubility, and the difference of "
    "the chemical potential of an ideal solution.",
)
SCALING = _own(
    "Evaporation with a growing layer of scale",
    "Derived from a heat transfer resistance that grows in proportion to the heat that has passed at a constant "
    "temperature difference; the best interval follows by setting the derivative of the production to zero.",
)
MCCABE_GROWTH = _own(
    "Growth of seed crystals",
    "Derived from the balance of mass for a constant number of crystals of one size and shape.",
)
EXTRACTION_TERMS = _own(
    "Terms of liquid-liquid extraction",
    "Definitions of the distribution ratio, the separation factor and the extraction factor, with the balance of one "
    "stage; the best phase ratio follows by setting the derivative of the difference of the shares to zero.",
)
ACID_BASE = _own(
    "Partition of a weak acid or base",
    "Derived from the law of mass action for the dissociation in water and the partition of each form.",
)
TRANSFER_UNITS = _own(
    "Transfer units with straight lines",
    "Integral of dx/(x - x*) over the column for a straight equilibrium line and a straight operating line.",
)
SHRINKING_CORE = _own(
    "Shrinking core model for a sphere",
    "Derived from the steady flow of the reagent through the film and the layer to the core and its reaction there; "
    "the times of the three steps in series add up.",
)
DILUTION = _own(
    "Crystallization by a second solvent",
    "Derived from the balance of the solute; the best amount follows by setting the derivative of the solute left "
    "in solution to zero for a solubility that falls exponentially with the share of the antisolvent.",
)
GROWTH = _own(
    "Crystal growth with two steps in series",
    "Derived from equal flows through the film and into the lattice, with a surface reaction of first or second order.",
)
METAL_EXCHANGE = _own(
    "Extraction of metal ions by ion exchange",
    "Derived from the law of mass action for one metal ion that replaces as many hydrogen ions as it has charges.",
)
ARRHENIUS = _own(
    "Scaling of a reaction time",
    "Derived from the law of Arrhenius with the gas constant 8.314463 J/(mol·K) and from the way the time of the "
    "shrinking core model grows with the particle size.",
)
CLAUSIUS_CLAPEYRON = _own(
    "Heat of vaporization from a vapour pressure curve",
    "Derived from the relation of Clausius and Clapeyron: at constant moisture, the ratio of the heats of bound and "
    "free water is the slope of ln p of the solid over ln p of pure water.",
)
VANT_HOFF = _own(
    "Solubility and temperature",
    "Derived from the relation of van 't Hoff with a constant heat of solution and the gas constant "
    "8.314463 J/(mol·K); the line runs through the two measured points.",
)
SIZE_SPREAD = _own(
    "Measures of the width of a size distribution",
    "Definitions; one standard deviation of a normal distribution lies at 15.87 and 84.13 %, rounded to 16 and 84 %.",
)
DRYING_SCALE = _own(
    "Scaling of a drying time",
    "Derived from the water per area, which grows with the thickness, for a rate set by the surface, and from Fick's "
    "second law, in which the time grows with the square of the thickness.",
)
LOADING = _own(
    "Isotherm of an extractant with a limited capacity",
    "Derived from the law of mass action for a fixed number of like places; the line of X/Y over X runs through the "
    "two measured points.",
)
TWO_SOLVENTS = _own(
    "Cascade with a feed in the middle",
    "Derived from the balance of each stage with a constant extraction factor, solved for the share that leaves at "
    "either end.",
)
SOLVENT_COST = _own(
    "Solvent flow with the lowest cost",
    "Derived from the balance of ideal stages in counterflow; the best flow follows by setting the derivative of the "
    "cost to zero.",
)


def _watertap(title: str, section: str, note: str, url: str) -> Source:
    return Source(
        title=title,
        publisher="WaterTAP 1.9.0, open source library of the National Alliance for Water Innovation",
        year=2026,
        license_status="method_cited",
        section=section,
        url=url,
        note=note,
    )


WATERTAP_SEAWATER = _watertap(
    "Thermophysical properties of seawater after Sharqawy, Lienhard and Zubair (2010) and Nayar et al. (2016)",
    "seawater_prop_pack.py; equations 8, 9, 13, 22, 23, 36, 37, 49 and 54 of the 2010 paper, 5, 6, 25 and 26 of "
    "the 2016 paper",
    "The constants were read from the source of the library. The papers themselves were not opened. The results were "
    "compared with the IAPWS formulation for seawater.",
    "https://watertap.readthedocs.io/en/stable/technical_reference/property_models/seawater.html",
)
WATERTAP_BRINE = _watertap(
    "Equations for the properties of sodium chloride solutions after Sparrow (2003), Desalination 159",
    "NaCl_T_dep_prop_pack.py and cryst_prop_pack.py; equations 5 to 8 of the paper",
    "The constants were read from the source of the library, where two files agree. The paper itself was not opened.",
    "https://watertap.readthedocs.io/en/stable/technical_reference/property_models/NaCl_T_dep.html",
)
WATERTAP_EJECTOR = _watertap(
    "Steam jet ejector for thermal vapour compression after El-Dessouky (1997)",
    "Steam ejector model, equations of the entrainment ratio and the two correction factors",
    "Taken from the documentation of the library. In the source of version 1.9.0 the linear term of the pressure "
    "correction has the other sign, which would raise the steam use with the pressure; the documentation is followed.",
    "https://watertap.readthedocs.io/en/stable/technical_reference/unit_models/steam_ejector.html",
)
SALT_BALANCE = _own(
    "Balance of water and salt in a desalination plant",
    "Derived from the balances of water and salt, with a distillate free of salt.",
)
FLASH_STAGES = _own(
    "Heat balance of a multistage flash plant",
    "Derived from the heat balance of equal flash stages that preheat the brine with their own vapour.",
)
BLEEDING = _own(
    "Vapour bleeding from several effects",
    "Derived from the heat balance of each effect with equal latent heats.",
)
THROUGH_BED = _own(
    "Drying with air through a bed",
    "Derived from the heat that the air gives to a wet bed, with the number of transfer units of the bed.",
)
COMBUSTION = _own(
    "Direct firing of drying air",
    "Derived from the balances of water and heat of air mixed with the products of combustion.",
)
TRUCKS = _own(
    "Drying along a tunnel",
    "Derived from the heat that the goods take from the air at each place, integrated over the moisture.",
)
EQUILIBRIUM_STEPS = _own(
    "Stages stepped off between the operating line and the equilibrium line",
    "Derived from the balance of each stage for two liquids that do not mix.",
)
LAMM_JARBOE = Source(
    title="Chemical Engineering Separations: A Handbook for Students, chapter 1.03 Liquid-liquid extraction",
    publisher="M. Lamm and L. Jarboe, LibreTexts",
    license_status="open_license",
    section="Equations 5.1 to 5.9, 6.1 to 6.17 and 7.1 to 7.6",
    url="https://eng.libretexts.org/Bookshelves/Chemical_Engineering/Chemical_Engineering_Separations%3A_A_Handbook_"
    "for_Students_(Lamm_and_Jarboe)/01%3A_Chapters/1.03%3A_Liquid-liquid_Extraction",
    note="Equation 6.9 stands on the page in two lines; they are read as one product.",
)
WOOD_MOISTURE = Source(
    title="Equilibrium moisture content of wood in outdoor locations (FPL-RN-0268), as coded in the package ConSciR",
    publisher="Forest Products Laboratory; ConSciR, open source",
    license_status="method_cited",
    section="Function calcEMC_wood",
    url="https://rdrr.io/cran/ConSciR/src/R/calcEMC_wood.R",
    note="The constants were read from the source of the package. The research note itself was not opened.",
)
DRY_KILN = Source(
    title="Dry Kiln Operator's Manual, Agriculture Handbook 188",
    publisher="USDA Forest Service, Forest Products Laboratory",
    year=1991,
    license_status="public_domain",
    section="Shrinkage of wood",
    url="https://eri.nau.edu/wp-content/uploads/2021/12/DryKilnOperatorsManual.pdf",
    note="Read for the shrinkage that grows in a straight line from 30 % moisture down to dry wood.",
)
WATER_SURFACE = Source(
    title="Water surface: evaporation rate",
    publisher="The Engineering ToolBox",
    license_status="method_cited",
    section="Equation 1 and its example",
    url="https://www.engineeringtoolbox.com/evaporation-water-surface-d_690.html",
    note="An empirical relation without a named origin; the example of the page is used as a verification case.",
)
AIR_FILM = Source(
    title="Chapter 9, Drying of process materials (lecture notes)",
    publisher="Universiti Malaysia Pahang, OpenCourseWare",
    license_status="method_cited",
    section="Heat transfer coefficients for the constant rate period",
    url="https://ocw.ump.edu.my/mod/resource/view.php?id=1356",
    note="Read for the two relations and their ranges.",
)
THIN_LAYER = Source(
    title="Thin-layer drying of parchment coffee: comparison of drying models",
    license_status="open_license",
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC6766561/",
    note="Read for the form of the models and for fitted constants, which are used in a verification case.",
)
NUCLEATION = Source(
    title="Classical nucleation theory in review form (arXiv 1611.06456)",
    license_status="method_cited",
    section="Work of a spherical nucleus and the nucleation rate",
    url="https://arxiv.org/abs/1611.06456",
    note="The numbers of an article on batch cooling (doi 10.1039/D5CE00467E) are used as a cross-check.",
)
MSMPR_FIT = Source(
    title="MSMPR crystallizer (notebook on particle size distributions)",
    publisher="M. Salvalaglio",
    license_status="method_cited",
    url="https://msalvalaglio.github.io/PSSP_notebook/MSMPR_crystallizer.html",
    note="Read for the exponential population density and its moments.",
)
CHRASTIL = Source(
    title="Solubility in supercritical carbon dioxide correlated with the equation of Chrastil",
    license_status="open_license",
    url="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6278496/",
    note="Read for the form of the equation. The constants of a solute are inputs.",
)
SETTLER_RULE = Source(
    title="Design of large scale mixer-settlers",
    publisher="911 Metallurgist",
    license_status="method_cited",
    url="https://www.911metallurgist.com/design-large-scale-mixer-settlers/",
    note="Read for the specific settler flow of 2.4 US gallons per minute and square foot.",
)
ERGUN_BED = Source(
    title="Ergun (1952) equation, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_bed, function Ergun",
    url="https://fluids.readthedocs.io/fluids.packed_bed.html",
    note="The same relation as in mechanical/S-6301.",
)
WETTING = _own(
    "Liquid per wetted perimeter of a falling film",
    "Derived from the flow over the inner perimeter of the tubes of a pass and the balance of the liquid.",
)
SUBMERGED = _own(
    "Heat balance of a submerged burner",
    "Derived from the heat of the gas, which leaves the liquid saturated and with its temperature.",
)
TWO_FORMS = _own(
    "Transition of two crystal forms",
    "Derived from the two solubility lines, straight in ln s over 1/T, which cross at the transition.",
)
GIBBS_THOMSON = _own(
    "Solubility of small crystals",
    "Derived from the chemical potential of a sphere, raised by its surface, with an ideal solution.",
)
DRYING_CURVE = _own(
    "Drying rate from weighings",
    "Differences between weighings; the falling rate is a least squares line over the moisture.",
)
LEAST_SQUARES = _own(
    "Straight lines by least squares",
    "The models are brought into straight lines and fitted without weights.",
)
DESICCANT = _own(
    "Balances of a desiccant dryer",
    "Derived from the balances of water and heat of the process air and the regeneration air.",
)
SETTLER_SIZE = _own(
    "Dimensions of a settler",
    "Derived from the area, the shape and the depths of the layers.",
)
ROTARY_DRYER = Source(
    title="NPTEL course 103103027, Module 4: process design of dryers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Table 2.1, section 8, examples 2.1 to 2.3",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod4.pdf",
    note="Read on the original pages. The text gives the gas mass velocity of the coefficient 237·G^0.67/d in "
    "kg/(m²·h), but its example and the conversion of the relation in US units show that it is in kg/(m²·s). "
    "Some results of the examples are rounded or slightly wrong; the cases say where.",
)
DRUM_DRYER = Source(
    title="NPTEL course 103103027, Module 4: process design of dryers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Section 4.2.2 and exercise 1, double drum dryer",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod4.pdf",
    note="Read for the evaporation into air that blows over the film. The units of the relation, kg/(m²·s) with "
    "mm of mercury, follow from the answer of the exercise.",
)
CALANDRIA = Source(
    title="NPTEL course 103103027, Module 3: process design of evaporators",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Section 7.2, tube details, and lecture 5, evaporator drum diameter",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod3.pdf",
    note="Read on the original pages. The example gives each tube only half of the area that a triangular pitch "
    "needs, 0.433 instead of 0.866 times the square of the pitch; the correct area is used here.",
)
EFFECT_COST = Source(
    title="NPTEL course 103107096, Module 4, Lecture 2: multiple effect evaporator system",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Optimum number of effects",
    url="https://archive.nptel.ac.in/content/storage2/courses/103107096/module4/lecture2/lecture2.pdf",
    note="Read for the fixed cost that grows with the power 0.75 of the number of effects and for the steam "
    "economy as a geometric series.",
)
CORN_DRYING = Source(
    title="Mathematical simulation of corn drying: a new model",
    publisher="T. L. Thompson, R. M. Peart and G. H. Foster, Transactions of the ASAE 11(4), 582-586; copy of USDA ARS",
    year=1968,
    license_status="method_cited",
    section="Equations 2 and 3",
    url="https://www.ars.usda.gov/ARSUserFiles/30200525/34MathematicalSimulationofCornDrying.pdf",
    note="Constants read on the original pages, in °F and Btu/lb, and converted here.",
)
CORN_SENSORS = Source(
    title="Development of equilibrium moisture relationships for storage moisture monitoring of corn",
    publisher="P. R. Armstrong and others, Applied Engineering in Agriculture 28(5), 677-683; copy of USDA ARS",
    year=2012,
    license_status="method_cited",
    section="Equation 1 and table 1",
    url="https://www.ars.usda.gov/ARSUserFiles/30200525/466%20Development%20equilibrium%20moisture%20relationships"
    "%20for%20storage%20moisture%20monitoring%20of%20corn.pdf",
    note="Read for the modified Chung-Pfost equation. The constants of a grain are an input here.",
)
FAN_WORK = _own(
    "Volume flow of humid air and the work to raise its pressure",
    "The ideal power is the volume flow times the pressure rise; the losses of the fan heat the air.",
)
MOIST_SOLID = _own(
    "Heat content of a moist solid as that of its dry mass and its water",
    "Both parts are counted from liquid water and dry solid at 0 °C.",
)
DIFFUSION = _own(
    "Diffusion in a slab, a long cylinder and a sphere",
    "Solution of Fick's second law by separation of variables for a constant diffusivity, an even content at the "
    "start and a surface at equilibrium.",
)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def share(name: str, description: str, symbol: str, **kwargs) -> Param:
    """A fraction from 0 to 1."""
    text = description + " Between 0 and 1, or in percent with the unit %."
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_max=1.0, **kwargs)


def scope_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{calc_id}: {text} No result is returned.", hint=hint)


def one_of(calc_id: str, v, names: tuple[str, ...]) -> str:
    """The one name of these inputs that was given."""
    given = [n for n in names if v[n] is not None]
    if len(given) != 1:
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{calc_id}: give exactly one of {', '.join(names)}.",
            hint="Each of them fixes the others.",
        )
    return given[0]


def bisect(f, low: float, high: float, steps: int = 200) -> float:
    """Root of an increasing function between two limits."""
    for _ in range(steps):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        if f(middle) < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


# --- humid air -------------------------------------------------------------------------------------------


def vapor_pressure(t: float) -> float:
    """Saturation pressure of water in kPa over ice (up to 0.01 °C) or liquid; t in °C."""
    k = t + 273.15
    if t <= 0.01:
        ln_p = (
            -5.6745359e03 / k
            + 6.3925247
            - 9.677843e-03 * k
            + 6.2215701e-07 * k**2
            + 2.0747825e-09 * k**3
            - 9.484024e-13 * k**4
            + 4.1635019 * math.log(k)
        )
    else:
        ln_p = (
            -5.8002206e03 / k
            + 1.3914993
            - 4.8640239e-02 * k
            + 4.1764768e-05 * k**2
            - 1.4452093e-08 * k**3
            + 6.5459673 * math.log(k)
        )
    return math.exp(ln_p) / 1000.0


def condensation_temperature(p: float) -> float:
    """Temperature in °C at which the saturation pressure is p (kPa)."""
    return bisect(lambda t: vapor_pressure(t) - p, T_LOW, T_HIGH)


def saturated_humidity(t: float, pressure: float) -> float:
    p = vapor_pressure(t)
    return MOLAR_RATIO * p / (pressure - p) if p < pressure else math.inf


def enthalpy(t: float, w: float) -> float:
    return 1.006 * t + w * (2501.0 + 1.86 * t)


def volume(t: float, w: float, pressure: float) -> float:
    """m³ per kg of dry air."""
    return R_DRY_AIR * (t + 273.15) * (1.0 + 1.607858 * w) / pressure


def humidity_at_wet_bulb(t: float, wet: float, pressure: float, ice: bool | None = None) -> float:
    ws = saturated_humidity(wet, pressure)
    if ws == math.inf:
        return ws
    if wet < 0.0 if ice is None else ice:
        return ((2830.0 - 0.24 * wet) * ws - 1.006 * (t - wet)) / (2830.0 + 1.86 * t - 2.1 * wet)
    return ((2501.0 - 2.326 * wet) * ws - 1.006 * (t - wet)) / (2501.0 + 1.86 * t - 4.186 * wet)


def wet_bulb(t: float, w: float, pressure: float) -> float:
    """Thermodynamic wet bulb temperature; below 0 °C over ice."""
    if t > 0.0 and w >= humidity_at_wet_bulb(t, 0.0, pressure, ice=False):
        return bisect(lambda x: humidity_at_wet_bulb(t, x, pressure, ice=False) - w, 0.0, t)
    return bisect(lambda x: humidity_at_wet_bulb(t, x, pressure, ice=True) - w, T_LOW, min(t, 0.0))


def relative_humidity(t: float, w: float, pressure: float) -> float:
    return pressure * w / (MOLAR_RATIO + w) / vapor_pressure(t)


AIR_TEMPERATURE_RANGE = {"hard_min": T_LOW, "hard_max": T_HIGH, "range_reason": "range of the vapour pressure formula"}
PRESSURE = Param(
    "absolute_pressure",
    "Absolute pressure of the air. Leave it out for sea level, or give the altitude instead.",
    unit="kPa",
    symbol="p",
    required=False,
    hard_min=10.0,
    hard_max=1000.0,
    range_reason="the relations treat humid air as an ideal gas",
)
ALTITUDE = Param(
    "altitude",
    "Height above sea level, for the pressure of the standard atmosphere.",
    unit="m",
    symbol="Z",
    required=False,
    hard_min=-5000.0,
    hard_max=11000.0,
)


def air_pressure(calc_id: str, v, ctx) -> float:
    if v["absolute_pressure"] is not None and v["altitude"] is not None:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give absolute_pressure or altitude, not both.",
            hint="The altitude only serves to estimate the pressure.",
        )
    if v["altitude"] is not None:
        return ATMOSPHERE * (1.0 - 2.25577e-5 * v["altitude"]) ** 5.2559
    if v["absolute_pressure"] is None:
        ctx.default_used("absolute_pressure", ATMOSPHERE, "kPa", "standard atmosphere at sea level")
        return ATMOSPHERE
    return v["absolute_pressure"]


def air_inputs(prefix: str, where: str, mark: str) -> tuple[Param, ...]:
    """Temperature of an air stream and three ways to give its humidity."""
    return (
        Param(
            prefix + "temperature",
            f"Temperature (dry bulb) of the {where}.",
            unit="degC",
            symbol="t" + mark,
            **AIR_TEMPERATURE_RANGE,
        ),
        share(
            prefix + "relative_humidity",
            f"Relative humidity of the {where}. Give one of the three humidities.",
            "φ" + mark,
            required=False,
        ),
        Param(
            prefix + "wet_bulb",
            f"Wet bulb temperature of the {where}.",
            unit="degC",
            symbol="t_w" + mark.replace("_", ""),
            required=False,
            **AIR_TEMPERATURE_RANGE,
        ),
        Param(
            prefix + "humidity_ratio",
            f"Water in the {where}, kg per kg of dry air.",
            unit="1",
            symbol="W" + mark,
            required=False,
            hard_min=0.0,
        ),
    )


def check_humidity(calc_id: str, t: float, w: float, pressure: float) -> None:
    if not math.isfinite(w):
        raise scope_error(
            calc_id,
            f"at {t:.4g} °C and {pressure:.4g} kPa water boils: air cannot have this relative humidity.",
            "Above the boiling point give the humidity ratio or the wet bulb temperature.",
        )
    if not -1e-12 <= w or w > saturated_humidity(t, pressure) * (1.0 + 1e-9):
        raise scope_error(
            calc_id,
            f"air at {t:.4g} °C and {pressure:.4g} kPa cannot hold this humidity ({w:.4g} kg/kg).",
            "Check the temperature, the humidity and the pressure.",
        )


def humidity_from(calc_id: str, v, prefix: str, pressure: float) -> tuple[float, float]:
    """Temperature and humidity ratio of an air stream declared with :func:`air_inputs`."""
    known = one_of(calc_id, v, tuple(prefix + n for n in ("relative_humidity", "wet_bulb", "humidity_ratio")))
    t, x = v[prefix + "temperature"], v[known]
    if known.endswith("relative_humidity"):
        p = x * vapor_pressure(t)
        w = MOLAR_RATIO * p / (pressure - p) if p < pressure else math.inf
    elif known.endswith("wet_bulb"):
        w = humidity_at_wet_bulb(t, x, pressure) if x <= t else math.inf
        if x > t or w < 0.0:
            raise scope_error(
                calc_id,
                f"no air of {t:.4g} °C has a wet bulb temperature of {x:.4g} °C.",
                "The wet bulb temperature lies below the dry bulb one, but not by any amount.",
            )
    else:
        w = x
    check_humidity(calc_id, t, w, pressure)
    return t, w


def flow_inputs(prefix: str, where: str, mark: str) -> tuple[Param, ...]:
    return (
        positive(
            prefix + "volume_flow",
            f"Volume flow of the {where} at its own temperature. Give this or the flow of dry air.",
            "m**3/h",
            "Q" + mark,
            required=False,
        ),
        positive(prefix + "dry_air_flow", f"Mass flow of dry air in the {where}.", "kg/h", "G" + mark, required=False),
    )


def dry_air_flow(calc_id: str, v, prefix: str, t: float, w: float, pressure: float) -> float:
    if one_of(calc_id, v, (prefix + "volume_flow", prefix + "dry_air_flow")).endswith("volume_flow"):
        return v[prefix + "volume_flow"] / volume(t, w, pressure)
    return v[prefix + "dry_air_flow"]


# --- boiling water and solutions ---------------------------------------------------------------------------


def boiling_temperature(calc_id: str, pressure: float) -> float:
    """Boiling temperature of water in °C; pressure in kPa absolute."""
    if not P_SAT_MIN <= pressure / 1000.0 <= P_SAT_MAX:
        raise scope_error(
            calc_id,
            f"water does not boil at {pressure:.5g} kPa in the range covered, 0.6117 kPa to 16.53 MPa.",
            "Give the absolute pressure, not the gauge pressure.",
        )
    return saturation_temperature(pressure / 1000.0) - 273.15


def latent_heat(t: float) -> float:
    """Latent heat of water in kJ/kg at t in °C."""
    return saturation_state(t + 273.15, vapour_pressure(t) / 1000.0)["h_fg"]


def heat_to_vapor(solution: float, pressure: float) -> float:
    """Heat in kJ/kg that turns liquid water at the solution temperature (°C) into vapour at the pressure (kPa)."""
    k = solution + 273.15
    return region2(k, pressure / 1000.0)["h"] - region1(k, max(vapour_pressure(solution), pressure) / 1000.0)["h"]


BOILING_POINT_RISE = Param(
    "boiling_point_rise",
    "Boiling point of the solution above that of water at the same pressure.",
    unit="delta_degC",
    symbol="Δt_b",
    required=False,
    default=0.0,
    default_reason="a dilute solution boils like water",
    hard_min=0.0,
    hard_max=150.0,
)


def check_solution_temperature(calc_id: str, t: float) -> None:
    if not 0.01 <= t <= 340.0:
        raise scope_error(
            calc_id, f"the solution would boil at {t:.4g} °C, outside 0.01 to 340 °C.", "Check the pressure."
        )
