"""Shared sources, inputs and relations of the machining and manufacturing calculations (IDs Y-1xxx to Y-9xxx).

Units inside the formulas follow the declared inputs: lengths in mm, cutting speeds in m/min, feed rates in mm/min,
spindle speeds in rpm, forces in N, stresses and specific cutting forces in MPa, powers in kW.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..fluidpower._air import NPL_HUMIDITY, dew_point_water, vapour_pressure_water  # noqa: F401
from ..unitops._common import bisect, one_of, positive, scope_error  # noqa: F401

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


NPTEL_DRILL = _nptel(
    9,
    "analytical and experimental determination of cutting forces",
    "Equations 9.41 to 9.47 and table 9.1",
    "Read on the page itself for the forces in drilling and plain milling. The lesson gives them in kgf and mm.",
)
NPTEL_DRILL_TIME = _nptel(
    25,
    "estimation of machining time",
    "Equations 4.9.8, 4.9.9 and 4.9.13 with their examples",
    "Read for the time of drilling and plain milling; the examples are used as verification cases.",
)
NPTEL_GRIND = _nptel(
    27,
    "grinding",
    "Section 27.8.2",
    "Read for the length of the chip and for the balance between the chips and the metal removed.",
)
NPTEL_JET = _nptel(
    37,
    "water jet and abrasive water jet machining",
    "Equations for jet speed, flow, power and depth of penetration, problems 1 to 4",
    "Read on the page itself. Problems 1 to 3 are used as verification cases. The depth in problem 4, 77.6 mm, does "
    "not follow from the equation of the lesson, which gives 61 mm with the same numbers, and is not used.",
)
NPTEL_ECM = _nptel(
    38,
    "electrochemical machining",
    "Equations for the removal rate of metals and alloys and for the steady gap, problems 1 to 3",
    "Read for the equations; problem 1 is used as a verification case. The voltage printed for problem 3, 8.73 V, "
    "does not follow from its own last equation, which gives 13.73 V.",
)
NPTEL_EDM = _nptel(
    39,
    "electro discharge machining",
    "Section 7 on material removal and section 9 on relaxation generators, problems 1 to 4",
    "Read for spark energy, removal rate and crater depth. The charging time of the lesson divides by the logarithm; "
    "the solution of the circuit multiplies by it, and that is used here.",
)
SHAW_MALKIN = Source(
    title="Review of grinding fundamentals, CIRP Annals (accepted manuscript)",
    publisher="NSF Public Access Repository",
    license_status="method_cited",
    section="Equations 1 to 3 and 6, equivalent wheel diameter",
    url="https://par.nsf.gov/servlets/purl/10636866",
    note="Read as extracted text for specific energy, contact length, chip thickness and equivalent chip thickness. "
    "The chip thickness was derived again here from the volume of the chips.",
)
KIVANC = Source(
    title="Structural modeling of end mills for form error and stability analysis",
    publisher="E. B. Kivanc and E. Budak, Sabanci University",
    year=2004,
    license_status="method_cited",
    section="Simplified deflection equation, constants for 2, 3 and 4 flutes, and the table of deflections",
    url="https://research.sabanciuniv.edu/id/eprint/361/",
    note="Read as extracted text in the paper and in the thesis behind it. The equation was checked against the "
    "table: for the six tools of high speed steel it lies within 5 % of the beam model with 200 GPa.",
)
ENDOY = Source(
    title="Estimating hobbing times",
    publisher="Gear Technology, July/August 1989, R. Endoy",
    year=1989,
    license_status="method_cited",
    section="Equations 1 to 7 and examples 1 and 2",
    url="https://ik.imagekit.io/agmamedia/gt/issues/0789x/endoy.pdf",
    note="Read on the page itself. Example 1 is used as a verification case.",
)
RED_SEAL = Source(
    title="Machinist formulas and reference tables",
    publisher="Red Seal Program, Canada",
    license_status="method_cited",
    section="Tap drill size, three wire method",
    url="https://www.red-seal.ca/_conf/assets/custom/docms/machinist/formulas.pdf",
    note="Read as extracted text for the tap drill (diameter less pitch) and the three wire formulas for 60° threads.",
)
THREAD = _own(
    "Geometry of a symmetrical thread", "Flanks, pitch line and truncation follow from the angle and the pitch."
)
VOLUME = _own(
    "Constant volume of the thread formed", "The metal pressed out of the grooves fills the crests; none is lost."
)
INDEXING = _own("Gear ratio of a dividing head", "The spindle turns once for a fixed number of turns of the crank.")
DISC = _own(
    "Elastic stress in a rotating disc",
    "Thin disc of constant thickness with a free bore; the hoop stress is largest at the bore.",
)
HEAT = _own("Heat balance of a melting cut", "The absorbed power heats and melts the kerf; losses are a given share.")

GRAVITY = 9.80665


def cot(angle: float) -> float:
    return math.cos(angle) / math.sin(angle)


def whole_up(x: float) -> int:
    """Round up, forgiving rounding errors, so that 6.000000001 stays 6."""
    return max(1, math.ceil(x * (1.0 - 1e-9)))


def many(calc_id: str, x: float, what: str) -> int:
    """Round up a count and refuse absurd numbers."""
    if x > 1.0e9:
        raise scope_error(calc_id, f"this needs more than a thousand million {what}.", "Check the inputs.")
    return whole_up(x)


SCHUNK = Source(
    title="ROTA-G power chuck, operating manual: clamping force and speed",
    publisher="SCHUNK",
    license_status="method_cited",
    section="Pages 14 and 15, with the worked example",
    url="https://www.manualslib.de/manual/838898/Schunk-Rota-G.html?page=14",
    note="Read as extracted text. The manual cites VDI 3106 for the safety factors (at least 1.5) and DIN EN 1550 for "
    "the limit of 67 % on the centrifugal force. Its worked example is used as a verification case.",
)
CARR_LANE = Source(
    title="Fixture design principles: clamping force",
    publisher="Carr Lane Manufacturing",
    license_status="method_cited",
    section="Example with stops and friction, and the table of strap clamps",
    url="https://www.carrlane.com/engineering-resources/fixture-design-priciples/clamping-force",
    note="Read for the numbers of the example and of the table. Its formulas are pictures; the balances were derived "
    "here and give the printed numbers.",
)
SJTU = Source(
    title="Lecture notes on sheet metal working",
    publisher="Shanghai Jiao Tong University",
    license_status="method_cited",
    section="Blanking force, clearance, sizes of punch and die",
    url="https://cc.sjtu.edu.cn/Upload/20160219141416650.pdf",
    note="Read as extracted text: force with a factor of 1.3, shear strength as 0.8 of the tensile strength, and which "
    "of the two tools carries the size.",
)
STAMPING = Source(
    title="Calculation of blanking, stripping, pushing and ejecting forces",
    publisher="China Custom Stamping",
    license_status="method_cited",
    url="https://www.chinacustomstamping.com/?p=3804",
    note="Read for the form of the equations. Its table of coefficients is not repeated here.",
)
SATHYABAMA = Source(
    title="Press tools, unit 4, course material",
    publisher="Sathyabama Institute of Science and Technology",
    year=2020,
    license_status="method_cited",
    section="Scrap strip layout",
    url="https://www.sathyabama.ac.in/sites/default/files/course-material/2020-10/UNIT%204_20.pdf",
    note="Read for the bridge between the blanks: 1.25 times the thickness up to a pitch of 64 mm and 1.5 times above.",
)
MIT_SHEET = Source(
    title="2.810 Manufacturing Processes and Systems, homework 4 solutions: sheet metal forming",
    publisher="Massachusetts Institute of Technology",
    year=2015,
    license_status="method_cited",
    section="Problem 2, parts b, e and f",
    url="https://web.mit.edu/2.810/www/files/homeworks/2015_homeworks/sol/hw4-sheet-forming-solutions-2015.pdf",
    note="Read on the page itself. The worked numbers are used as verification cases.",
)


def _fabricator(title: str, path: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="The Fabricator",
        license_status="method_cited",
        url="https://www.thefabricator.com/" + path,
        note=note,
    )


FAB_FORCE = _fabricator(
    "Taking a deep dive into press brake tonnage, part I",
    "thefabricator/article/bending/taking-a-deep-dive-into-press-brake-tonnage-part-i-improving-formulas",
    "Read for the chart formula 575·t²/V in tons per foot, the metric formula with the tool radii and the advice to "
    "keep 20 % in reserve. Its beam formula uses b·t²/2 as plastic section modulus; the right value is b·t²/4, so that "
    "formula is derived again here.",
)
FAB_K = _fabricator(
    "Calculating K-factors for the press brake",
    "thefabricator/article/bending/calculating-k-factors-for-the-press-brake",
    "Read for the straight line between the smallest K-factor and 0.5 and for the example, which is used as a "
    "verification case.",
)
FAB_DIE = _fabricator(
    "Predicting the inside radius when bending with the press brake",
    "thefabricator/article/bending/predicting-the-inside-radius-when-bending-with-the-press-brake",
    "Read for the radius as a share of the die opening: about 16 % for steel of 60 ksi, 20 to 22 % for stainless steel.",
)
FAB_FLANGE = _fabricator(
    "Press brake bending tips for tapered bends and minimum flange lengths",
    "article/bending/press-brake-bending-tips-for-forming-tapered-bends-and-determining-minimum-flange-lengths",
    "Read for the shortest flange: 70 % of the opening of a standard V die and about 110 % of an acute one.",
)
SPRINGS = _own("Springs in series", "The deflections of tool, holder and spindle under the same force add up.")
CHATTER = _own(
    "Regenerative chatter with one degree of freedom",
    "The characteristic equation of the delayed vibration is solved at its limit; the damping is viscous.",
)
DRIVE = _own("Forces and torques of a feed screw", "Work of the screw equals the work at the slide plus the losses.")
LOCATING = _own("Geometry of locating elements", "Worst case of the positions that tolerances and clearances allow.")
CHAIN = _own("Chain of dimensions", "Worst case: every link at the limit that acts against the closing dimension.")
STATICS = _own("Balance of forces with friction", "The friction is at most the normal force times the coefficient.")
RING = _own(
    "Thin ring under equally spaced radial loads",
    "Bending of a curved beam with zero rotation at the loads and halfway between them.",
)
FORCE_SUM = _own("Sum of the forces on the press", "Which forces act together follows from the build of the die.")
SHEARING = _own(
    "Shearing with inclined edges",
    "Each point of the cut resists until the edge has passed a share of the thickness; only the points between "
    "contact and separation carry force at the same time.",
)
CENTROID = _own("Centre of parallel forces", "Each cutting line carries a force in proportion to its length.")
NESTING = _own("Geometry of a strip layout", "Areas and distances of equal blanks with a constant bridge.")
COLUMN = _own("Compression and buckling of a punch", "Euler's load of a round column with the length factor given.")
FOLD = _own("Geometry of a bend", "The neutral line keeps its length; flanges are measured to the outer corner.")
PLASTIC_BEND = _own(
    "Plastic bending of a sheet", "Three-point bending with the full plastic moment, stress times b·t²/4."
)


def k_factor(ratio: float) -> float:
    """K-factor for air forming from inside radius over thickness."""
    least = (4.0 - math.pi) / math.pi
    return min(0.5, least + (0.5 - least) / 3.0 * ratio)


def _basra(title: str, section: str, path: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="University of Basrah",
        license_status="method_cited",
        section=section,
        url="https://faculty.uobasrah.edu.iq/uploads/" + path,
        note=note,
    )


BASRA_ROLL = _basra(
    "Lecture notes on metal forming: rolling",
    "Flat rolling, examples 1 to 3",
    "1628879643.pdf",
    "Read as extracted text for draft, contact length, force, torque and power. The examples are used as verification "
    "cases.",
)
BASRA_EXTRUSION = _basra(
    "Lecture notes on metal forming: extrusion",
    "Johnson equation, die shape factor, examples 4, 6 and 7",
    "1628879714.pdf",
    "Read as extracted text for the extrusion strain, the friction term 2·L/D and the shape factor with exponent "
    "2.25. The examples are used as verification cases.",
)
BASRA_WIRE = _basra(
    "Lecture notes on metal forming: wire and bar drawing",
    "Draw stress with friction and redundant work, examples 10 and 12",
    "1628879751.pdf",
    "Read as extracted text. The examples are used as verification cases.",
)
BASRA_CUP = _basra(
    "Lecture notes on sheet metal working: deep drawing",
    "Drawing force, holding force, feasibility, examples 24 and 25",
    "teaching/1628880338.pdf",
    "Read as extracted text. The examples are used as verification cases. The holding force is printed with π, not "
    "π/4, in front of the squares of the diameters.",
)


def _sastra(module: int, lecture: int, section: str, note: str) -> Source:
    return Source(
        title=f"NPTEL course 112106153, Forming, module {module}, lecture {lecture}",
        publisher="SASTRA University, NPTEL",
        license_status="method_cited",
        section=section,
        url="https://archive.nptel.ac.in/content/storage2/courses/112106153/Module%20"
        f"{module}/Lecture%20{lecture}/MF_Module_{module}_Lecture_{lecture}.pdf",
        note=note,
    )


UPSET_NOTES = _sastra(
    3,
    2,
    "Homogeneous upsetting, equation 8",
    "Read on the page itself for the factor 1 + 0.4·μ·D/h. The final diameter in its example, 51.97 mm, does not "
    "follow from constant volume, which gives 36.74 mm, so the example is not used.",
)
PLANE_NOTES = _sastra(
    3,
    3,
    "Plane strain upsetting, equations 9 to 13",
    "Read on the page itself for the pressure under sliding friction. The numbers of its example do not agree with "
    "each other and are not used. The sticking zone was derived again here.",
)
DISC_NOTES = _sastra(
    3,
    4,
    "Upsetting of a disc, equations 21 to 27 and the example",
    "Read on the page itself for the pressure under sliding friction and its approximate mean. Part b of the example "
    "is used as a verification case. The sticking zone was derived again here.",
)
SASTRA_ROLL = Source(
    title="NPTEL course 112106153, Forming, module 4, lecture 3, quiz key",
    publisher="SASTRA University, NPTEL",
    license_status="method_cited",
    section="Question 4",
    url="https://archive.nptel.ac.in/content/storage2/courses/112106153/Module%204/Lecture%203/"
    "Module_4_Lecture_3_Quiz_Key.pdf",
    note="Read for the largest draft and for the flow stress with the factor 2/√3 of plane strain. Its contact length, "
    "17.32 mm, does not follow from its data (38.7 mm), so its force is not used.",
)
VSSUT = Source(
    title="Lecture notes on metal forming",
    publisher="Veer Surendra Sai University of Technology",
    license_status="method_cited",
    section="Forging load with the shape factor of Schey",
    url="https://www.vssut.ac.in/lecture_notes/lecture1429093331.pdf",
    note="Read as extracted text for the force as factor times flow stress times area and the three ranges of the factor.",
)
OPEN_UPSET = Source(
    title="Upset forging",
    publisher="The Open University, OpenLearn",
    license_status="method_cited",
    url="https://www.open.edu/openlearn/science-maths-technology/engineering-technology/upset-forging",
    note="Read for the limit of three bar diameters on the free length and for 2.5 as the usual practice.",
)
KEELER = Source(
    title="Forming limit curves of hot rolled steel sheet, Metals 2024, 14(2), 168",
    publisher="MDPI",
    year=2024,
    license_status="method_cited",
    section="Equation 2 and table A1",
    url="https://www.mdpi.com/2075-4701/14/2/168",
    note="Read for the equation of Keeler, its range and measured values. Rows of the table are used as verification "
    "cases.",
)
THREE_ROLL = Source(
    title="Three-roll bending of steel plate: models for displacement and force",
    publisher="PubMed Central, PMC7961704",
    year=2021,
    license_status="method_cited",
    section="Equations 3 to 7 and 13, comparison with finite elements",
    url="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7961704/",
    note="Read as extracted text for the geometry of the rolls and the plastic moment. The printed equations for the "
    "force contradict each other, so the balance of forces was derived again here.",
)
SJTU_DRAW = Source(
    title="Lecture notes on sheet metal working",
    publisher="Shanghai Jiao Tong University",
    license_status="method_cited",
    section="Deep drawing: draw ratios, clearance and radii",
    url="https://cc.sjtu.edu.cn/Upload/20160219141416650.pdf",
    note="Read as extracted text. The example of a cup of mild steel is used as a verification case.",
)
IITG = Source(
    title="Lecture notes on metal forming processes",
    publisher="Indian Institute of Technology Guwahati",
    license_status="method_cited",
    section="Deep drawing: plastic strain ratio; wire drawing: greatest reduction",
    url="https://www.iitg.ac.in/engfac/ganu/public_html/Metal%20forming%20processes_full.pdf",
    note="Read as extracted text for the mean and planar strain ratio and for the ideal limit of 0.632 in drawing.",
)
MILEK = Source(
    title="Collar drawing of steel sheet with punches of different shape",
    publisher="T. Milek",
    year=2024,
    license_status="method_cited",
    section="Definition of the collar drawing coefficient",
    url="https://yadda.icm.edu.pl/yadda/element/bwmeta1.element.baztech-fe486026-2439-4a6f-a1c9-c3f5995a1756/c/"
    "Milek_2024.pdf",
    note="Read as extracted text for the coefficient, hole diameter over mean collar diameter. The heights measured "
    "there belong to another definition of the height and are not compared.",
)
AREA = _own("Equal surface before and after drawing", "The sheet keeps its thickness, so the middle surface is kept.")
TUBE_WALL = _own("Strength of the cup wall", "The wall tears when its section reaches the tensile strength.")
FLANGING = _own(
    "Geometry of a flanged hole", "The middle line of the section keeps its length; the edge is only stretched."
)
VOLUME_KEPT = _own("Constant volume", "Metal is neither lost nor compressed; losses are added as given shares.")
PLASTICITY = _own(
    "Von Mises plasticity of thin sheet", "Plane stress, proportional straining and constant volume of the metal."
)
INSTABILITY = _own(
    "Instability of a stretched sheet",
    "Diffuse necking when both loads pass their maximum together (Swift), local necking when thinning outruns "
    "hardening (Hill), with the flow curve K·εⁿ.",
)
FIT = _own("Least squares on logarithms", "Straight line through the logarithms of true stress and true strain.")
ANISOTROPY = _own("Definition of the plastic strain ratio", "Mean over the plane of the sheet and its variation.")
ROLL_BALANCE = _own(
    "Balance of a plate on three rolls",
    "Each side roll pushes along the line from the centre of the bend; its lever about the middle of the plate gives "
    "the plastic moment.",
)
SPRING_PLATE = _own(
    "Elastic recovery of a bent plate", "The plate is ideally plastic; the moment is taken off elastically."
)
TUBE_GEOMETRY = _own("Geometry of a bent tube", "Strains grow in proportion to the distance from the neutral axis.")
TUBE_MOMENT = _own(
    "Plastic bending of a round tube", "The whole section yields; friction of the pressure die is added."
)
SLAB = _own(
    "Slab method",
    "Balance of forces on a thin slice with friction at the tools, with the flow stress the same everywhere.",
)
IMPACT = _own("Impact of ram and anvil", "Momentum is kept; what is not left as motion goes into the forging.")
BITE = _own("Bite of the rolls", "The friction at the first contact must draw the piece in against the roll pressure.")
COMPACTION = _own("Balance of a slice of powder", "The friction at the wall is in proportion to the radial pressure.")
MIXTURE = _own("Volumes add up", "Every component keeps its own density; pores make up the rest of the volume.")


def mean_flow_stress(strength: float, exponent: float, strain: float) -> float:
    """Mean of K·εⁿ from no strain to the strain given."""
    return strength * strain**exponent / (1.0 + exponent)


def spring_curvature(curvature: float, limit: float) -> float:
    """Curvature left after unloading a plate; limit is the curvature at first yield."""
    if curvature <= limit:
        return 0.0
    return curvature - limit * (1.5 - 0.5 * (limit / curvature) ** 2)


def growth(x: float) -> float:
    """(eˣ − 1)/x, also for small x."""
    return math.expm1(x) / x if x else 1.0


IOWA_RED = Source(
    title="Feeding & Risering Guidelines for Steel Castings (2001)",
    publisher="Steel Founders' Society of America; University of Iowa",
    license_status="method_cited",
    section="Shape factor, riser volume (equations 7 and 8), multipliers (equation 6 and table), chills",
    url="https://beckermann.lab.uiowa.edu/sites/beckermann.lab.uiowa.edu/files/2023-10/redbook.pdf",
    note="Read as extracted text. The riser equations 7 and 8 agree with each other (4/π·2.51 = 3.20).",
)
IOWA_FEED = Source(
    title="Development of new feeding-distance rules using casting simulation, part II: the new rules",
    publisher="S. Ou, K. D. Carlson, R. A. Hardin, C. Beckermann, University of Iowa",
    license_status="method_cited",
    section="Equations A1 to A3, equations 3 to 6, table I",
    url="https://beckermann.lab.uiowa.edu/sites/beckermann.lab.uiowa.edu/files/2023-10/FeedingPart2.pdf",
    note="Read as extracted text with damaged signs. The polynomials used here give the values that the text "
    "states: 3.7 and 9.0 for the feeding distance, 2.05 and 4.2 for the end zone, 1.65 (1.63 here) and 3.05 for the "
    "riser zone.",
)
NPTEL_CAST = Source(
    title="NPTEL course 112107144, Metal Casting, lectures 13 and 14: gating system",
    publisher="Indian Institute of Technology Roorkee",
    license_status="method_cited",
    section="Reynolds number, Bernoulli's equation, pressurised and unpressurised gating",
    url="https://archive.nptel.ac.in/content/storage2/courses/112107144/metalcasting/lecture13%2614.htm",
    note="Used for the limit of 2000 between smooth and turbulent flow and for the two kinds of gating.",
)
GATE_REPORT = Source(
    title="Report AD1098841 on the design of high pressure die castings",
    publisher="Defense Technical Information Center",
    license_status="method_cited",
    section="Equations 3 and 4",
    url="https://apps.dtic.mil/sti/pdfs/AD1098841.pdf",
    note="Read as extracted text for the gate area V/(v·t) and the flow distance v·t. The time itself is an input here.",
)


def _mit_lecture(title: str, path: str, section: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="Massachusetts Institute of Technology, course 2.810",
        license_status="method_cited",
        section=section,
        url="https://web.mit.edu/course/2/2.810/www/files/lectures/" + path,
        note=note,
    )


MIT_MOLD = _mit_lecture(
    "Lecture 8: injection molding (2019)",
    "lec8-injection-molding-2019.pdf",
    "Clamp force, heat transfer in a slab",
    "Clamping force as pressure times projected area; cooling as one-dimensional conduction with fixed wall temperature.",
)
MIT_THERMO = _mit_lecture(
    "Lecture 10: thermoforming (2019)",
    "lec10-thermoforming-2019.pdf",
    "Heating time estimate",
    "Used for the balance of heat flux and stored heat. Its example (1.59 mm, 160 K, 3 kW/m²) prints 148 s; its own "
    "data give 138 s.",
)
COOLING = _own(
    "Solidification time and modulus",
    "The mould takes up heat in proportion to the surface and to the root of time (Chvorinov), so the time goes with "
    "the square of volume over surface.",
)
RISER_BALANCE = _own(
    "Riser that freezes last and holds enough metal",
    "Modulus of a round riser from its surfaces, and a volume balance of the shrinkage of casting and riser.",
)
HYDRAULICS = _own("Flow of a liquid from a height", "Bernoulli's equation and constant flow, with a given loss factor.")
HYDROSTATIC = _own(
    "Pressure of a liquid at rest", "Pressure grows with depth; the lift is the weight of the metal displaced."
)
SHRINKAGE = _own(
    "Linear contraction", "Every length changes by the same share, which is counted from the mould or from the part."
)
MASS_BALANCE = _own("Mass balance", "What goes in is what comes out plus the losses given.")
ROTATION = _own("Liquid in a rotating mould", "Balance of a ring of liquid under centrifugal force and gravity.")
FORCE_AREA = _own("Pressure times area", "The pressure in the cavity acts on the area projected on the parting plane.")
SHALLOW_WAVE = _own(
    "Wave in front of a shot plunger",
    "Shallow water in a round channel that is partly full, one wave without friction. The plunger is as fast as the "
    "metal behind a wave that just reaches the top of the sleeve.",
)
PQ_LINE = _own(
    "Injection cylinder and gate",
    "The pressure on the metal falls with the square of the flow through the valve; the pressure at the gate rises "
    "with the square of the flow (Bernoulli).",
)
HEAT_BALANCE = _own(
    "Heat balance of one cycle", "All heat of the shot leaves through the cooling and the other losses given."
)
CONDUCTION = _own(
    "Cooling of a plate or a round bar",
    "First term of the series for one-dimensional conduction with the surface at the temperature of the mould.",
)
POWER_LAW = _own(
    "Flow of a power-law fluid",
    "Steady flow in a long round channel or wide slot, viscosity η = η_r·(γ/γ_r)^(n−1), no slip at the wall.",
)
GRIP = _own(
    "Part shrunk on a core", "Hoop tension of a thin wall that cannot shrink, balanced with friction on a tapered core."
)
BEAM = _own("Bending of a beam on two supports", "Even load over the middle part of the span.")
RADIATION = _own(
    "Heating of a sheet by radiation",
    "Net radiation between two surfaces with one common emissivity; the sheet has one mean temperature.",
)
STRETCH = _own("Stretching of a sheet at constant volume", "The mean thickness falls as the surface grows.")
SCREW_FLOW = _own(
    "Drag and pressure flow in a screw channel",
    "Newtonian melt in a shallow channel between parallel plates, no leakage over the flights.",
)
SQUEEZE = _own("Squeeze flow between two plates", "Newtonian disc without slip, with constant volume (Stefan).")
ARRHENIUS = _own(
    "Time and temperature of a reaction", "The rate follows the Arrhenius equation with one activation energy."
)
LAMINATE = _own("Volumes of fibre, resin and voids", "The masses and densities of the parts add up to the laminate.")
DARCY = _own("Flow through a fibre bed", "Darcy's law with a sharp front and constant permeability and viscosity.")
LAYERS = _own("Time and volume of a layered build", "Sum of exposure, contour, layer change and fixed times.")
BUILD_COST = _own("Cost of a build", "Machine time, material, energy and labour are shared by the good parts.")
BEAD = _own("Section of a printed bead", "The volume through the nozzle is the volume of the bead.")
ENERGY = _own("Energy per volume of a scanned layer", "Laser power over the volume swept in the same time.")


def cylinder_surface(diameter: float, length: float) -> float:
    return math.pi * diameter * length + 0.5 * math.pi * diameter**2


def round_area(diameter: float) -> float:
    return 0.25 * math.pi * diameter**2


MS_CAMBRIDGE = Source(
    title="Materials Algorithms Project: empirical formulae for the martensite start temperature of steels",
    publisher="University of Cambridge",
    license_status="method_cited",
    section="List of eight formulae and their references",
    url="https://www.msm.cam.ac.uk/map/steel/programs/ms-empirical.html",
    note="The eighth formula is printed without a sign before 217·C². A plus sign is used: with it both formulae of "
    "Andrews agree at 0.4 % carbon (365 and 370 °C), with a minus sign they differ by 74 K.",
)
HARDENABILITY = Source(
    title="Metallurgical engineer's handbook: hardenability calculation",
    publisher="mxteen (public web handbook)",
    license_status="method_cited",
    section="Multiplying factors, initial hardness, hardenability curve",
    url="https://mxteen.github.io/metallurgical-engineers-handbook/hardenability-calculation.html",
    note="A public restatement of the method of ASTM A255, which was not read. The factors join at the limits of "
    "their ranges and give the 1.95 in of the example. The dividing factors are smooth over the distance and fall to 1 "
    "only when the ideal diameter is put in in millimetres, so it is taken in millimetres.",
)


def _nptel_steel(lesson: int, section: str, note: str) -> Source:
    return Source(
        title=f"NPTEL course 113105023, Principles of Physical Metallurgy, lecture {lesson}",
        publisher="Indian Institute of Technology Kharagpur, R. N. Ghosh",
        license_status="method_cited",
        section=section,
        url=f"https://archive.nptel.ac.in/content/storage2/courses/113105023/Lecture{lesson}.pdf",
        note=note,
    )


NPTEL_AVRAMI = _nptel_steel(31, "Equations 2 and 3, figure 5", "Read for the equation and for finding n from a plot.")
NPTEL_TEMPER = _nptel_steel(
    34, "Slide 7", "Tempering parameter T·(C + log t) with T in kelvin, t in hours and C = 14.3."
)
NPTEL_QUENCH = _nptel_steel(
    35,
    "Equations 3 and 4, table 1",
    "Read for H = h/(2·k) in 1/inch and for the values of H: oil 0.25 to 0.3 still and 0.4 to 0.5 with good "
    "agitation, water 1.0 and 1.4 to 1.5, brine 2.0 still.",
)
GEAR_CARBURIZING = Source(
    title="Gas carburizing of steel gears: effective case depth from the process parameters",
    publisher="M. Li, Gear Technology, March/April 2016",
    license_status="method_cited",
    section="Equations 3, 5, 6 and 7, tables 1 and 2, figure 5",
    url="https://ik.imagekit.io/agmamedia/gt/issues/0316x/gas_carburizing.pdf",
    note="Read for the diffusion coefficient, the carbon at 50 HRC (0.33 to 0.35 %) and the equivalent time of the "
    "hold before the quench. Its factor of 0.0166 in/√h is a verification case.",
)
GAO_LEARNING = Source(
    title="Cost Estimating and Assessment Guide: unit formulation of the learning curve",
    publisher="U.S. Government Accountability Office",
    license_status="method_cited",
    section="Unit formulation, example",
    url="https://gaoinnovations.gov/cost-guide/unit-formulation.html",
    note="The example (1000, 80 %) is used as a verification case.",
)
TSINGHUA_PROGRAMME = Source(
    title="Textbook extract on machining processes: production programme and types of production",
    publisher="Tsinghua University Press",
    license_status="method_cited",
    section="Equation 1-1, table 1-4",
    url="https://www.tup.tsinghua.edu.cn/upload/books/yz/070497-01.pdf",
    note="Read for the programme with spare and reject shares and for the limits of the types of production.",
)
MIT_DIES = Source(
    title="MIT 2.810, homework 4 with solutions: sheet metal forming (2015)",
    publisher="Massachusetts Institute of Technology",
    license_status="method_cited",
    section="Problem 2, die costs, citing Boothroyd, Design for Sheet Metalworking",
    url="https://web.mit.edu/2.810/www/files/homeworks/2015_homeworks/sol/hw4-sheet-forming-solutions-2015.pdf",
    note="The book itself was not read. The solution is used as a verification case.",
)
SAFETY_STOCK = Source(
    title="Crack the code: understanding safety stock and mastering its equations",
    publisher="P. L. King, APICS magazine, July/August 2011",
    license_status="method_cited",
    section="All equations and the example of the film rolls",
    url="https://web.mit.edu/course/2/2.810/www/files/readings/King_SafetyStock.pdf",
    note="The example (18 and 19 rolls) is used as a verification case.",
)
MIT_COST = _mit_lecture(
    "Lecture 4: process performance (2019)",
    "lec4-process-performance-2019.pdf",
    "Unit cost, break-even of extrusion and water jet",
    "Cost per part as fixed cost over number plus variable cost; the example is used as a verification case.",
)
MIT_LINES = _mit_lecture(
    "Lecture 12: variability in manufacturing systems, S. B. Gershwin (2019)",
    "lec12-time-analysis-2019.pdf",
    "Little's law, M/M/1 queue, unreliable machines, lines without and with endless buffers",
    "Read for the formulas; the queue at 90 % use and the line of example 1 are verification cases.",
)


def _nist(page: str, title: str, note: str) -> Source:
    return Source(
        title="NIST/SEMATECH e-Handbook of Statistical Methods: " + title,
        publisher="National Institute of Standards and Technology",
        license_status="public_domain",
        url=f"https://www.itl.nist.gov/div898/handbook/pmc/{page}.htm",
        note=note,
    )


NIST_XBAR = _nist(
    "section3/pmc321", "Shewhart X-bar, R and S control charts", "Read for the limits and the factors A2, D3, D4."
)
NIST_COUNTS = _nist("section3/pmc331", "counts control charts", "The wafer example (28, 16, 4) is a verification case.")
NIST_SHARES = _nist(
    "section3/pmc332", "proportions control charts", "Read for the limits and the mean share from samples."
)
NIST_CUSUM = _nist("section3/pmc323", "CUSUM control charts", "The example with 20 groups is a verification case.")
NIST_EWMA = _nist("section3/pmc324", "EWMA control charts", "The example with 20 values is a verification case.")
NIST_SAMPLING = _nist(
    "section2/pmc243",
    "choosing a sampling plan with a given OC curve",
    "The plan n = 52, c = 3, N = 10 000 is a verification case. At 1 % the page prints an outgoing quality of 0.0010; "
    "its own formula gives 0.0099.",
)
GROSSMANN = _own(
    "Equal cooling at the centre of two round bars",
    "Series solution of a long cylinder cooled at its surface. Two bars harden alike when their centres need the same "
    "time to lose half of the temperature difference (Grossmann's assumption).",
)
STEP_DIFFUSION = _own(
    "Diffusion after a change of the surface carbon",
    "The equation is linear, so the profiles of two steps of the surface carbon are added; each runs with its own sum "
    "of D·t.",
)
FARADAY = _own(
    "Faraday's law", "The charge that passes, times the current efficiency, gives the moles deposited or oxidised."
)
HEAT_BALANCE_LOAD = _own("Heat balance of a load and its bath", "The heat that the load loses is taken up by the bath.")
SURFACE_HEAT = _own("Heat balance of a moving heated track", "The useful power heats the layer that passes per second.")
COAT_BALANCE = _own("Volume balance of a coating", "Solids stay, solvent and overspray are lost.")
PIECE_AREA = _own(
    "Area and mass of simple shapes", "Whole surface with the ends and the bore, times the number of pieces."
)
WORK_TIME = _own("Working time balance", "Time needed over time available.")
MONEY = _own("Sum of the costs", "Yearly costs over yearly hours, or fixed costs over the number made.")
LOT_SIZE = _own("Economic lot size", "Minimum of order cost and holding cost per year with an even demand.")
VARIANCE = _own(
    "Analysis of variance with random parts and operators",
    "Mean squares of parts, operators, their interaction and the repeats are set equal to their expected values.",
)
SPREAD = _own(
    "Combination of independent uncertainties",
    "Root of the sum of squares, with the standard deviation of each distribution; effective degrees of freedom by "
    "Welch and Satterthwaite.",
)
EXPANSION = _own("Thermal expansion", "Scale and part each grow in proportion to their distance from 20 °C.")
GEOMETRY = _own("Plane geometry", "Right triangles between the centres of pins, balls and rollers.")

FARADAY_CONSTANT = 96485.33212


def inverse_erfc(share: float) -> float:
    """z with erfc(z) = share, for a share from above 0 to 1."""
    return bisect(lambda z: share - math.erfc(z), 0.0, 27.0) if share < 1.0 else 0.0


def diffusion_time(energy: float, start: float, end: float, reference: float) -> float:
    """Mean of exp(-Q/(R·T)) over a straight ramp, over its value at the reference temperature (°C, J/mol)."""

    def rate(celsius: float) -> float:
        kelvin = celsius + 273.15
        return math.exp(-energy / 8.314462618 * (1.0 / kelvin - 1.0 / (reference + 273.15)))

    if start == end:
        return rate(start)
    steps = 400
    total = rate(start) + rate(end)
    for i in range(1, steps):
        total += (4.0 if i % 2 else 2.0) * rate(start + (end - start) * i / steps)
    return total / (3.0 * steps)


NPTEL_UNIT = _nptel(
    25, "estimation of machining time", "Equation 4.9.1", "Read for the time per piece with idle time and tool changes."
)


TOOL_PATH = _own(
    "Path of the tool centre", "Offset arcs, helices and constant acceleration; no empirical constant is used."
)
NOSE = _own("Chip under a round nose", "Area of the cut over the length of the edge in contact.")
WEAR_SUM = _own(
    "Linear sum of tool wear", "Each stage uses the share of the life that Taylor's equation gives at its speed."
)
CENTRIFUGAL = _own("Centrifugal force of an eccentric mass", "Mass times radius times the square of the angular speed.")
HELIX = _own("Geometry of a helix", "Lead over circumference; the lead is the pitch times the number of starts.")
GEAR_TRAIN = _own(
    "Ratio of a gear train", "Product of driving over product of driven teeth; all sets of the gears given are tried."
)
THREAD_CUT = _own("Cut of a tap", "Area of the thread profile times the specific cutting force at the mean radius.")
FEED_MARKS = _own(
    "Marks of a hob", "Height of arcs left by the feed and by the cuts that envelop the involute; small angles."
)
WHEEL_USE = _own(
    "Volumes of wheel and work", "The volume worn off the wheel is the volume ground over the grinding ratio."
)
ROLL_FEED = _own("Motion of a tilted regulating wheel", "Its surface speed is split along and around the work.")
PRESTON = _own(
    "Preston's relation", "Removal in proportion to pressure and speed; the factor is an input or comes from a trial."
)
ELECTRODES = _own(
    "Wear of a die-sinking electrode", "Each fresh electrode removes what the wear of the one before left."
)
CUT_LINES = _own("Lengths of cut in a rectangular nest", "Every edge once in common cuts, twice in separate ones.")
RUNOUT = _own("Tooth paths of an eccentric cutter", "Each tooth cuts down to the lowest path of the teeth before it.")
TOOTH_PASS = _own("Tooth passing frequency", "Speeds at which whole numbers of waves fit between two teeth.")
WARM_UP = _own("Expansion of machine members", "Each member grows with its own temperature rise; the errors add up.")
SLEEVE = _own(
    "Thin elastic sleeve under pressure", "Hoop stress of a thin ring; the clamped part and the core are rigid."
)
CLAMP_LEVER = _own("Lever and piston", "Moments about the pivot and pressure times area, with a given efficiency.")
NOZZLE = _own("Free jet from a nozzle", "Bernoulli's equation with a given discharge factor.")


NPTEL_ANGLES = _nptel(
    4,
    "conversion of tool angles from one system to another",
    "Equations 4.1 to 4.24, problems 1 and 2",
    "Read for the conversion of rake and clearance angles; problem 1 is used as a verification case.",
)
NPTEL_HEAT = _nptel(
    11,
    "cutting temperature: causes, effects, assessment and control",
    "Equations 2.7.1 to 2.7.4, problem 1",
    "Read for the mean temperature of the shear zone and the usual shares of heat. The answer printed for problem 1, "
    "643 °C, is met within 0.5 %.",
)
NPTEL_SHAPING = _nptel(
    25,
    "estimation of machining time",
    "Equations 4.9.10 to 4.9.12 and the shaping example",
    "Read for stroke rate and time of shaping; the example is used as a verification case.",
)
NPTEL_WHEEL = _nptel(
    27,
    "basic principle, purpose and application of grinding",
    "Section 27.8, chip accommodation",
    "Read for the three conditions on spacing and protrusion of the grits: volume, thickness and length of the chip.",
)
NPTEL_ABRASIVE = _nptel(
    35,
    "abrasive jet machining",
    "Section vii, modelling of material removal, problem 1",
    "Read for the model. The lesson rounds the factor 4/6^0.75 = 1.043 for brittle work to 1; it is kept here.",
)
NPTEL_ULTRASONIC = _nptel(
    36,
    "ultrasonic machining",
    "Section 2, mechanism and model, problems 1 to 3",
    "Read for the model, which was derived again here from the impulse of the grains.",
)
NPTEL_LATHE = _nptel(
    24,
    "forces developing and acting in machine tools",
    "Equations 4.8.1, 4.8.4 and 4.8.8",
    "Read for the forces on the centres and of the saddle on the bed; checked here by the balance of forces.",
)
BME_KIENZLE = Source(
    title="Specific cutting force of micro milling, Periodica Polytechnica Mechanical Engineering",
    publisher="Budapest University of Technology and Economics",
    license_status="method_cited",
    section="Equations 8 to 13",
    url="https://pp.bme.hu/me/article/download/7516/6620",
    note="Read as extracted text for the power law with chip thickness and cutting speed and its linear form in "
    "logarithms. The least squares fit was derived here.",
)
BROACH_THESIS = Source(
    title="Optimal design of broaching tools, thesis by U. Köktürk",
    publisher="Sabancı University",
    year=2004,
    license_status="method_cited",
    section="Chip to gullet ratio and number of teeth in the cut",
    url="https://research.sabanciuniv.edu/id/eprint/8226/1/kokturkutku.pdf",
    note="Read as extracted text for the limit of 0.35 on the volume of the chip over that of the gullet and for the "
    "rule of at least two teeth in the cut. The counts of teeth follow from geometry.",
)
GRIND_HEAT = Source(
    title="Grinding temperature with a moving heat source, Metals 10 (2020) 524",
    publisher="MDPI",
    year=2020,
    license_status="method_cited",
    section="Equation 11",
    url="https://www.mdpi.com/2075-4701/10/4/524",
    note="Read for the largest surface temperature with the factor 1.064. The factor was found again here as the "
    "largest rise under a triangle of heat that passes over a thick body.",
)
KIRK = Source(
    title="Peening coverage, The Shot Peener, by D. Kirk",
    publisher="Electronics Inc.",
    year=2008,
    license_status="method_cited",
    section="Equations 2 to 4 and table 1",
    url="https://www.shotpeener.com/library/pdf/2008021.pdf",
    note="Read as extracted text for the coverage over the number of passes; the worked example with 58 % is used as a "
    "verification case.",
)
NASA_PEEN = Source(
    title="PRC-5003, Process specification for shot peening",
    publisher="NASA Johnson Space Center",
    license_status="method_cited",
    section="3.1.3, intensity",
    url="https://www.nasa.gov/wp-content/uploads/2023/03/prc-5003-current.pdf",
    note="Read on the page: at saturation twice the exposure raises the arc height by not more than 10 %; at least four "
    "points, one of them at twice the saturation time or more.",
)
ALMEN_CURVE = _own("Exponential saturation curve", "Least squares fit; the 10 % rule gives the time ln(10)/b exactly.")
PLASMA_REPORT = Source(
    title="Plasma cutting in shipyards, report ADA445607",
    publisher="Defense Technical Information Center",
    year=1976,
    license_status="method_cited",
    section="Section 3, applications",
    url="https://apps.dtic.mil/sti/pdfs/ADA445607.pdf",
    note="Read as extracted text for the rule S = 40/T in inches per minute and inches, 25 % more for aluminium and "
    "the width of the face for bevels. An old rule for a first estimate only.",
)
INTENSIFIER = _own(
    "Balance of a double-acting intensifier", "Oil on the ring around the plunger rod, water on the plunger."
)
LATHE_STATICS = _own("Statics of work and saddle", "Moments about the centres and about the guides.")
CORNER_LOADS = _own(
    "Rigid slide on four points", "The loads of the corners vary in a straight line in both directions."
)
BEND_PRESSURE = _own("Pressure on the bend", "Force is unit pressure times the area seen along the stroke.")
CROWNING = _own("Depth and angle of an air bend", "The angle follows from the depth of the punch and the die opening.")
STROKE_WORK = _own("Work of a stroke", "Area under the force over the depth.")
SINE_LAW = _own("Sine law of shear spinning", "Rings keep their radius and their thickness along the axis.")
TUBE_PRESSURE = _own(
    "Thin tube and corner under internal pressure",
    "Hoop balance of a thin tube; a corner as part of a thick cylinder that flows in plane strain.",
)
HYDROFORM_FORCES = _own("Forces on tube and die", "Pressure times area, friction in the guide and push on the wall.")
STRETCH_BEND = _own(
    "Stretch bending of a strip", "Stress from the flow curve in each layer; elastic unloading of the moment."
)
FLAT_ENDS = _own("Geometry of a shell with flat ends", "The flat ends are tangents to the circle.")
SECTION_BEND = _own("Plastic bending of a section on three rolls", "Fully plastic moment and elastic unloading.")
CRANK_PRESS = _own(
    "Slider and crank with a torque limit", "Torque is force times the travel of the slide per crank angle."
)
ROLL_CROWN = _own(
    "Crown of a pair of rolls",
    "Bending and shear of a round beam (shear factor 6·(1 + ν)/(7 + 6·ν)) and growth of the roll with heat.",
)
PORE_VOLUME = _own("Volumes of pores and oil", "Weighing dry, soaked and in water gives all volumes.")


def part_load_sag(line: float, width: float, span: float, bending: float, shear: float) -> float:
    """Deflection between the middle and the end of an even load of given width in the middle of a span.

    bending is E·I and shear is G·A over the shape factor.
    """
    return line * width**3 * (12.0 * span - 7.0 * width) / (384.0 * bending) + line * width**2 / (8.0 * shear)


def taper_pull(ratio: float, friction: float) -> float:
    """Pull over flow stress in a converging gap: (1 + B)/B·(1 − ratioᴮ), also for small B."""
    strain = -math.log(ratio)
    if abs(friction) * strain < 1e-12:
        return (1.0 + friction) * strain
    return -(1.0 + friction) / friction * math.expm1(-friction * strain)


# --- oblique cutting, rounding, pads, magnets, flanging, levelling, cans, cast iron, tempering ------------

OBLIQUE = _own(
    "Forces on an inclined edge",
    "Friction and normal force on the rake face are split into the cutting directions; their part in the shear plane "
    "is the shear strength times its area.",
)
TOOTH_BEAM = _own("Bending of a tooth", "Beam that is held at the root with the force at its edge.")
ROUNDING = _own(
    "Rounding by three contacts",
    "Errors at blade and regulating wheel move the centre of the work; the real part of what comes back sets growth.",
)
CENTRELESS = Source(
    title="Study on roundness generation in centreless grinding, Processes 13 (4), 1103",
    publisher="MDPI",
    year=2025,
    license_status="method_cited",
    section="Equations 1 to 8 and conclusions",
    url="https://www.mdpi.com/2227-9717/13/4/1103",
    note="Read for the feedback of errors at both supports and for its rule of the lobes that are hard to remove.",
)
BURNING = _own("Burning of iron", "Mass balance of iron and oxygen for FeO and Fe₃O₄, ideal gas at 0 °C and 1.013 bar.")
PAD_STATICS = _own("Balance of forces and moments", "Three pads carry forces that act square to their plane.")
MAGNET = _own("Pull of a magnetic field", "Energy of the field in the gap; the flux of a pole turns to both sides.")
FLANGE_WORK = _own("Work of widening a hole", "Hoop tension of all rings, with a hardening curve K·εⁿ.")
MEMBRANE = _own("Balance of a round membrane", "The top moves square to its surface; the sheet keeps its volume.")
SPIN_WORK = _own("Work of shear spinning", "Shear strain of the cone times the volume formed per turn.")
HILL_LOCUS = _own(
    "Hill's yield function of 1948 in plane stress",
    "The coefficients and the r value in any direction follow from the flow rule and the definition of r.",
)
TUBE_RELEASE = _own("Elastic release of a bent tube", "Moment over a ring section with an elastic core.")
EDGE_PATH = _own("Path of the edge of a strip", "The edge turns about the bend line while the strip moves on.")
LEVELLER = _own(
    "Sheet between staggered rolls", "Beam with zero slope at each roll and a moment that changes sign between them."
)
CAN_WORK = _own("Work of backward extrusion", "Strain of the reduction times the volume that flows into the wall.")
HECKEL = _own("Fit of the line of Heckel", "Least squares through the logarithm of the open share over the pressure.")
POWDER_REVIEW = Source(
    title="Review of compaction equations, Powders 3 (1), article 8",
    publisher="MDPI",
    year=2024,
    license_status="method_cited",
    section="Equations 5 and 6",
    url="https://www.mdpi.com/2674-0516/3/1/8",
    note="Read for the form of the equation. Its tables of constants are pictures and were not used.",
)
IRON_CE = Source(
    title="Influence of elements on the primary crystal temperature and carbon equivalent of cast iron, "
    "Materials Transactions 60 (9), 1983-1988",
    publisher="Japan Institute of Metals and Materials, T. Kanno, Y. Iwami, I. Kang",
    year=2019,
    license_status="method_cited",
    section="Abstract and introduction",
    url="https://doi.org/10.2320/matertrans.F-M2019829",
    note="Read for all three equations; it cites Heller and Jungbluth (1955) for the degree of saturation.",
)
WALL_HEAT = _own("Heat loss of a thin wall", "Even temperature over the wall and a constant heat transfer coefficient.")
TRZASKA = Source(
    title="Calculation of critical temperatures by empirical formulae, Archives of Metallurgy and Materials 61 (2)",
    publisher="Polish Academy of Sciences, J. Trzaska",
    year=2016,
    license_status="method_cited",
    section="Tables 1, 4 and 5",
    url="https://journals.pan.pl/dlibra/publication/106773/edition/92470/content",
    note="Read as extracted text for the coefficients of Ac1, its range and its standard error (15.6 °C, 500 steels). "
    "Its equation for Ac3 is not used, because a footnote to the carbon term is damaged in the text.",
)
AC3_TABLE = Source(
    title="Ac3 and Ms equations of steels, ISIJ International 57 (12), ISIJINT-2017-212",
    publisher="Iron and Steel Institute of Japan",
    year=2017,
    license_status="method_cited",
    section="Table 1, equations of Andrews (1965) and Hougardy (1984)",
    url="https://www.jstage.jst.go.jp/article/isijinternational/57/12/57_ISIJINT-2017-212/_article",
    note="Read for the equations as this paper prints them; the first papers were not seen.",
)
TEMPER_JP = Source(
    title="Hardness of tempered martensite and the diffusion of carbon, ISIJ International 64 (10), ISIJINT-2024-140",
    publisher="Iron and Steel Institute of Japan",
    year=2024,
    license_status="method_cited",
    section="Equations 4, 9, 10 and 11 and the conclusions",
    url="https://www.jstage.jst.go.jp/article/isijinternational/64/10/64_ISIJINT-2024-140/_article/-char/en",
    note="Read for the hardness before tempering, the softening curve and the activation energies of three kinds of steel.",
)
PARABOLA = _own("Growth of a layer by diffusion", "Square root of time, with a constant that follows Arrhenius' law.")
PROFILES = _own("Means of regular profiles", "Integrals of the distance from the mean line over one mark.")


# --- hobbing chips, thread rolling, gun drills, beams, tapers, fine blanking, hot rolling, carbon potential, handling ---

HOBBING_EQ = Source(
    title="Knowledge-based process design of gear hobbing with radial infeed, Gear Technology, September/October 2021",
    publisher="American Gear Manufacturers Association, authors from WZL, RWTH Aachen University",
    year=2021,
    license_status="method_cited",
    section="Equation 1 (B. Hoffmeister, dissertation, RWTH Aachen 1970) and figure 5",
    url="https://ik.imagekit.io/agmamedia/gt/issues/0921x/radial-infeed.pdf",
    note="Read on the page itself. The dissertation was not seen. The article names a gear and a hob for which a feed "
    "of 1.95 mm gives 0.2 mm; its cutting depth is not printed, and 7.5 to 8 mm reproduces the value.",
)
THREAD_ROLLING = Source(
    title="The rolling pressure of the flat die type thread rolling machine, Bulletin of JSME 2 (7), 495-499",
    publisher="Japan Society of Mechanical Engineers, I. Yoshimoto",
    year=1959,
    license_status="method_cited",
    section="Equations 2 to 18, figures 8 and 9",
    url="https://www.jstage.jst.go.jp/article/jsme1958/2/7/2_7_495/_article",
    note="Read on the page itself. The example, a thread of 1 1/4 inch, is used as a verification case. The author calls "
    "the result a first approximation: near the peak it lies about a third above the test.",
)
COOLANT = _own(
    "Coolant for a deep hole drill",
    "Speed in the flute times its section; friction and entry loss in the duct; heat of the cut carried off.",
)
GAUSSIAN = _own(
    "Focus of a Gaussian beam", "Paraxial beam with the beam quality M²; edge of the beam at 1/e² of the peak."
)
TAPER_SEAT = _own(
    "Growth of two rotating rings",
    "Thin rings of the same material in plane stress; the difference of their growth eats up the interference.",
)
FINE_RATIOS = Source(
    title="Optimization of mold for fineblanking forming of sector gear for recliner",
    publisher="Journal of the Korean Society of Power Mechanical Engineering 15 (6), 53-58",
    year=2011,
    license_status="method_cited",
    section="Table 2, test plan",
    url="https://www.koreascience.or.kr/article/JAKO201111436233039.pdf",
    note="Read as extracted text only for the standard share of 30 % for both the holder and the counter punch.",
)
SHEAR_LOAD = _own("Shearing force", "Shear strength times perimeter times thickness.")
CUT_EDGE = _own("Shape of a sheared edge", "Triangle between the punch edge, the die edge and the crack.")
ZENER = Source(
    title="Modelling of flow stress and prediction of workability by processing map for hot compression of 43CrNi steel, "
    "ISIJ International 57 (3)",
    publisher="Iron and Steel Institute of Japan",
    year=2017,
    license_status="method_cited",
    section="Equations 12 to 15 and 17",
    url="https://www.jstage.jst.go.jp/article/isijinternational/57/3/57_ISIJINT-2016-306/_html",
    note="Read for the law with the hyperbolic sine and for its constants of one steel, used in a verification case.",
)
STICKING_ROLL = _own(
    "Hot rolling with sticking friction (assumptions of R. B. Sims)",
    "Balance of a slice with small angles; the pressure rises from both ends to the neutral point. Integrated here.",
)
DURHAM = Source(
    title="Rolling mill roll design, thesis",
    publisher="Durham University, Limei Jing",
    year=2001,
    license_status="method_cited",
    section="Chapter 3 and the worked example",
    url="https://etheses.durham.ac.uk/id/eprint/3959/",
    note="Read as extracted text for the form of the result: P = w·l·Q·S and M = 2·R·R'·w·Q_g·S. Its geometry factors "
    "are read from charts and were not used: for its example it reads 1.1, where the integral used here gives 0.93.",
)
FORWARD_WORK = _own(
    "Work balance of forward extrusion",
    "Ideal strain, friction on the cone, shear at both ends of the cone (after E. Siebel) and friction in the container.",
)
WPI_CARBON = Source(
    title="Fundamentals of mass transfer in gas carburizing, doctoral thesis",
    publisher="Worcester Polytechnic Institute, O. Karabelchtchikova",
    year=2007,
    license_status="method_cited",
    section="Equations 7 and 9, free energies of H₂O and CO₂, table 2",
    url="https://digital.wpi.edu/downloads/vq27zn50f",
    note="Read as extracted text for the carbon activity of both reactions; the activity of 0.27 that it gives for an "
    "endothermic gas at 925 °C is used as a verification case.",
)
PROBE_PATENT = Source(
    title="Systems and methods for controlling the activity of carbon in heat treating atmospheres, US patent 6591215",
    publisher="United States Patent and Trademark Office",
    year=2003,
    license_status="method_cited",
    section="Equations 1 and 23",
    url="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6591215",
    note="Read as extracted text for the voltage of the probe over carbon, carbon monoxide and temperature. Compared "
    "with the free energies of the thesis above: both agree within about 10 % in the carbon activity.",
)
MIT_HANDLING = Source(
    title="2.810 Manufacturing Processes and Systems, homework 4 solutions: sheet metal forming",
    publisher="Massachusetts Institute of Technology",
    year=2015,
    license_status="method_cited",
    section="Problem 2, part c, with equation 9.22 of Boothroyd",
    url="https://web.mit.edu/2.810/www/files/homeworks/2015_homeworks/sol/hw4-sheet-forming-solutions-2015.pdf",
    note="Read on the page itself. The equation is for centimetres, as the cost equations around it; the solution puts "
    "4 and 1 INCHES into it, so its 4.35 s belong to a part of 4 by 1 cm.",
)
POLGAR = Source(
    title="Simplified time estimation booklet for basic machining operations",
    publisher="Massachusetts Institute of Technology, K. C. Polgar, T. G. Gutowski, G. W. Wentworth",
    year=1996,
    license_status="method_cited",
    section="Tables of part fixturing time, pages 5 to 22",
    url="https://web.mit.edu/course/2/2.810/www/files/readings/Polgar_TimeEstimation.pdf",
    note="Read on the scanned pages. The tables are for small parts in a model shop; weights in pounds, times in minutes.",
)
PRESS_CYCLE = _own(
    "Time of a bent part", "Handling once, one stroke for each bend, turns between the bends, shared set-up."
)


# --- drill geometry, flash land, pouring time, heat treating times ---

AUDY_DRILL = Source(
    title="A study of coatings on experimental thrust and torque in drilling, Annals of the Faculty of Engineering "
    "Hunedoara, tome VII, fascicule 1",
    publisher="Faculty of Engineering Hunedoara, J. Audy, Edith Cowan University",
    year=2009,
    license_status="method_cited",
    section="Equations 4, 6 and 7, the ranges above them, and figure 2",
    url="https://annals.fih.upt.ro/pdf-full/2009/ANNALS-2009-1-04.pdf",
    note="Read on the page itself. The equations were fitted to 729 computed cases per drill, not to tests. The paper "
    "gives forces without units; newton and newton millimetre are the only units that give sensible values. Over all 729 cases equations 4 and 6 "
    "give the mean change of the thrust that the paper states (16 %); equations 5 and 7 give +6 % for the torque where "
    "the paper states -17.3 %, so one of the two is misprinted. Equation 5 is the one that gives too little torque for "
    "the cutting forces in the paper's own table 5, and it is left out.",
)
FLASH_LAND = Source(
    title="Application of regression method for determining the die land dimensions based on data from industry, "
    "FME Transactions 45 (4), 590-596",
    publisher="University of Belgrade, V. Marinković and P. Janković",
    year=2017,
    license_status="method_cited",
    section="Equations 5, 6 and 10, figure 3 and the case study",
    url="https://simlab.mas.bg.ac.rs/_media/istrazivanje/fme/vol45/4/20_vmarinkovic_et_al.pdf",
    note="Read on the page itself. The case study of the paper is used as a verification case. Figure 3 shows about "
    "forty parts with their degree of shape complexity.",
)
FLASH_RING = _own(
    "Flash as a ring around the part", "Section of the land and of the gutter times the circumference at each of them."
)
GATING_DESIGN = Source(
    title="Gating system design",
    publisher="Sanfoundry",
    license_status="cite_only",
    section="Pouring time, castings above 450 kg and up to 1000 kg",
    url="https://www.sanfoundry.com/gating-system-design/",
    note="Rule for intricate castings above 450 kg with the wall thickness under the root, and its factors. The lecture notes "
    "leave the thickness out and print 1.4 for walls of 20 to 40 mm. With the thickness the rule joins that for lighter castings.",
)
POURING_TIME = Source(
    title="Lecture notes on casting: gating system design",
    publisher="Veer Surendra Sai University of Technology, Burla",
    year=2015,
    license_status="method_cited",
    section="Pouring time and choke area, pages 18 and 19",
    url="https://www.vssut.ac.in/lecture_notes/lecture1429093331.pdf",
    note="Read on the page itself. The choke area is printed with 1 over the root, where the mass over the root is "
    "meant. The notes carry no date; the year is that of the file.",
)
MIL_STEEL = Source(
    title="MIL-H-6875H, Heat treatment of steel, process for, 1 March 1989",
    publisher="US Department of Defense",
    year=1989,
    license_status="public_domain",
    section="Tables IA, IC, IIA, IIB and III; 3.2.4.4",
    url="https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-H/MIL-H-6875H_21377/",
    note="Tables read on the page images, with amendments 1 (1993) and 2 (1998), which leave them as they are. "
    "Notice 1 of 2 February 1999 cancels the specification.",
)
MIL_ALUMINIUM = Source(
    title="MIL-H-6088G, Heat treatment of aluminum alloys, 1 April 1991",
    publisher="US Department of Defense",
    year=1991,
    license_status="public_domain",
    section="Tables II and IV to VII",
    url="https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-H/MIL-H-6088G_17472/",
    note="Tables read on the page images. Amendment 1 of 1992 changes only the quench of forgings, which are left out "
    "here. Notice 1 of 26 September 1997 cancels the specification.",
)
