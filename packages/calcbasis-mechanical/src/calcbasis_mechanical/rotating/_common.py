"""Shared sources, inputs and relations of the pump, fan, compressor and vacuum calculations (IDs Q-1xxx to Q-9xxx).

Units inside the formulas follow the declared inputs; pressures of gases are absolute unless a name says gauge.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import ATMOSPHERE, PSYCHROLIB, WATER_HEAT, G, bisect, one_of, positive, scope_error, share  # noqa: F401

R_GAS = 8.314462618  # kJ/(kmol·K), CODATA 2018 (exact)
KELVIN = 273.15
M_AIR = 28.9647  # g/mol, dry air
M_WATER = 18.01528  # g/mol


def _own(title: str, note: str) -> Source:
    return Source(title=title, license_status="own_derivation", note=note)


BALANCE = _own(
    "Balances of mass, energy and momentum",
    "Derived from the conservation laws and the definitions of the quantities; no empirical constant is used.",
)
SIMILARITY = _own(
    "Similarity of flow machines",
    "Derived by dimensional analysis: with equal shape and equal flow angles, flow scales with speed and the cube of "
    "the diameter, head with the square of the tip speed, and power with the density as well.",
)
CURVE = _own(
    "Pump and system curves as parabolas",
    "Head that falls and friction that rises with the square of the flow, moved by the similarity laws.",
)
LEAST_SQUARES = _own(
    "Least squares fit of a parabola", "Normal equations of the polynomial fit, solved in scaled variables."
)
IDEAL_GAS = _own(
    "Compression of an ideal gas",
    "Derived from the first and second law with a constant ratio of specific heats; a constant compressibility "
    "factor multiplies the work.",
)
KINEMATICS = _own(
    "Kinematics of the crank drive",
    "Piston travel, swept volume and inertia force of a crank with a connecting rod, the latter to the second order.",
)
ROTATION = _own("Rotation", "Speed at a radius and events per turn follow from the turns per second.")
EULER = _own(
    "Euler equation of turbomachinery",
    "Derived from the moment of momentum of the flow through the impeller and the velocity triangle at its outlet.",
)
SWING = _own(
    "Equation of rotation with a load that follows the square of the speed",
    "Solved in closed form: after the drive fails the speed falls as 1/(1 + t/t_c).",
)
CYCLES = _own(
    "Water balance of a wet well",
    "The time between two starts is the filling time plus the emptying time; it is shortest when the inflow is half "
    "the flow of the pump.",
)
VACUUM = _own(
    "Conductances of a vacuum line",
    "Definition of conductance as gas flow over pressure difference; in series the reciprocals add, side by side the "
    "values.",
)


def standard_pressure(altitude: float) -> float:
    """Pressure of the standard atmosphere in kPa; altitude in m."""
    return ATMOSPHERE * (1.0 - 2.25577e-5 * altitude) ** 5.2559


def altitude_input(description: str) -> Param:
    return Param("altitude", description, unit="m", symbol="Z", required=False, hard_min=-500.0, hard_max=11000.0)


def site_pressure(calc_id: str, v, ctx) -> float:
    """Atmospheric pressure in kPa from atmospheric_pressure, the altitude or the standard value."""
    if v["atmospheric_pressure"] is not None and v["altitude"] is not None:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give atmospheric_pressure or altitude, not both.",
            hint="The altitude only serves to estimate the pressure.",
        )
    if v["altitude"] is not None:
        return standard_pressure(v["altitude"])
    if v["atmospheric_pressure"] is None:
        ctx.default_used("atmospheric_pressure", ATMOSPHERE, "kPa", "standard atmosphere at sea level")
        return ATMOSPHERE
    return v["atmospheric_pressure"]


ATMOSPHERIC_PRESSURE = positive(
    "atmospheric_pressure",
    "Atmospheric pressure at the site. Without it and without the altitude 101.325 kPa is used.",
    "kPa",
    "p_a",
    required=False,
)


def circle(diameter_mm: float) -> float:
    """Area in m² of a circle; diameter in mm."""
    return math.pi / 4.0 * (diameter_mm / 1000.0) ** 2


def isentropic_exponent(k: float) -> float:
    return (k - 1.0) / k


HEAT_RATIO = Param(
    "heat_capacity_ratio",
    "Ratio of the specific heats cp/cv of the gas at the mean temperature (1.4 for air).",
    symbol="k",
    hard_min=1.0,
    hard_min_exclusive=True,
    hard_max=1.7,
)


def ordered(calc_id: str, low: float, high: float) -> None:
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the discharge pressure must be above the suction pressure.",
            hint="Give both as absolute pressures.",
        )


WATER = Source(
    title="Density and vapour pressure of water, as implemented in mechanical/P-122",
    license_status="method_cited",
    note="Kell's equation for the density and IAPWS-IF97 for the vapour pressure; see the sources there.",
)


LINE = _own(
    "Hydraulic grade line",
    "Derived from the energy balance of a pipeline with an even loss per length between points of the ground profile.",
)
START = _own(
    "Equation of rotation during a start",
    "Solved in closed form for a constant torque of the motor and a load that follows the square of the speed.",
)
AIR_CUSHION = _own(
    "Gas cushion of a pressure tank",
    "Derived from the law of Boyle: the gas keeps its temperature between the two switching pressures.",
)
STEAM_IN_GAS = _own(
    "Water vapour in a compressed gas",
    "Derived from Dalton's law: the gas holds water up to the vapour pressure at its temperature; the rest condenses.",
)
MIXING = _own(
    "Pressure after volumes are connected",
    "Derived from the balance of mass and energy of ideal gases with equal specific heats in vessels without heat loss.",
)
SCREW = _own(
    "Compression with a fixed built-in volume ratio",
    "Derived from a compression without heat loss to the built-in volume, followed by the equalization with the line at constant volume.",
)
SOUND = _own(
    "Addition and spreading of sound",
    "Derived from the sum of the intensities of independent sources and the spreading of a point source over a sphere or a part of it.",
)
DUCT = _own(
    "Friction in ducts",
    "Darcy-Weisbach equation with the hydraulic diameter, solved for the size; the friction factor is that of mechanical/P-303.",
)


PRESENT_VALUE = _own(
    "Present value of yearly payments",
    "Sum of a geometric series: each payment is divided by the interest that has run until it falls due.",
)
VALVE = _own(
    "Flow coefficient of a valve",
    "Definition of Kv as the flow of water in m³/h at 1 bar of pressure drop, and of an equal percentage characteristic.",
)
VACUUM_TIME = _own(
    "Balance of gas in a vessel that is pumped down",
    "Linear differential equation for the pressure with a constant pumping speed and a constant leak, solved in closed form.",
)
MOLECULAR = _own(
    "Leak rates of different gases",
    "In free molecular flow the leak rate follows the mean speed of the molecules, the inverse root of the molar mass.",
)
SLIP = _own(
    "Power balance of a slip drive",
    "Equal torque on both sides, so the share of the power lost is the slip; the largest loss follows from its derivative.",
)
WEAR = _own(
    "Least cost of overhaul and wear",
    "The cost per hour is the overhaul spread over its interval plus the mean loss by a linear wear; its least value follows from the derivative.",
)


def annuity(interest: float, growth: float, years: float) -> float:
    """Sum of [(1 + growth)/(1 + interest)]^j for j = 1 to years."""
    x = (1.0 + growth) / (1.0 + interest)
    return sum(x**j for j in range(1, round(years) + 1))


FLUID_COLUMN = _own(
    "Acceleration of a rigid liquid column",
    "Newton's law for the liquid in the suction line, with the flow that the plungers ask for at each crank angle.",
)
SLIP_FLOW = _own(
    "Slip through the gaps of a rotary pump",
    "In narrow gaps a laminar flow grows with pressure over viscosity and a turbulent one with the root of the pressure.",
)
REGAIN = _own(
    "Static regain",
    "Energy balance of the air behind a branch: part of the velocity pressure that is given up returns as static pressure.",
)
INDICATED = _own(
    "Indicated power",
    "Work of the mean effective pressure over the stroke, added over the working ends of the cylinders.",
)
DISSOLVED = _own(
    "Gas that leaves a liquid at lower pressure",
    "Henry's law and Dalton's law for a liquid that is saturated with gas at the pressure of its source.",
)
SQUARE_TORQUE = _own(
    "Load with square torque on a converter",
    "Similarity laws for the load; constant flux up to the rated frequency and constant voltage above it for the motor.",
)


CURVE_SHAPE = _own(
    "Shape of a head curve",
    "Straight lines between the points of the curve; where the head rises with the flow, one head belongs to two flows.",
)
ERROR_PROPAGATION = _own(
    "Propagation of independent errors",
    "First order series of the measured result; independent relative errors add as the root of the sum of squares.",
)
VORTEX = _own(
    "Free vortex behind an impeller",
    "Without friction the moment of the swirl stays constant, so the swirl velocity falls with one over the radius.",
)
GAP_FLOW = _own(
    "Flow through a narrow ring gap",
    "The pressure difference pays for the entry, the wall friction over the length and the lost velocity at the exit.",
)
BULK = _own(
    "Compression of a liquid with a constant bulk modulus",
    "The density grows with the exponential of the pressure rise over the bulk modulus.",
)
SONIC = _own(
    "Sonic flow through a passage",
    "Energy and continuity equation of an ideal gas at Mach number one; in a turning passage the relative velocity and "
    "the constant rothalpy take the place of the absolute values.",
)
VALVE_WORK = _own(
    "Pressure loss of a compressor valve over the stroke",
    "The loss grows with the square of the gas velocity, which follows the piston; it is averaged over the volume.",
)
LOAD_SHARING = _own(
    "Machines that share a demand in a fixed order",
    "Each machine fills up before the next starts; the last one runs at part load with a straight power line.",
)
DALTON = _own(
    "Gas and vapour in a condenser",
    "Dalton's law: the vapour that leaves with the gas has the vapour pressure at the outlet temperature.",
)


MEI = Source(
    title="Commission Regulation (EU) No 547/2012: ecodesign requirements for water pumps",
    publisher="European Union",
    year=2012,
    section="Article 2, Annexes I to III",
    license_status="open_license",
    url="https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32012R0547",
    note="Formula for the least efficiency at the best point, the factors 0.947 and 0.985 and the table of C values, "
    "read in the Official Journal text.",
)
DOE_COMPRESSORS = Source(
    title="10 CFR 431.345: energy conservation standards for compressors",
    publisher="U.S. Department of Energy",
    year=2025,
    section="Table 1",
    license_status="public_domain",
    url="https://www.ecfr.gov/current/title-10/chapter-II/subchapter-D/part-431/subpart-T/section-431.345",
    note="Reference curves, loss factors d and scope for compressors made from 10 January 2025.",
)
EPA_DUCTS = Source(
    title="EPA air pollution control cost manual, section 2, chapter 1: hoods, ductwork and stacks",
    publisher="U.S. Environmental Protection Agency",
    year=2002,
    section="Tables 1.1, 1.3 and 1.4, Eq. 1.22 to 1.34",
    license_status="public_domain",
    url="https://www.epa.gov/sites/default/files/2020-07/documents/cs2ch1.pdf",
    note="Flow equations and loss factors of hoods, least transport velocities, exit velocity and height of stacks. The "
    "draft is derived here from the hydrostatics of an ideal gas: the factor 0.034 printed in Eq. 1.35 belongs to "
    "metres and kelvins, not to the feet and degrees Rankine of that equation.",
)
MOTOR_LOAD = Source(
    title="Determining electric motor load and efficiency (fact sheet)",
    publisher="U.S. Department of Energy, Motor Challenge",
    license_status="public_domain",
    section="Eq. 1 to 6",
    url="https://www.energy.gov/sites/prod/files/2014/04/f15/10097517.pdf",
    note="Load from input power, from line current and from slip with the correction for the voltage.",
)
LEYBOLD = Source(
    title="Fundamentals of vacuum technology",
    publisher="Leybold",
    license_status="method_cited",
    section="Eq. 1.26 and 2.2 to 2.4",
    url="https://www3.nd.edu/~wzech/Resources_LEYBOLD_FUNDAMENTALS.pdf",
    note="Knudsen's term between molecular and laminar flow, and the condition for vapour in a pump with gas ballast.",
)
KINETIC = _own(
    "Kinetic theory of gases",
    "Mean speed of the molecules √(8·R·T/(π·M)); long pipe in free molecular flow π·d³·v/(12·L), opening A·v/4, and "
    "laminar flow after Poiseuille π·d⁴·p/(128·μ·L).",
)
OUTGASSING = _own(
    "Balance of gas released by the walls",
    "The pressure is the gas load over the pumping speed; the released gas falls with a power of the time.",
)
SHROUDS = _own(
    "Pressure on the shrouds of an impeller",
    "Integral of the pressure in the side gaps, where the liquid turns with a constant share of the speed.",
)
GAS_MIXTURE = _own(
    "Mixture of ideal gases",
    "Molar mass and heat capacity add with the mole fractions; pseudocritical values are mole averages (Kay's rule).",
)
LOAD_PROFILE = _own(
    "Energy over a load profile",
    "Sum of power times hours over the operating states; the power follows from flow, head and the efficiencies.",
)


STEAM_TABLES = Source(
    title="Water and steam (IAPWS-IF97), as implemented in mechanical/P-123",
    license_status="method_cited",
    url="http://www.iapws.org/relguide/IF97-Rev.html",
    note="Enthalpy, entropy and volume from regions 1 and 2 and the saturation line; see the sources there.",
)
CONTINUITY = _own(
    "Continuity and swept volume",
    "The flow is the volume swept per turn or stroke times the speed; in a gap it is velocity times free area.",
)
DRUM = _own(
    "Balance of the axial thrust by a drum",
    "Pressure difference times the ring area of the drum against the thrust; the leak follows the gap flow of "
    "mechanical/Q-3009.",
)
HYDROSTATICS = _own("Hydrostatics", "The pressure in a riser falls by density times gravity per metre of height.")
CAVITATION = _own(
    "Thoma number",
    "Ratio of the net positive suction head to the head; equal values give similar cavitation at equal shape.",
)
ORIFICE = _own(
    "Flow through a small orifice",
    "Velocity from the energy balance, times area and flow coefficient.",
)
VAPOUR_CYCLE = _own(
    "Vapour compression cycle",
    "Energy balances of evaporator, compressor and condenser with the enthalpies at their inlets and outlets.",
)
UNBALANCE = _own(
    "Loads of a rotating machine on its base",
    "Weight, torque reaction of drive and machine, and the centrifugal force of a permissible unbalance e·ω = G.",
)


JET_PUMP = Source(
    title="NASA TN D-6453: FORTRAN programs for the design of liquid-to-liquid jet pumps",
    publisher="National Aeronautics and Space Administration",
    year=1971,
    section="Equations (1) to (10), program I",
    license_status="public_domain",
    url="https://ntrs.nasa.gov/citations/19710021919",
    note="Head ratio, nozzle area and least suction pressure, read on the printed pages 3 to 5; the sample problem of "
    "program I is a verification case.",
)
FAN_RULE = Source(
    title="Commission Regulation (EU) 2024/1834: ecodesign requirements for fans",
    publisher="European Union",
    year=2024,
    section="Annex II point 1 and Table 1, Annex III point 8",
    license_status="open_license",
    url="https://eur-lex.europa.eu/eli/reg/2024/1834/oj",
    note="Least efficiency and grades that apply from 24 July 2026, read in the Official Journal text.",
)
NOISE_MANUAL = Source(
    title="UFC 3-450-01: noise and vibration control",
    publisher="U.S. Department of Defense",
    year=2022,
    section="Appendix B, sections B-11 to B-13 and B-16",
    license_status="public_domain",
    url="https://www.wbdg.org/FFC/DOD/UFC/ufc_3_450_01_2022.pdf",
    note="Levels and octave band corrections, read on the printed pages. Its conversion of 7.46 kW per hp is a misprint "
    "for 0.746 and is not used.",
)
ROOM_SOUND = _own(
    "Sound in a room",
    "Direct sound that spreads over a part of a sphere plus an even diffuse field, whose power is absorbed by the "
    "surfaces after the first reflection.",
)
JET_FORCE = _own(
    "Momentum balance", "Pressure times area plus the change of the momentum flow is the force on the part."
)
ACOUSTIC_PIPE = _own(
    "Standing waves in a pipe",
    "Wave equation of a gas column with open or closed ends, and two volumes joined by a tube as spring and mass.",
)
AIR_CYCLE = _own(
    "Air refrigeration cycle",
    "Compression, cooling and expansion of an ideal gas with isentropic efficiencies.",
)
LEVER = _own("Lever and work", "Moments about the pivot, and the work per stroke times the strokes per time.")

HORSEPOWER = 0.745699872  # kW


def octave_levels(overall: float, corrections) -> dict:
    """Octave band levels as outputs level_31 to level_8000 from an overall level and what to subtract."""
    return {f"level_{band}": overall - c for band, c in zip(OCTAVES, corrections, strict=True)}


OCTAVES = (31, 63, 125, 250, 500, 1000, 2000, 4000, 8000)


SLURRY_TRAIN = _own(
    "Pumps in series",
    "Each pump adds density times gravity times its head to the pressure that arrives; the last casing carries the sum.",
)
PRESSURE_FORCE = _own(
    "Balance of the axial forces on a pump rotor",
    "Pressure difference times ring area for each impeller, weight less buoyancy, and the axial momentum of the inflow.",
)
HEAT_BALANCE = _own("Heat balance of a liquid stream", "The lost power warms the liquid that carries it away.")
FILLING = _own(
    "Pump that fills an empty pipeline",
    "At every position of the water front the head of the pump equals the height and the friction reached so far; the "
    "time follows from the volume over the flow.",
)
GAS_NETWORK = _own(
    "Compressors on one gas line",
    "Machines side by side share suction and discharge pressure; in a gas line the difference of the squares of the "
    "pressures grows with the square of the flow.",
)
COMPRESSIBLE_VORTEX = _own(
    "Free vortex of a gas between parallel walls",
    "Constant moment of the swirl, continuity and constant total temperature of an ideal gas.",
)
CLEARANCE_CYCLE = _own(
    "Cycle of a piston compressor with clearance",
    "Compression and expansion along p·V^n between two constant pressures; the enclosed area is the indicated work.",
)
FLYWHEEL = _own(
    "Energy swing over one turn",
    "The motor gives a constant torque; the difference to the work of the pistons is stored in the rotating masses.",
)


def cycle_volumes(clearance: float, ratio: float, compression: float, expansion: float) -> tuple[float, float]:
    """Volumes over the swept volume at which the discharge and the suction valve open."""
    return (1.0 + clearance) * ratio ** (-1.0 / compression), clearance * ratio ** (1.0 / expansion)


def path_work(p: float, start: float, end: float, n: float) -> float:
    """Work p·V^n takes in from volume start (pressure p) to end; positive when the gas is compressed."""
    if abs(n - 1.0) < 1e-9:
        return p * start * math.log(start / end)
    return p * start / (n - 1.0) * ((start / end) ** (n - 1.0) - 1.0)


def between(rows, x: float, name: str) -> float:
    """Linear interpolation of the column name over the column flow."""
    i = next((i for i, r in enumerate(rows[1:]) if r["flow"] >= x), len(rows) - 2)
    a, b = rows[i], rows[i + 1]
    return a[name] + (x - a["flow"]) / (b["flow"] - a["flow"]) * (b[name] - a[name])


RAM_CYCLE = _own(
    "Cycle of a hydraulic ram",
    "Water column that speeds up against its own friction, then slows down in steps while it feeds the delivery pipe.",
)
SCHULTZ = Source(
    title="Polytropic analysis of centrifugal compressors",
    publisher="American Society of Mechanical Engineers",
    year=1962,
    section="Polytropic work factor",
    license_status="citation_only",
    note="J. M. Schultz, Journal of Engineering for Power. The equations were read as restated in M. S. Evans and S. Huble, "
    "Centrifugal compressor performance: making enlightened analysis decisions, Texas A&M University, 2017, equations "
    "(3) to (10): https://oaktrust.library.tamu.edu/bitstream/1969.1/166782/1/11_Evans.pdf",
)
BOTROS = Source(
    title="A new approach to designing centrifugal compressor surge control systems",
    publisher="Texas A&M University",
    section="Inertia number, table 6",
    license_status="citation_only",
    url="https://oaktrust.library.tamu.edu/bitstream/1969.1/162142/1/T12.pdf",
    note="K. Botros, J. Grose and S. Hill. Limits of 30 and 100 for the inertia number; station 8 of table 6 is a "
    "verification case.",
)
COASTDOWN = _own(
    "Coastdown of a compressor after a trip",
    "The rotor gives its energy to the gas; the power falls with the cube of the speed and the surge head with its square.",
)
NASA_SP36 = Source(
    title="NASA SP-36: Aerodynamic design of axial-flow compressors",
    publisher="National Aeronautics and Space Administration",
    year=1965,
    section="Equations (54) and (266)",
    license_status="public_domain",
    url="https://ntrs.nasa.gov/citations/19650013744",
    note="Diffusion factor, read on the printed page 203, and its limit of about 0.6 for the blades tested.",
)
RECYCLE = _own("Mass and heat balance of a recycle line", "The machine moves the net flow and the flow that goes back.")
VANE_CELL = _own(
    "Cell between two vanes of an eccentric rotor",
    "Area between rotor and cylinder over the angle between two vanes, integrated without simplification.",
)
RESONANCE = _own("Resonance diagram", "Speeds at which a multiple of the shaft speed meets a natural frequency.")
BLADE_LOAD = _own(
    "Fan blade under centrifugal load",
    "The blade is a flat strip between two plates; its own mass times the centrifugal acceleration bends it.",
)
RADIAL_THRUST = Source(
    title="Radial thrust",
    publisher="KSB, Centrifugal Pump Lexicon",
    section="Radial force on the impeller",
    license_status="citation_only",
    url="https://ksb.com/en-global/centrifugal-pump-lexicon/article/radial-thrust-1115816",
    note="Force from the head, the outer diameter and the outlet width with a coefficient. For pumps with a vaned "
    "diffuser 0.09 is the upper estimate; for volutes the page only has a chart, so the user enters the value.",
)
OVERHANG_BEAM = _own(
    "Shaft with an overhung impeller", "Beam on two bearings with a load beyond one of them, by the energy method."
)
SLURRY = _own(
    "Mixture of solids and liquid in a pump",
    "Mass balance of the mixture; the pump gives less head of mixture than of water, and the power follows from both ratios.",
)
HOUSING_HEAT = _own(
    "Heat balance of a bearing housing",
    "Heat made or conducted in equals heat to the air plus heat to the cooling water.",
)
DAMPENER = Source(
    title="Sizing pulsation dampeners for reciprocating pumps",
    publisher="Pumps & Systems",
    section="Dampener volume from the pump constant",
    license_status="citation_only",
    url="https://www.pumpsandsystems.com/sizing-pulsation-dampeners-reciprocating-pumps",
    note="Constants of 1.5, 2 and 7 for one, two and three cylinders, correction for temperature and pressure. Its "
    "example with three cylinders is a verification case.",
)
PUMP_AS_TURBINE = Source(
    title="Using a statistical-numerical procedure for the selection of pumps running as turbines to be applied in water pipelines: study cases",
    publisher="Journal of Sustainable Development of Energy, Water and Environment Systems",
    year=2018,
    section="Equations (1) to (5), tables 2 and 4",
    license_status="citation_only",
    url="https://hrcak.srce.hr/file/295885",
    note="S. Barbarelli, M. Amelio and G. Florio, volume 6, issue 2, pages 323 to 340. Fits to tested pumps with specific speeds of 10 to 70; head within "
    "about 20 % and flow within about 15 %. Its two site examples are verification cases within 3 %.",
)
STORAGE = _own(
    "Storage between a varying inflow and pumps",
    "The volume changes by inflow less pumped flow; pumps start and stop at fixed volumes.",
)
JET_MIXING = _own(
    "Momentum balance of a jet that mixes in a tube",
    "Continuity, momentum and energy of a jet and the air around it in a tube of constant area.",
)
MOTOR_LOSSES = _own(
    "Two-part loss model of a motor",
    "Losses are a constant part plus a part that grows with the square of the load.",
)
STAGE_LIMITS = _own(
    "Head per stage of a multistage machine",
    "The specific speed and the tip speed each limit the head of a stage; the stages share the head equally.",
)
STODOLA = _own(
    "Slip after Stodola",
    "The eddy in a blade passage turns against the impeller; its speed at the outlet is taken over half the width of the passage.",
)
SLIP_NASA = Source(
    title="NASA TP-2199: Computer code for off-design performance analysis of radial-inflow turbines with rotor blade sweep",
    publisher="NASA",
    section="Equations (B71) to (B73)",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19830024536",
    note="Wiesner's correlation with its radius limit, with blade angles from the radial direction, and Stanitz's 1 − 1.98/Z "
    "for radial blades. NASA CR-195454, equations (4) to (7), prints the same.",
)
ROTATING_FLOW = Source(
    title="Rotating Flow",
    publisher="P. R. N. Childs, Elsevier",
    section="Chapter 5, equations 5.4 to 5.9, examples 5.1 and 5.2",
    license_status="citation_only",
    note="Moment coefficients of Daily and Nece (1960) for one face of a disc in a housing. Both examples are verification cases.",
)
DISC_NASA = Source(
    title="NASA TN D-6729: Analytical correlation of centrifugal compressor design geometry for maximum efficiency with specific speed",
    publisher="NASA",
    section="Equations (6), (B35) and (B37)",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19720011352",
    note="Loss of the back face of a compressor impeller, 0.01356·ρ·u³·D²/Re^0.2, given for comparison.",
)
TRASHRACK = Source(
    title="Calculation of the head loss on a water intake trashrack",
    publisher="INRAE and OFB, Cassiopée",
    section="Conventional trashrack, formula of Raynal et al. (2012)",
    license_status="citation_only",
    url="https://cassiopee.g-eau.fr/assets/docs/en/calculators/devalaison/grille.html",
    note="Coefficient from the blocked share, the bar shape and the angle. Raynal et al., La Houille Blanche 3 (2015), "
    "pages 31 to 36, gives the same exponent and shape coefficients and counts the angle from the floor.",
)
EQUIVALENT_DUCT = Source(
    title="Equivalent diameter of rectangular and flat oval ducts",
    publisher="The Engineering ToolBox",
    section="Formulas of Huebscher and of Heyt and Diaz",
    license_status="citation_only",
    url="https://engineeringtoolbox.com/equivalent-diameter-d_205.html",
    note="The round duct with the same loss at the same flow. Its duct of 300 mm by 500 mm is a verification case. Area and "
    "perimeter of the oval follow here from its two half circles and flat sides.",
)
DUCT_LEAKAGE = Source(
    title="Ventilation information papers and webinars on ductwork airtightness",
    publisher="AIVC, INIVE and TightVent Europe",
    section="VIP 40, table 1; webinar of 25 April 2019, limits at 400 Pa",
    license_status="citation_only",
    url="https://www.aivc.org/sites/default/files/AIVC%20VIP%20no.40%20-DE.pdf",
    note="Limits of classes A to D as a coefficient times pressure to the power 0.65. The limits at 400 Pa are verification cases.",
)
LEAKAGE_US = Source(
    title="ASHRAE Handbook, HVAC Systems and Equipment, chapter 19: Duct construction",
    publisher="ASHRAE",
    year=2020,
    section="Definition of the leakage class",
    license_status="citation_only",
    url="https://handbook.ashrae.org/Handbooks/S20/IP/s20_ch19/s20_ch19_ip.aspx",
    note="Cubic feet per minute from 100 square feet of duct at 1 inch of water, with pressure to the power 0.65.",
)
GREITZER = Source(
    title="NASA CR-191625: Active stabilization to prevent surge in centrifugal compression systems",
    publisher="NASA",
    section="Definition of the B parameter",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19930009673",
    note="B = u/(2·a)·√(V/(A·L)), after Greitzer.",
)
SURGE_MODEL = _own(
    "Small disturbances of a compressor, plenum and throttle",
    "Momentum of the gas in the duct and mass balance of the plenum, linearised about the working point.",
)
LEYBOLD_ROOTS = Source(
    title="Fundamentals of vacuum technology",
    publisher="Leybold",
    license_status="method_cited",
    section="Section 2.1.3.1, equations 2.5 to 2.21 and table 2.3",
    url="https://www3.nd.edu/~wzech/Resources_LEYBOLD_FUNDAMENTALS.pdf",
    note="Roots pump with a backing pump. Rows of table 2.3 are verification cases within the rounding of the table.",
)
RADIAL_TURBINE = _own(
    "Radial inflow turbine with radial blades",
    "Euler's equation without swirl at the outlet, ideal gas, and the definitions of velocity ratio and specific speed. "
    "NASA TN D-8164 uses the same quantities.",
)
RATED_POINT = _own(
    "Rated point and operating point of a pump",
    "System curve as static head plus a square law, pump curve as a parabola through the shut-off head and one point.",
)
INDUCER = Source(
    title="NASA SP-8052: Liquid rocket engine turbopump inducers",
    publisher="NASA",
    year=1971,
    section="Equations (2) to (8) and (62) to (67)",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19710025474",
    note="Brumfield's criterion for the inlet diameter with the best suction performance. The largest suction specific speed "
    "that it prints for a cavitation number is a verification case.",
)
THERMAL_CAVITATION = _own(
    "Heat balance of a cavity",
    "The liquid at the cavity gives the heat of evaporation, cools and lowers the vapour pressure after Clausius and "
    "Clapeyron. NASA SP-8052, equation (14), has the same group of fluid properties.",
)
IMPELLER_EYE = _own(
    "Impeller eye with the least relative velocity",
    "Axial velocity from continuity and blade speed at the tip of the eye; the diameter follows from the minimum of "
    "λ_c·c² + λ_w·w².",
)
TORUS_SHELL = _own(
    "Membrane stress in a cylinder and a torus",
    "Equilibrium of a thin shell under internal pressure; the highest hoop stress of a torus is on its inner side.",
)
AIR_LIFT = _own(
    "Momentum balance of an air lift",
    "Pressure at the foot against the weight of the mixture, wall friction and acceleration of the water by the air.",
)
SLUG_DRIFT = Source(
    title="Hydro-pneumatic conveying of liquid by means of an airlift pump",
    publisher="University of Cape Town, MSc thesis of R. R. Berg",
    year=1988,
    section="Equation 2.33",
    license_status="citation_only",
    url="https://open.uct.ac.za/items/95fb8d5b-206f-4860-b734-f18c46303755",
    note="Drift of gas slugs in a pipe with the coefficients 1.2 and 0.35, after Clark, Zuber and Findlay.",
)
FREE_VORTEX = _own(
    "Axial fan rotor with a free vortex",
    "Euler's equation with equal work at every radius, axial inflow and constant axial velocity; blade lift without drag.",
)
SCREW_ROTORS = _own(
    "Displacement of twin rotors",
    "Area of one lobe space of both rotors times length, lobes and speed.",
)
VOLTAGE_UNBALANCE = Source(
    title="Eliminate voltage unbalance",
    publisher="US Department of Energy, Office of Industrial Technologies",
    year=2000,
    section="Motor Tip Sheet #2",
    license_status="public_domain",
    url="https://nrel.gov/docs/fy00osti/27832.pdf",
    note="NEMA's definition with an example of 462, 463 and 455 V, extra temperature rise of twice the square of the "
    "unbalance in per cent, and half the insulation life for each 10 °C.",
)
STARTING_HEAT = _own(
    "Heat of a motor start",
    "The slip loss in the rotor equals the kinetic energy gained times motor torque over accelerating torque.",
)
UNBALANCE_LIMIT = Source(
    title="Three-Phase Voltage Imbalances",
    publisher="ABB",
    year=2022,
    section="LVD-EOTKN113U-EN Rev. A",
    license_status="citation_only",
    url="https://library.e.abb.com/public/772bbffb5d6f41ffb88fc5d9da927dfd/LVD-EOTKN113U-EN_Three_Phase_Voltage_Imbalance_A.pdf",
    note="Refers to NEMA MG 1, 14.36, for the limit of 5 %.",
)
SPEED_CHANGE = Source(
    title="NASA SP-8107: Turbopump systems for liquid rocket engines",
    publisher="NASA",
    year=1974,
    section="Section 2.2.1.1, equations (5) and (6)",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19750012398",
    note="Suction specific speed and its correction to an inlet without a hub. That it stays the same at another speed is "
    "the similarity of the flow.",
)
IMPELLER_SIZE = _own(
    "Main dimensions of a radial impeller",
    "Euler's equation with a slip factor and a chosen flow coefficient gives the tip speed; continuity gives the width.",
)
VANED_DIFFUSER = Source(
    title="NASA SP-8109: Liquid rocket engine centrifugal flow turbopumps",
    publisher="NASA",
    year=1973,
    section="Section 2.4.1.2.2, figures 25 to 27",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19740020848",
    note="Throat velocity over impeller velocity as a chart, vane inlet angle equal to the flow angle, and cone angles that "
    "normally are 7° to 10°.",
)
DIFFUSER_CHANNEL = _own(
    "Channels of a vaned diffuser",
    "Constant moment of the swirl up to the vanes, continuity in the throats, and a cone with the same areas and length.",
)
ROTATING_STALL = Source(
    title="NASA SP-36: Aerodynamic design of axial-flow compressors",
    publisher="NASA",
    year=1965,
    section="Chapter XI",
    license_status="citation_only",
    url="https://ntrs.nasa.gov/citations/19650013744",
    note="Number and speed of stall zones seen in tests, and blade resonance with the first two harmonics. The frequencies "
    "follow from counting the zones that pass a blade.",
)
EJECTOR = _own(
    "Gas ejector in one dimension",
    "Mass, momentum and energy of two ideal gases that mix at constant pressure, a normal shock and a diffuser.",
)
DUCT_SOUND = Source(
    title="UFC 3-450-01: noise and vibration control",
    publisher="U.S. Department of Defense",
    year=2022,
    section="Appendix C, section C-10.2, tables C-33 and C-36 to C-38",
    license_status="public_domain",
    url="https://www.wbdg.org/FFC/DOD/UFC/ufc_3_450_01_2022.pdf",
    note="Read on the printed pages and compared with the edition of 1995 (TM 5-805-4). Both print 3 dB for a 10 inch duct "
    "in a hard wall at 250 Hz, less than for 12 inch.",
)
FAN_NOISE_VALUE = Source(
    title="Commission Regulation (EU) 2024/1834: ecodesign requirements for fans",
    publisher="European Union",
    year=2024,
    section="Annex I point 27 and Annex III point 7",
    license_status="open_license",
    url="https://eur-lex.europa.eu/eli/reg/2024/1834/oj",
    note="Characteristic noise emission value and the limit of 32 dB(A) for a low noise fan, read in the Official Journal text.",
)
CN_PUMP_GRADES = Source(
    title="GB 19762-2025 离心泵能效限定值及能效等级 (Minimum allowable values of energy efficiency and energy efficiency grades "
    "for centrifugal pumps)",
    publisher="Standardization Administration of China",
    year=2025,
    section="Clauses 4 to 6, equations (1) to (7), tables 1 to 3, annexes A and B",
    license_status="method_cited",
    url="https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=71D054118B5AD7FDAF8F83BCEDA0DA81",
    note="Read on 2026-12-25 in the official online reading copy. The equations are checked with the three worked examples "
    "of the annexes. Example A.2 prints 2960 rpm in one line, but its result belongs to the 2950 rpm of its data.",
)
FAN_ENERGY_INDEX = Source(
    title="Calculating In Situ Fan Energy Index (FEI), Report #E25-346",
    publisher="Northwest Energy Efficiency Alliance (Cascade Energy)",
    year=2025,
    license_status="method_cited",
    url="https://neea.org/wp-content/uploads/2025/07/Calculating-In-Situ-Fan-Energy-Index.pdf",
    note="Restates the equations of ANSI/AMCA 208-18 for the reference fan in SI units. The same constants stand in the "
    "source code of the MEASUR tools of Oak Ridge National Laboratory (class FanEnergyIndex), which takes the motor "
    "efficiency at the shaft power instead of the motor output. The AMCA standard itself was not read.",
)
FAN_INDEX_CODE = Source(
    title="10 CFR Part 431, Subpart J, Appendix A: test method for fans and blowers",
    publisher="U.S. Department of Energy",
    year=2023,
    license_status="public_domain",
    url="https://www.law.cornell.edu/cfr/text/10/appendix-A_to_subpart_J_of_part_431",
    note="Takes the index from ANSI/AMCA 214-21, sections 4 and 5, and rounds it to two decimals.",
)
IMPELLER_STRESS = _own(
    "Rotating disc with a pull at its outer edge",
    "Theory of elasticity for a flat disc of constant thickness: the stress from its own mass and, by superposition, Lamé's "
    "solution for a tension at the outer edge.",
)
CORDIER_NUMBERS = Source(
    title="Y. Lattner, M. Geller, N. Kluck: Efficiency Approximation of Centrifugal Compressors in the Cordier-Diagram, "
    "15th European Conference on Turbomachinery (ETC15), paper ETC2023-222",
    year=2023,
    license_status="method_cited",
    url="https://opus4.bsz-bw.de/fhdo/files/3366/ETC2023_222_FullPaper_Preprint.pdf",
    note="Defines the speed number and the diameter number of the Cordier diagram. The constants used here follow from "
    "σ = √φ/ψ^0.75 and δ = ψ^0.25/√φ.",
)
AXIAL_PUMPS = Source(
    title="NASA SP-8125: Liquid rocket engine axial-flow turbopumps (Space Vehicle Design Criteria)",
    publisher="National Aeronautics and Space Administration",
    year=1978,
    section="Equations (3) to (13), sections 2.2.2 and 3.2.2, tables II and III",
    license_status="public_domain",
    url="https://ntrs.nasa.gov/citations/19780023221",
    note="Read on the printed pages. The diffusion factors of two tested rotors of table II are verification cases; they are "
    "met within a few percent, because the free vortex here neglects the change of the axial velocity.",
)
INTAKE_MODEL = Source(
    title="UFGS 35 45 02.00 10: Submersible pump, axial-flow and mixed-flow type (May 2021, change 1 of August 2023)",
    publisher="U.S. Army Corps of Engineers",
    year=2023,
    section="Paragraph 2.6.3",
    license_status="method_cited",
    url="https://legacy.wbdg.org/FFC/DOD/UFGS/UFGS%2035%2045%2002.00%2010.pdf",
    note="Froude number ratio of one on the impeller diameter, Reynolds number above 30 000 and Weber number above 120 in "
    "all runs, runs at 1.5 times the scaled flow, swirl below 5 degrees and velocities within 10 percent.",
)
SIMILITUDE = _own(
    "Froude similitude",
    "Equal Froude numbers and the same water give the scale of flow, velocity and time and the fall of the Reynolds and "
    "Weber numbers with the scale.",
)
FAN_PART_LOAD = Source(
    title="EnergyPlus Input Output Reference, Group Fans: table of fan coefficient values",
    publisher="U.S. Department of Energy",
    license_status="method_cited",
    url="https://github.com/NREL/EnergyPlus/blob/develop/doc/input-output-reference/src/overview/group-fans.tex",
    note="Polynomials of the share of full load power for inlet vanes, discharge dampers and a variable speed motor, described "
    "there as commonly used values.",
)
