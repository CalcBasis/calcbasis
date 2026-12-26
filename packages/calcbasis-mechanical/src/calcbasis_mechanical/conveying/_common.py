"""Shared sources, inputs and relations of the conveyor calculations (IDs Z-1xxx to Z-9xxx).

Inside the formulas mass flow is in t/h, density in kg/m³, speed in m/s, belt width in mm and forces in kN.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import G, bisect, one_of, scope_error  # noqa: F401

BIS = "https://law.resource.org/pub/in/bis/S08/"


def _own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


def belt_code(section: str, note: str) -> Source:
    return Source(
        title="IS 11592:2000, Selection and design of belt conveyors: Code of practice (first revision)",
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        year=2000,
        section=section,
        url=f"{BIS}is.11592.2000.pdf",
        note=f"{note} The method follows ISO 5048:1989, which was not read itself. Whether the Indian code has been "
        "revised since was not found out.",
    )


IDLER_LENGTHS = Source(
    title="IS 8598:2019, Idlers and idler sets for belt conveyors",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=2019,
    section="Table 2",
    url="https://archive.org/details/gov.in.is.8598.2019",
    note="Read for the length of the rollers of three-roll sets.",
)
FLOW = _own("Balance of a steady stream", "Mass per metre is mass flow over speed; volume is mass over bulk density.")
DEMAND = _own("Production plan", "Mean flow is the yearly mass over the running hours; the peak is a multiple of it.")
SECTION = _own(
    "Geometry of the load on a troughed belt",
    "A trapezium or triangle between the rollers below a segment of a circle that meets the edges at the surcharge "
    "angle.",
)
POWER = _own("Power of a moving belt", "Force times speed, divided by or multiplied with the efficiency of the drive.")
PULLEY_LOAD = _own("Load on a pulley", "Vector sum of the two belt tensions and the weight of the pulley.")
THROW = _own(
    "Free flight from the head pulley",
    "Material leaves where gravity can no longer hold it on the circular path, then moves as a free body without air "
    "resistance.",
)

# Length of the rollers of three-roll sets by belt width, both in mm; 10 mm of gap are added between two rollers.
CENTRE_ROLLS = {
    400: 160,
    500: 200,
    650: 250,
    800: 315,
    1000: 380,
    1200: 465,
    1400: 530,
    1600: 600,
    1800: 670,
    2000: 750,
}
ROLL_GAP = 10.0
# Slope factor over the slope in degrees
SLOPE_FACTORS = (
    (0, 1.0),
    (2, 1.0),
    (4, 0.99),
    (6, 0.98),
    (8, 0.97),
    (10, 0.95),
    (12, 0.93),
    (14, 0.91),
    (16, 0.89),
    (18, 0.85),
    (20, 0.81),
    (21, 0.78),
    (22, 0.76),
    (23, 0.73),
    (24, 0.71),
    (25, 0.68),
    (26, 0.66),
    (27, 0.64),
    (28, 0.61),
    (29, 0.59),
    (30, 0.56),
)
IDLER_SETS = ("three_roll", "two_roll", "flat")


def interpolate(table, x: float) -> float:
    for (xa, ya), (xb, yb) in zip(table, table[1:], strict=False):
        if x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return table[-1][1]


def loaded_width(belt_width: float) -> float:
    """Width of belt that carries material, in mm."""
    return 0.9 * belt_width - 50.0 if belt_width <= 2000.0 else belt_width - 250.0


def segment(angle: float) -> float:
    """Area of a circular segment over the square of its chord; angle in radians between chord and arc at the edge."""
    if angle < 1e-4:
        return angle / 6.0
    return (2.0 * angle - math.sin(2.0 * angle)) / (8.0 * math.sin(angle) ** 2)


def load_section(width: float, centre: float, trough: float, surcharge: float) -> tuple[float, float, float, float]:
    """Lower and upper area in m², width of the surface and depth in the middle in mm; lengths in mm, angles in deg."""
    lift, heap = math.radians(trough), math.radians(surcharge)
    side = max(0.0, (width - centre) / 2.0)
    bottom = min(width, centre)
    surface = bottom + 2.0 * side * math.cos(lift)
    lower = side * math.sin(lift) * (bottom + side * math.cos(lift)) / 1e6
    upper = surface**2 * segment(heap) / 1e6
    return lower, upper, surface, side * math.sin(lift) + surface / 2.0 * math.tan(heap / 2.0)


def section_of(calc_id: str, v, ctx, belt_width: float | None = None):
    """Loaded width and load section from the inputs of SECTION_INPUTS."""
    belt = v["belt_width"] if belt_width is None else belt_width
    kind = v["idler_set"]
    if kind == "flat":
        if v["trough_angle"]:
            raise CalcError("invalid_value", f"{calc_id}: a flat belt has no trough angle.", hint="Leave it out.")
        trough, centre = 0.0, belt
    else:
        trough = v["trough_angle"]
        if trough is None:
            raise CalcError("missing_input", f"{calc_id}: trough_angle is needed.", hint="Common values: 20 to 45 deg.")
        centre = 0.0
    if v["centre_roll_length"] is not None and kind != "three_roll":
        raise CalcError(
            "invalid_value",
            f"{calc_id}: only a three-roll set has a centre roll.",
            hint="Leave out centre_roll_length.",
        )
    if kind == "three_roll":
        centre = v["centre_roll_length"]
        if centre is None:
            if belt not in CENTRE_ROLLS:
                raise CalcError(
                    "missing_input",
                    f"{calc_id}: centre_roll_length is needed for a belt of {belt:g} mm.",
                    hint="It is known only for " + ", ".join(str(w) for w in CENTRE_ROLLS) + " mm.",
                )
            centre = CENTRE_ROLLS[belt] + ROLL_GAP
            if belt_width is None:
                ctx.default_used(
                    "centre_roll_length", centre, "mm", "three equal rollers of IS 8598:2019 with a gap of 10 mm"
                )
    width = loaded_width(belt)
    return width, load_section(width, centre, trough, v["surcharge_angle"])


def slope_factor(slope: float) -> float:
    return interpolate(SLOPE_FACTORS, abs(slope))


BELT_WIDTH = Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=300.0, hard_max=3200.0)
IDLER_SET = Param(
    "idler_set",
    "Carrying idlers: three rollers, two rollers in a V, or a flat belt.",
    kind="choice",
    choices=IDLER_SETS,
    required=False,
    default="three_roll",
    default_reason="usual set for bulk material",
)
TROUGH = Param(
    "trough_angle",
    "Angle of the side rollers to the level; leave out for a flat belt.",
    unit="deg",
    symbol="λ",
    required=False,
    hard_min=0.0,
    hard_max=60.0,
)
SURCHARGE = Param(
    "surcharge_angle",
    "Angle of the heap to the level at the edge of the moving load, less than the angle of repose. 20 deg is usual, "
    "down to 0 for material that flows like a liquid.",
    unit="deg",
    symbol="ψ",
    hard_min=0.0,
    hard_max=45.0,
)
CENTRE_ROLL = Param(
    "centre_roll_length",
    "Width of the flat bottom of the trough: length of the centre roller with one gap. Three-roll sets only.",
    unit="mm",
    symbol="l_3",
    required=False,
    hard_min=0.0,
)
SLOPE = Param(
    "slope",
    "Slope of the conveyor, negative downhill.",
    unit="deg",
    symbol="δ",
    required=False,
    default=0.0,
    default_reason="level conveyor",
    hard_min=-30.0,
    hard_max=30.0,
)


def density(description: str = "Bulk density of the material as it lies on the conveyor.") -> Param:
    return Param("bulk_density", description, unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True)


TROUGH_NEEDED = Param(
    "trough_angle", "Angle of the side rollers to the level.", unit="deg", symbol="λ", hard_min=0.0, hard_max=60.0
)


# --- starting, stopping, curves and parts ----------------------------------------------------------------

MOTION = _own(
    "Newton's law for a belt conveyor",
    "All moving masses are reduced to the belt; force is mass times acceleration, and the energy follows from it.",
)
GRIP = _own(
    "Grip of the material on the belt",
    "Balance along the slope: friction of the weight across the belt, less the weight along it.",
)
TROUGH_STRAIN = _own(
    "Strain of a troughed belt",
    "Three equal rollers: the edge lies 2/9 of B·sin λ from the mean height of the belt, the middle 1/9.",
)
LIFT_WORK = _own("Work against gravity and friction", "Weight times height plus friction force times distance.")
# Typical specific modulus of the belt: modulus over the rated tension
SPECIFIC_MODULUS = {"cotton": 9.0, "polyamide": 7.0, "polyester": 16.0, "nylon": 6.5, "rayon": 12.0, "steel_cord": 50.0}
LOWEST_TENSION = 4.5

RATED_TENSION = Param(
    "rated_tension",
    "Highest steady tension the belt is rated for, per width (strength over the safety factor).",
    unit="kN/m",
    symbol="T_m",
    hard_min=0.0,
    hard_min_exclusive=True,
)
BELT_KIND = Param(
    "belt_material",
    "Material of the carcass, for the typical modulus of the code. Leave out when belt_modulus is given.",
    kind="choice",
    choices=tuple(SPECIFIC_MODULUS),
    required=False,
)
MODULUS = Param(
    "belt_modulus",
    "Elastic modulus of the belt per width, from its maker.",
    unit="kN/m",
    symbol="E",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
TROUGH_ANGLE = Param(
    "trough_angle",
    "Trough angle of three equal rollers.",
    unit="deg",
    symbol="λ",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=60.0,
)


def modulus_of(calc_id: str, v, ctx) -> float:
    """Modulus of the belt in kN/m, given or typical for its material."""
    given, kind = v["belt_modulus"], v["belt_material"]
    if (given is None) == (kind is None):
        raise CalcError(
            "missing_input" if given is None else "invalid_value",
            f"{calc_id}: give either belt_modulus or belt_material.",
            hint="The value of the belt maker is better than the typical one.",
        )
    if given is not None:
        return given
    ctx.default_used("belt_modulus", SPECIFIC_MODULUS[kind] * v["rated_tension"], "kN/m", "typical value of the code")
    return SPECIFIC_MODULUS[kind] * v["rated_tension"]


# --- screws, chain conveyors and bucket elevators -----------------------------------------------------------


def elevator_code(section: str, note: str) -> Source:
    return Source(
        title="IS 7167:1974, Code for selection and use of bucket elevators",
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        year=1974,
        section=section,
        url=f"{BIS}is.7167.1974.pdf",
        note=f"{note} Whether the code has been revised since was not found out.",
    )


FLIGHT_CODE = Source(
    title="IS 8646:1994, Flight conveyors (scraper conveyors)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1994,
    section="Clause 7.1 and table 1",
    url=f"{BIS}is.8646.1994.pdf",
    note="Read for the capacity and the largest lump of each flight size.",
)
APRON_CODE = Source(
    title="IS 8599:1977, Recommendations for selection of apron conveyors",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1977,
    section="Clauses 4, 5 and 8, table 1",
    url=f"{BIS}is.8599.1977.pdf",
    note="Read for the lump size by width, the depth of two thirds of the skirt height and the usual speeds. "
    "It was reaffirmed in 2005.",
)
HELIX = _own(
    "Geometry of a screw flight",
    "One turn sweeps the ring between shaft and flight over one pitch. A flat ring keeps the lengths of both edges.",
)
SIDE_PRESSURE = _own(
    "Friction of a load along side walls",
    "Side pressure is the pressure ratio times the vertical pressure, summed over the depth.",
)
CENTRIFUGAL = _own(
    "Gravity and centrifugal force on a rotating wheel",
    "Their resultant always points away from one fixed point above the shaft, the pole, at the height g/ω².",
)
BEAM = _own("Simply supported beam", "Bending of a uniform beam under its own weight.")
EXPANSION = _own("Thermal expansion", "Free growth in proportion to length and temperature rise.")
# Height added for the pick-up force in the boot, in m
PICK_UP = {"centrifugal": 10.0, "positive": 10.0, "continuous": 3.0}
ELEVATOR_LIFT = Param(
    "lift", "Height between boot and head shaft.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True
)
DISCHARGE = Param(
    "discharge",
    "How the buckets empty: thrown off at the head, tipped over a snub wheel, or over the back of the bucket ahead.",
    kind="choice",
    choices=("centrifugal", "positive", "continuous"),
)
BUCKET_MASS = Param("bucket_mass", "Mass of one empty bucket with its bolts.", unit="kg", symbol="m_b", hard_min=0.0)
BUCKET_LOAD = Param(
    "bucket_load", "Material in one bucket.", unit="kg", symbol="W", hard_min=0.0, hard_min_exclusive=True
)
BUCKET_SPACING = Param(
    "spacing", "Spacing of the buckets.", unit="m", symbol="S", hard_min=0.0, hard_min_exclusive=True
)


# --- roller conveyors and unit loads -------------------------------------------------------------------------


ROLLER_CODE = Source(
    title="IS 5895:1985, Specification for steel roller conveyors (non-powered)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1985,
    section="Clause 3.2.4, table 2, appendix A and explanatory note",
    url=f"{BIS}is.5895.1985.pdf",
    note="Read for the least contact of three rollers, the recommended pitches, the rating of the rollers, the clearance "
    "at bends and the usual slopes. Whether the code has been revised since was not found out.",
)
LOAD_BALANCE = _own(
    "Balance of a load that rests on a belt or on rollers",
    "Weight, friction and inertia, and their moments about the edge over which the load would tip.",
)
ROLLER_BEAM = _own(
    "Bending of a roller", "The tube is a simply supported beam, the fixed axle a beam with two equal point loads."
)
ROLLER_RUN = _own(
    "Load that starts resting rollers",
    "Bringing a roller from rest to the speed of the load by friction takes twice its energy of rotation.",
)
TAPER = _own(
    "Cone that rolls about the centre of the bend", "Its tip lies in the centre, so every point runs without slip."
)
SPACING = _own("Spacing of moving loads", "Speed is the number of loads per time times the distance between them.")
MOVE_TIME = _own(
    "Move from rest to rest", "Even acceleration, a stretch at full speed if the way is long enough, and an equal stop."
)
IMPACT = _own("Energy of a stopped load", "Energy of motion and work of the drive are taken up by the stop.")
# Roller size: rating in kg per roller, outer diameter and greatest length in mm, pitches in mm
ROLLERS = {
    "25": (10.0, 25.0, 500.0, (50, 100)),
    "38": (16.0, 38.0, 630.0, (50, 100, 150)),
    "50": (20.0, 50.0, 800.0, (100, 150)),
    "57_light": (32.0, 57.0, 800.0, (100, 150)),
    "57": (40.0, 57.0, 800.0, (100, 150)),
    "63.5": (80.0, 63.5, 800.0, (100, 150, 200)),
    "76_light": (100.0, 76.0, 1000.0, (150, 200, 250)),
    "76": (160.0, 76.0, 1000.0, (200, 250)),
}


# --- chutes, stockpiles, vibrating conveyors and feeders ------------------------------------------------------


REPOSE = _own("Geometry of a pile", "All free surfaces lie at one angle, the angle of repose of the material.")
CHUTE = _own(
    "Sliding of a layer on a chute",
    "Weight along the slope against friction on the bottom and, by the side pressure, on both side walls.",
)
VALLEY = _own("Line in which two planes meet", "Squares of the cotangents add up if the planes face at right angles.")
SHAKER = _own(
    "Point on a shaken plane",
    "The plane moves harmonically on a straight line. The point leaves it when its normal acceleration exceeds that of "
    "gravity, flies freely, lands without rebound and is carried along until it leaves again.",
)
LEAF_SPRING = _own("Leaf fixed at both ends", "Bending of a leaf whose ends stay parallel.")
UNBALANCE = _own("Forced vibration of one mass", "Rotating unbalance on springs with viscous damping.")
CELLS = _own("Volume swept by the cells of a rotor", "Ring between hub and housing less the vanes, once per turn.")


def least_throw() -> float:
    """Throw number at which the flight lasts exactly one cycle."""
    return math.sqrt(1.0 + math.pi**2)


def flight(calc_id: str, throw: float) -> tuple[float, float]:
    """Phase of take-off and length of the flight in radians, for a throw number between 1 and one cycle of flight."""
    if throw <= 1.0:
        return math.pi / 2.0, 0.0
    if throw > least_throw() * (1.0 + 1e-12):
        raise scope_error(
            calc_id, "above a throw number of 3.297 the material skips whole cycles.", "Reduce stroke or speed."
        )
    start = math.asin(1.0 / throw)
    lift = math.sqrt(throw**2 - 1.0)

    def height(d: float) -> float:
        # height over the plane, divided by the amplitude normal to it, times the throw number over d²
        half = math.sin(d / 2.0) / d
        rest = (d - math.sin(d)) / d**2 if d > 1e-2 else d / 6.0 - d**3 / 120.0
        return lift * rest - 0.5 + 2.0 * half**2

    low, high = 1e-9, 2.0 * math.pi
    if height(high) >= 0.0:
        return start, high
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        low, high = (middle, high) if height(middle) > 0.0 else (low, middle)
    return start, 0.5 * (low + high)


# --- pneumatic conveying, hopper loads on feeders, screw power ----------------------------------------------


def dilute_lecture(section: str, note: str) -> Source:
    return Source(
        title="Jacob, K., Introduction to Pneumatic Conveying of Solids (AIChE webinar)",
        publisher="American Institute of Chemical Engineers",
        license_status="method_cited",
        section=section,
        url="https://www.aiche.org/sites/default/files/docs/webinars/JacobK-PneumaticConveyingPDFmin.pdf",
        note=note,
    )


DILUTE = dilute_lecture(
    "Dilute phase pressure drop",
    "Read for the five parts of the pressure drop and the bend factor of 0.5 for a long radius elbow. The slide on bends "
    "prints a division by the pipe diameter that would not give a pressure; it is left out here.",
)
SALTATION = dilute_lecture(
    "Saltation Equation - Rizk",
    "Read for the equation and its two exponents, with the particle size in mm. The lecture says that it works well for "
    "plastic pellets and that no single relation holds for all materials.",
)
LINE_GAS = _own("Gas in a pipe", "Ideal gas at constant temperature: speed is mass flow over density and section.")
BLOW_TANK = _own(
    "Mass balance of a blow tank", "Each cycle moves one batch; filling, pressurising and venting move nothing."
)
TANK_AIR = _own(
    "Air balance of a blow tank",
    "Ideal gas at constant temperature. The air that takes the place of the material is lost with the vent.",
)
FEEDER_LOADS = Source(
    title="Roberts, A. W., Concepts of feeder design and performance in relation to loading bulk solids onto conveyor "
    "belts",
    publisher="University of Newcastle, Australia",
    license_status="method_cited",
    section="Sections 3, 4, 6 and 7",
    url="https://www.bulk-online.com/sites/default/files/public/old_images/forum/48195.pdf",
    note="Read for the pressure in the hopper, the load after filling and in flow, and the resistances of the belt. "
    "Equations 62, 65 and 66 are misprinted (their units do not fit); the balance of forces is used instead.",
)
WALL_STRESS = _own(
    "Direction of the main stress at a sliding wall",
    "From the Mohr circle of a material that yields and slides along the wall at the same time.",
)
SCREW_STUDY = Source(
    title="Marković, S. et al., Design of horizontal and slightly inclined screw conveyors: a case study, "
    "Transport and Logistics TIL 2025",
    publisher="University of Niš, Faculty of Mechanical Engineering",
    license_status="method_cited",
    year=2025,
    section="Equations 5 to 8, tables 4, 6 and 7",
    url="https://doi.org/10.46793/TIL2025.198M",
    note="Read for the power and torque of the screw, the material factors, and the factors for incline and flight type.",
)
GAS_CONSTANT = 287.05  # dry air, J/(kg·K)
SCREW_MATERIALS = {
    "almonds": 2.0,
    "asbestos_ore": 4.5,
    "barley": 2.3,
    "buckwheat": 2.3,
    "cement": 3.0,
    "anthracite": 3.5,
    "lignite": 3.0,
    "coffee_beans": 2.3,
    "ground_coffee": 2.0,
    "corn_meal": 2.0,
    "corn_seed": 1.9,
    "cotton_seed": 2.0,
    "fertilizer": 2.8,
    "flaxseed": 1.8,
    "gravel": 5.0,
    "hops": 2.3,
    "iron_ore": 5.0,
    "malt": 2.0,
    "oat_flakes": 2.3,
    "potassium_salt": 3.6,
    "rye_flakes": 2.4,
    "rye": 2.0,
    "salt": 3.0,
    "sand": 5.0,
    "semolina": 2.3,
    "sodium_acetate": 3.2,
    "soil": 3.3,
    "soybean_flakes": 2.4,
    "soybeans": 2.2,
    "starch": 2.8,
    "refined_sugar": 3.2,
    "powdered_sugar": 2.5,
    "sulfur": 3.5,
    "sunflower_seed": 2.3,
    "tobacco": 2.8,
    "wheat_flakes": 2.4,
    "wheat": 2.0,
}


def gas_density(pressure: float, temperature: float) -> float:
    """Density of dry air in kg/m³ from the absolute pressure in kPa and °C."""
    return 1000.0 * pressure / (GAS_CONSTANT * (temperature + 273.15))


def hopper_pressure(j: float, width: float, top: float, slope: float, surcharge: float) -> float:
    """Mean vertical pressure over the specific weight at a hopper outlet, in m; surcharge as height in m."""
    ratio = math.log(width / top)
    # (1 - (B/D)^(j-1))/(j-1), which tends to ln(D/B) at j = 1
    rest = -ratio if abs(j - 1.0) < 1e-9 else -math.expm1((j - 1.0) * ratio) / (j - 1.0)
    return width * rest / (2.0 * math.tan(slope)) + surcharge * math.exp(j * ratio)


# --- modular belts and chains, chain driven rollers, belt and pulley parts -----------------------------------


def modular_guide(section: str, note: str) -> Source:
    return Source(
        title="Siegling Prolink modular belts: recommendations for machine design (ref. no. 206-2, 02/16)",
        publisher="Forbo Siegling GmbH",
        license_status="method_cited",
        section=section,
        url="https://www.forbo.com/media/document/8d828b24-c03a-498c-ab3b-713371a7a5d5",
        note=note,
    )


MODULAR_PULL = modular_guide(
    "Calculation, pages 16 to 19",
    "Read for the effective pull, the operational factor, the temperature factor, the spacing of the sprockets, the "
    "shaft load and the power. The friction and strength tables of the maker are not copied.",
)
MODULAR_SHAFT = modular_guide(
    "Shafts, page 4", "Read for the tooth engagement angle, its limit of 1.2 deg, and the deflection of the shaft."
)
MODULAR_HEAT = modular_guide(
    "Effect of temperature, page 15",
    "Read for the change in length and width, the coefficients and the worked example.",
)
MODULAR_CURVE = modular_guide(
    "Curve conveyors, page 12", "Read for the least inner radius as a multiple of the belt width."
)
CHAIN_GUIDE = Source(
    title="CHAIN-SeleCalc: help to the selection of plastic conveyor chains",
    publisher="Habasit",
    license_status="method_cited",
    section="Accumulation length, maximum speeds, service factor, admissible tensile force",
    url="https://selecalc.habasit.com/help/help_chain.pdf",
    note="Read for the speed limit by length, the additions to the service factor, the limit of the slope with "
    "accumulation and the advice to look closely above 70 % of the strength.",
)
ROLLER_CHAIN = Source(
    title="Rollers: planning basics (01/2026)",
    publisher="Interroll",
    license_status="method_cited",
    section="Drive elements, chains, page 189",
    url="https://www.interroll.com/fileadmin/products/product_data/Rollers_Technical_Information_Planning/"
    "Foerderrollen_Planungsgrundlagen_EN.pdf",
    note="Read for the longest drive length, the drive power, the safety factor of 7, the breaking loads of three "
    "chain sizes, the usual roller resistance of 0.1 and the advice on speed and length.",
)
PULLEY_CODE = Source(
    title="IS 8531:1986, Pulleys for belt conveyors (first revision)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    section="Clauses 3.3, 3.4 and 5.1",
    url=BIS + "is.8531.1986.pdf",
    note="Read for the edge clearance by belt width, the face width and the crown of 1 to 2 mm per 300 mm.",
)
HANGING = _own("Hanging belt", "A belt that hangs between two supports of equal height takes the shape of a catenary.")
CURVE_PULL = _own(
    "Pull through a guided curve",
    "On a short piece of the curve the pull grows by the friction under the load and by the friction of the inner edge, "
    "which carries pull over radius.",
)
RAIL_FRICTION = _own(
    "Pull of a chain on slider rails",
    "Friction under chain and load, friction of the chain under stopped products, and the lift of the products.",
)
STRING = _own(
    "Vibration of a stretched belt", "Lowest sideways vibration of a stretched string that moves along its length."
)
TUBE_WHIRL = _own("Whirling of a tube", "Lowest bending vibration of a uniform tube held at both ends.")
DROP = _own(
    "Fall onto a spring", "The work of the weight over fall and spring travel is stored in the spring; nothing is lost."
)
WRAP_PRESSURE = _own(
    "Belt around a pulley", "Pressure is tension over radius and width; shear follows from the friction where it slips."
)
SPLICE = _own(
    "Forces in a stepped splice",
    "At each step one ply is cut, and its force passes through the rubber of one step length.",
)
COIL = _own("Belt wound on a core", "The side face of the roll equals length times thickness.")
LOOP = _own("Length of a closed belt", "Straight parts between the tangent points and arcs on the pulleys.")

MODULAR_TEMPERATURE = {  # share of the strength at 20 degC that is left, by belt temperature
    "PE": ((20.0, 1.0), (40.0, 0.90), (60.0, 0.62)),
    "PP": ((20.0, 1.0), (40.0, 1.0), (60.0, 0.85), (80.0, 0.65), (100.0, 0.45)),
    "POM": ((20.0, 1.0), (40.0, 1.0), (60.0, 0.96), (80.0, 0.75)),
    "PA": ((20.0, 1.0), (40.0, 1.0), (60.0, 0.95), (80.0, 0.72), (100.0, 0.50), (120.0, 0.40)),
    "PA_HT": ((20.0, 1.0), (155.0, 1.0)),
}
MODULAR_COLDEST = {"PE": -60.0, "PP": 0.0, "POM": -40.0, "PA": -20.0, "PA_HT": -20.0}
MODULAR_EXPANSION = {"PE": 0.21, "PP": 0.15, "POM": 0.12, "PA": 0.12, "PA_HT": 0.10, "PBT": 0.16}  # mm/(m·K)
CONVEYOR_CHAINS = {"06B": 9100.0, "08B": 18200.0, "10B": 22700.0}  # breaking load, N


def catenary(span: float, extra: float) -> tuple[float, float]:
    """Parameter and sag of a belt that is `extra` longer than the span it hangs across."""

    def longer(u: float) -> float:
        return math.sinh(u) / u - 1.0 if u > 0.01 else u * u / 6.0 * (1.0 + u * u / 20.0)

    high = 0.001
    while longer(high) < extra / span:
        high *= 2.0
    x = bisect(lambda u: longer(u) - extra / span, high / 2.0 if high > 0.001 else 0.0, high)
    return span / (2.0 * x), span / x * math.sinh(x / 2.0) ** 2


# --- line planning, two drives, belt waves, tubular and sidewall belts, supports and wind ----------------------


STRUCTURE_LOADS = belt_code(
    "Clauses 8.14.2 to 8.14.5",
    "Read for the load factor of 1.1 on belt and material (1.5 on trippers), incrustation of 10 % of the material, "
    "spillage of 1 kPa, the walkway load of 2500 Pa, 80 % of it on trestles, and the limits of deflection.",
)
FRAME_LOADS = belt_code(
    "Clause 8.14.8.1", "Read for the factor of 1.25 on belt tension and pulley weight in the design of head frames."
)
STATES = _own(
    "Machines that fail independently",
    "Each station has a binomial number of running machines; the line without buffers runs at its slowest station.",
)
BUFFER = _own("Balance of a surge bin", "Stock changes with the difference of inflow and outflow.")
BACK_FRICTION = _own(
    "Friction coefficient from measured power",
    "The resistance equation of ISO 5048 as given in IS 11592:2000, clause 8.5.1, solved for the friction coefficient.",
)
TWO_DRIVES = _own(
    "Two drive pulleys in series",
    "On each pulley the ratio of the tensions may not exceed exp(friction times wrap); the tight side of the second "
    "pulley is the slack side of the first.",
)
SLIP_LINES = _own(
    "Two induction motors on one belt",
    "The torque of each motor rises in proportion to its slip; both pulleys move at the speed of the belt.",
)
RAMPS = _own("Shape of a start ramp", "Acceleration and jerk are the derivatives of the speed over time.")
WAVES = _own(
    "Longitudinal wave in a belt",
    "Momentum and stretch at the front of the wave give its speed and the step of the tension.",
)
TUBE_BELT = _own(
    "Belt closed to a tube", "Circular section filled to a level; the belt is the circumference plus the lap."
)
POCKETS = _own(
    "Material held by a cleat",
    "The free surface starts at the edge of the cleat and rises at the surcharge angle against the horizontal.",
)
POINT_LOADS = _own(
    "Simply supported beam with point loads and even load", "Superposition of the loads at their worst position."
)
FRAME_BALANCE = _own("Balance of a frame on two feet", "Sum of the forces and moments about the feet.")
GALLERY_BEAM = _own("Simply supported beam with even load", "Moment, shear and deflection of a uniform beam.")
WIND_FORCE = _own(
    "Wind on a belt", "Dynamic pressure times coefficient and area against the weight of the belt across the slope."
)
CORD = _own(
    "Pull cord between two eyes",
    "The cord pulled aside forms a triangle: its extra length is the switch travel, and the tension balances the hand.",
)
STOPPING = _own("Stopping distance", "Distance during the response time and with constant deceleration after it.")


def idler_loads(span: float, pitch: float, load: float) -> tuple[float, float, float]:
    """Greatest reaction, greatest moment and E*I times midspan deflection for equal loads at a pitch, worst position."""

    def moment_at(first: float, count: int, at: float) -> float:
        places = [first + k * pitch for k in range(count)]
        left = sum(load * (span - x) for x in places) / span
        return left * at - sum(load * (at - x) for x in places if x < at)

    most = int(span / pitch + 1e-9) + 1  # loads on the span with the first one at the support
    reaction = sum(load * (span - k * pitch) / span for k in range(most))
    moment = max(moment_at(0.0, most, k * pitch) for k in range(most))
    for count in range(1, most + 1):
        for k in range(count):
            at = span / 2.0 + (k - (count - 1) / 2.0) * pitch / 2.0  # load and resultant equally far from the middle
            first = at - k * pitch
            if first >= 0.0 and first + (count - 1) * pitch <= span:
                moment = max(moment, moment_at(first, count, at))
    sag = 0.0
    for shift in (0.0, 0.5):
        places = [span / 2.0 + (k + shift) * pitch for k in range(-most - 1, most + 1)]
        near = [min(x, span - x) for x in places if 0.0 < x < span]
        sag = max(sag, sum(load * b * (3.0 * span**2 - 4.0 * b**2) / 48.0 for b in near))
    return reaction, moment, sag


STATION = (
    Param("rate", "Flow that one machine of the station can pass.", unit="t/h", symbol="Q_i", hard_min=0.0),
    Param("machines", "Equal machines side by side.", symbol="n_i", hard_min=1.0, hard_max=20.0, whole=True),
    Param("availability", "Share of the time in which one machine runs.", symbol="A_i", hard_min=0.0, hard_max=1.0),
)


# --- light belts, belt mass, vertical screws and yard machines -------------------------------------------------


def light_belt_guide(section: str, note: str) -> Source:
    return Source(
        title="Siegling Transilon conveyor and processing belts: calculation methods (ref. no. 304-2, 07/21)",
        publisher="Forbo Siegling GmbH",
        license_status="method_cited",
        year=2021,
        section=section,
        url="https://www.forbo.com/media/document/4ebaace0-008f-466a-b319-6313530e12d8",
        note=note,
    )


LIGHT_BELT_PULL = light_belt_guide(
    "Unit goods conveying systems, pages 5 to 7, and example, pages 15 and 16",
    "Read for the effective pull, the factors C1 to C3 and the power. The tables of friction and factors belong to the "
    "belts of the maker and are not copied.",
)
LIGHT_BELT_TENSION = light_belt_guide(
    "Take-up and elongation at fitting, pages 8, 9, 11 and 18",
    "Read for the elongation at fitting, its constants of 0.75, 0.62 and 0.25, the take-up range and the tension weight.",
)
LIGHT_BELT_SHAFT = light_belt_guide(
    "Shaft loads, pages 8, 10 and 17",
    "Read for the shaft loads at rest and running, and the factor 1.5 when tensioning.",
)
LIGHT_BELT_BULK = light_belt_guide(
    "Bulk goods conveying systems, pages 13 and 14",
    "Read for the factor C4 by length, the friction of the support rollers and the roller spacing. The printed equation "
    "for the mass on the belt multiplies by 3.6 where the units need a division; the mass balance is used.",
)
BELT_COVER = belt_code("Clause 8.6.3.3", "Read for the usual thickness of the back cover.")
BELT_LAYERS = _own("Mass of a layered belt", "Carcass mass per area plus the covers at their density.")
VERTICAL_SCREW = _own(
    "Particle at the wall of a vertical screw",
    "Weight, centrifugal force and friction at casing and flight balance while the particle rises at a steady speed.",
)
LAYERS = _own(
    "Layers of a stockpile",
    "Each pass leaves the material that flows out while the stacker covers the length; independent layers even out.",
)
YARD_LOADS = Source(
    title="IS 13148 (Part 1):1999 / ISO 5049-1:1994, Mobile equipment for continuous handling of bulk materials: rules "
    "for the design of steel structures",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1999,
    section="Clauses 3.1.2, 3.1.4, 9 and 10",
    url=BIS + "is.13148.1.1999.pdf",
    note="Read for the filling factor of 1.5, the share of full buckets, the digging and lateral forces, the safety "
    "against overturning in table 31 and the safety against drifting with its friction values.",
)

LENGTH_FACTORS = ((25.0, 2.0), (50.0, 1.9), (75.0, 1.8), (100.0, 1.7), (150.0, 1.5), (200.0, 1.3))


# --- sequence, flywheel, pulley shaft, take-up drives, detectors, scale, run back and spraying ----------------


SEQUENCE = _own(
    "Belts that start and stop one after another",
    "Each belt starts when the next one runs at full speed; what a belt gives off while it stops is flow times half its "
    "stopping time.",
)
BELT_START = (
    Param("length", "Length of the conveyor.", unit="m", symbol="L_i", hard_min=0.0),
    Param("speed", "Belt speed.", unit="m/s", symbol="v_i", hard_min=0.0),
    Param("start_time", "Time from standstill to full speed.", unit="s", symbol="t_ai", hard_min=0.0),
    Param("stop_time", "Time from full speed to standstill.", unit="s", symbol="t_si", hard_min=0.0),
)
SPEED_CONTROL = _own(
    "Belt speed that follows the flow",
    "Resistance equation of ISO 5048 as given in IS 11592:2000, clause 8.5.1, with the load per length at both speeds.",
)
FLOW_STEP = (
    Param("flow", "Flow of material.", unit="t/h", symbol="Q_j", hard_min=0.0),
    Param("hours", "Hours per year with this flow.", unit="h", symbol="h_j", hard_min=0.0),
)
FLYWHEEL_COAST = _own(
    "Flywheel on a belt drive", "The inertia times the square of the speed ratio acts like more mass on the belt."
)
PULLEY_SHAFT = _own(
    "Shaft through two hubs",
    "Beam on two bearings with two equal loads at the hubs; stress after von Mises; the hubs are taken as free to tilt.",
)
COVER_WEAR = _own(
    "Wear of a belt cover", "The depth lost is in proportion to the tonnes carried, or to the passes of the belt."
)
THREAD = _own(
    "Screw under load",
    "Force along a thread as an inclined plane with friction, stress in the core, and buckling after Euler and Johnson.",
)
WINCH = _own("Rope in several parts", "Each sheave passes on the share of the rope pull given by its efficiency.")
DETECTOR = _own("Way of an object on a belt", "Belt speed times the time to react, and the way while the belt stops.")
WEIGH_SPAN = _own(
    "Load on a weigh span and pull of a belt out of line",
    "The belt between the last fixed and the first weighed idler pulls like a stretched string.",
)
BAND = _own("Thin wide strip bent over a drum", "Bending without strain across the width: plate stiffness.")
RUN_BACK = _own(
    "Belt that runs back and empties itself",
    "Work of slope and friction while the load runs off at the tail, with the mass that is left.",
)
WETTING = _own("Balance of dry solids and water", "The dry mass stays the same; moisture is water over wet mass.")


# --- spiral chutes, noses, carriers, screw shafts and feeders, tube chains, pans, elevator heads, vibrators ---


SPIRAL_CHUTE = _own(
    "Load that slides on a helix",
    "Weight along the slope against friction on the bed and on the outer guard, which presses the load into the curve.",
)
NOSE = _own(
    "Belt over a fixed nose", "The pull grows by exp(friction times wrap); the added pull times speed turns to heat."
)
CARRIERS = _own(
    "Loads that hang one behind the other",
    "Upright boxes on a slope and boxes along the tangent of a bend may not touch.",
)
SCREW_SHAFT = _own(
    "Pipe, coupling shaft and cross bolts under torque",
    "Torsion of ring and circle; bolts in double shear; pressure even in the pipe wall and linear over the shaft.",
)
DRAW = _own(
    "Material taken in along a screw", "Each turn moves on what fits between the flights; growth of it is taken in."
)
TUBE_CHAIN = _own(
    "Chain through a tube", "Friction and lift are added from section to section, and bends multiply the pull."
)
CHAIN_SECTION = (
    Param("length", "Length of the section along the tube.", unit="m", symbol="L_j", hard_min=0.0),
    Param("rise", "Height gained over the section, negative downwards.", unit="m", symbol="H_j"),
    Param("bend", "Bend at the end of the section.", unit="deg", symbol="β_j", hard_min=0.0, hard_max=180.0),
    Param("load_share", "Share of the flow that is in this section.", symbol="k_j", hard_min=0.0, hard_max=1.0),
)
PAN = _own(
    "Pan between two chains", "Simply supported beam; the falling lump gives its energy to the bending of the pan."
)
THROW_OFF = _own(
    "Free flight from a bucket", "Speed of the head shaft at the moment of release, then a throw without air."
)
CRANK_DRIVE = _own(
    "Mass on springs driven through a spring by a crank",
    "Steady answer of one mass with viscous damping to a harmonic drive.",
)
TWO_MASS = _own("Two masses on one spring", "Steady vibration of two free masses, with viscous damping in the spring.")
MAGNET = _own(
    "Pull of an electromagnet", "Force of a gap: flux density squared times area over twice the field constant."
)
SHAKEN_BEAM = _own(
    "Beam whose supports vibrate", "Exact solution of the beam equation with moving, hinged supports and an even mass."
)
WEIGH_FEEDER = _own("Load per length times speed", "Flow of a belt feeder with a measured load per length.")


# --- curved chutes, pallet rollers, overhead chains, scraper chains, big elevators, spiral lifts, venturi feeders ---


CURVED_CHUTE = Source(
    title="A. W. Roberts and O. J. Scott, Flow of bulk solids through transfer chutes of variable geometry and profile",
    publisher="Bulk Solids Handling, volume 1, no. 4, pages 715 to 727",
    license_status="method_cited",
    year=1981,
    section="Equations 14, 15, 25 and 37",
    url="https://www.bulk-online.com/sites/default/files/public/2023-10/BSH_1981_04_022.pdf",
    note="Read for the motion of a stream in a curved chute and its equivalent friction factor.",
)
ROLLER_LOOPS = _own(
    "Chain loops from roller to roller", "Every loop passes on the torque of all rollers behind it, and loses a share."
)
OVERHEAD_CHAIN = _own(
    "Chain of an overhead conveyor",
    "Friction and lift are added from section to section; every bend multiplies the pull.",
)
HUNG_SECTION = (
    Param("length", "Length of the section along the track.", unit="m", symbol="L_j", hard_min=0.0),
    Param("rise", "Height gained over the section, negative downwards.", unit="m", symbol="H_j"),
    Param("load_share", "Share of the carriers that are loaded.", symbol="k_j", hard_min=0.0, hard_max=1.0),
    Param("bend_factor", "Pull behind over pull before the bend at its end; 1 for none.", symbol="c_j", hard_min=1.0),
)
MOVING_TRAIN = _own(
    "Equal loads in a row on a beam",
    "The largest moment is below a load that lies as far from midspan as the resultant.",
)
FLIGHT_WEDGE = _own(
    "Material in front of a flight",
    "Its surface falls uphill by the slope less the angle at which the material stands.",
)
SCRAPER_CHAIN = Source(
    title="Characteristic lines and chain load of chain scraper conveyors (NASA TM-75764, translated from German)",
    publisher="NASA Technical Reports Server",
    license_status="method_cited",
    section="Friction coefficients, equation 3",
    url="https://ntrs.nasa.gov/api/citations/19800018164/downloads/19800018164.pdf",
    note="Read for the mixed friction factor of chain and load on the trough and the usual value of 0.35.",
)
SCRAPER_BALANCE = _own(
    "Chain that drags material", "Friction, lift and digging of both runs, with a loss at the tail wheel."
)
SUPER_ELEVATOR = Source(
    title="IS 12941:1990, Code of practice for selection and use of super capacity bucket elevator",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1990,
    section="Clauses 5.2 and 6.3, tables 2 and 3",
    url=f"{BIS}is.12941.1990.pdf",
    note="Read for capacity, chain pull and bucket sizes. Whether the code has been revised since was not found out.",
)
SUPER_BUCKETS = {  # litres when full, mass kg, spacing m, boot wheel m, largest lump of an even size mm
    "405x325": (42.0, 28.0, 0.4572, 0.88324, 90.0),
    "510x325": (53.0, 32.0, 0.4572, 0.88324, 90.0),
    "610x325": (62.0, 36.0, 0.4572, 0.88324, 90.0),
    "760x325": (79.0, 45.0, 0.4572, 0.88324, 90.0),
    "915x325": (93.0, 52.0, 0.4572, 0.88324, 90.0),
    "610x455": (116.0, 58.0, 0.6096, 0.98636, 115.0),
    "760x455": (147.0, 80.0, 0.6096, 0.98636, 115.0),
    "915x455": (175.0, 90.0, 0.6096, 0.98636, 115.0),
    "1065x455": (202.0, 98.0, 0.6096, 0.98636, 115.0),
    "1220x455": (232.0, 108.0, 0.6096, 0.98636, 115.0),
}
SWING_BUCKET = _own(
    "Buckets hung on pins between two chains", "A bucket sets itself along the sum of gravity and its own acceleration."
)
POINT_MASS = Source(
    title="E. M. Sloot and N. P. Kruyt, Transport of granular materials by inclined vibratory conveyors",
    publisher="Powder Technology 87, pages 203 to 210",
    license_status="method_cited",
    year=1996,
    section="Equations 5 to 18",
    url="https://ris.utwente.nl/ws/files/6505252/Sloot96theoretical.pdf",
    note="Read for the rest, slide and flight phases of a point mass on a sloping trough.",
)
SPIRAL_TRACK = _own(
    "Slope of a spiral track", "Rise per turn over the length of one turn at the radius of the material."
)
TABLE_CONE = _own(
    "Cone of material on a turning table",
    "The plough takes the ring of the cone that lies outside its tip, once per turn.",
)
TABLE_CODE = Source(
    title="IS 12108:1987, Specification for rotary table feeders",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1987,
    section="Clause on speed",
    url=f"{BIS}is.12108.1987.pdf",
    note="Read for the usual table speed of 3 to 8 turns per minute.",
)
VENTURI = _own(
    "Air jet that draws in solids",
    "Bernoulli to the throat at the pressure of the hopper; the diffuser recovers a share, less the start of the solids.",
)
PURGE = _own(
    "Pipe that is blown empty", "What hangs in the pipe leaves at the speed of the solids after the feed stops."
)
STAND = _own(
    "Pair of posts below a conveyor",
    "Wind above the feet loads one post and lifts the other; sway adds bending if unbraced.",
)


# --- horizontal curves, impact plates, pulley discs ---


SIDEWAYS_CURVE = Source(
    title="Eytelwein documentation, package horizontal_curves (after K.-J. Grimmer and F. Kessler, 1987)",
    publisher="Eytelwein project",
    license_status="method_cited",
    section="Conventional method: weight, material and tilted idler forces",
    url="https://mdvoith.github.io/eytelwein/eytelwein.horizontal_curves.html",
    note="Read for the side forces of weight and tilted idlers on a belt in a curve, with worked examples.",
)
IMPACT_PLATE = Source(
    title="V. Molnár and others, Energy calculation model of an outgoing conveyor with a damping plate",
    publisher="Mechanical Sciences 7, pages 167 to 177",
    license_status="method_cited",
    year=2016,
    section="Equations 1 to 15, table 1",
    url="https://ms.copernicus.org/articles/7/167/2016/ms-7-167-2016.pdf",
    note="Read for the three phases. Its equations 4 and 9 are misprinted or wrong and are not used as printed.",
)
PLATE_REBOUND = _own(
    "Rebound from an upright plate", "The level speed is multiplied by the restitution; the fall goes on unchanged."
)
PULLEY_DISCS = _own(
    "Pulley shaft held by two flat discs",
    "Bending line of the shaft, and the exact solution of a thin ring plate whose stiff hub is tilted in a stiff rim.",
)
