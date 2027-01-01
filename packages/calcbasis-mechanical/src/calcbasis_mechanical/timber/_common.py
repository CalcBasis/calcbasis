"""Tables, rules and sources that the timber calculations share (IDs J-5xxx to J-9xxx).

Forces are in kN, moments in kN·m, sections in mm and strengths in MPa.
"""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ..foundations._gb import _read, not_negative, positive  # noqa: F401
from ..masonry._common import _CEN, between, missing, scope_error, wrong  # noqa: F401

en1995 = _read(
    "EN 1995-1-1:2004+A1:2008, Design of timber structures, Part 1-1: General, common rules and rules for buildings",
    _CEN,
    2008,
    "https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.1.2004.pdf",
)
EC5_SCOPE = (
    "Follows the first generation of Eurocode 5 with its amendment of 2008 and the values that it recommends. The "
    "National Annex of your country can set others, and later amendments and a second generation exist."
)
_K_LIKE_TIMBER = {
    1: (0.60, 0.70, 0.80, 0.90, 1.10),
    2: (0.60, 0.70, 0.80, 0.90, 1.10),
    3: (0.50, 0.55, 0.65, 0.70, 0.90),
}
_K_FAIR = (0.40, 0.50, 0.70, 0.90, 1.10)
_K_LOW = (0.30, 0.45, 0.65, 0.85, 1.10)
_K_FAIR_WET = (0.30, 0.40, 0.55, 0.70, 0.90)
_K_LOW_WET = (0.20, 0.30, 0.45, 0.60, 0.80)
_K_FIBRE = (0.20, 0.40, 0.60, 0.80, 1.10)
_K_FIBRE_WET = (None, None, None, 0.45, 0.80)
DURATIONS = ("permanent", "long", "medium", "short", "instantaneous")
# Material: k_mod by service class and load duration (Table 3.1), k_def by service class (Table 3.2), γ_M (Table 2.3)
MATERIALS = {
    "solid_timber": (_K_LIKE_TIMBER, {1: 0.60, 2: 0.80, 3: 2.00}, 1.3),
    "glulam": (_K_LIKE_TIMBER, {1: 0.60, 2: 0.80, 3: 2.00}, 1.25),
    "lvl": (_K_LIKE_TIMBER, {1: 0.60, 2: 0.80, 3: 2.00}, 1.2),
    "plywood_636_1": ({1: _K_LIKE_TIMBER[1]}, {1: 0.80}, 1.2),
    "plywood_636_2": ({1: _K_LIKE_TIMBER[1], 2: _K_LIKE_TIMBER[2]}, {1: 0.80, 2: 1.00}, 1.2),
    "plywood_636_3": (_K_LIKE_TIMBER, {1: 0.80, 2: 1.00, 3: 2.50}, 1.2),
    "osb_2": ({1: _K_LOW}, {1: 2.25}, 1.2),
    "osb_3_4": ({1: _K_FAIR, 2: _K_FAIR_WET}, {1: 1.50, 2: 2.25}, 1.2),
    "particleboard_p4": ({1: _K_LOW}, {1: 2.25}, 1.3),
    "particleboard_p5": ({1: _K_LOW, 2: _K_LOW_WET}, {1: 2.25, 2: 3.00}, 1.3),
    "particleboard_p6": ({1: _K_FAIR}, {1: 1.50}, 1.3),
    "particleboard_p7": ({1: _K_FAIR, 2: _K_FAIR_WET}, {1: 1.50, 2: 2.25}, 1.3),
    "hardboard_la": ({1: _K_LOW}, {1: 2.25}, 1.3),
    "hardboard_hla": ({1: _K_LOW, 2: _K_LOW_WET}, {1: 2.25, 2: 3.00}, 1.3),
    "medium_board_la": ({1: _K_FIBRE}, {1: 3.00}, 1.3),
    "medium_board_hls": ({1: _K_FIBRE, 2: _K_FIBRE_WET}, {1: 3.00, 2: 4.00}, 1.3),
    "mdf_la": ({1: _K_FIBRE}, {1: 2.25}, 1.3),
    "mdf_hls": ({1: _K_FIBRE, 2: _K_FIBRE_WET}, {1: 2.25, 2: 3.00}, 1.3),
}
MATERIAL = Param(
    "material",
    "Timber or board. plywood_636_1 to _3: types of EN 636. osb_2, osb_3_4: EN 300. particleboard_p4 to _p7: EN 312. "
    "la is the board for dry rooms and hla or hls the one for humid rooms.",
    kind="choice",
    choices=tuple(MATERIALS),
)
SERVICE_CLASS = Param(
    "service_class",
    "1: heated rooms, timber mostly below 12 % moisture. 2: under a roof but not heated, below 20 %. 3: wetter, as "
    "in the open.",
    kind="choice",
    choices=("1", "2", "3"),
)
DURATION = Param(
    "load_duration",
    "Class of the shortest load in the combination. permanent: self-weight; long: storage; medium: floor load; "
    "short: snow or wind; instantaneous: accidents. National Annexes sort snow and wind their own way.",
    kind="choice",
    choices=DURATIONS,
)
TIMBER = Param(
    "timber",
    "solid (sawn timber), glulam (glued laminated timber) or lvl (laminated veneer lumber).",
    kind="choice",
    choices=("solid", "glulam", "lvl"),
)
WIDTH = positive("width", "Width of the section, across the bending direction.", "mm", "b")
DEPTH = positive("depth", "Depth of the section, in the bending direction.", "mm", "h")
F_CD = positive("compressive_strength", "Design compressive strength along the grain.", "MPa", "f_c,0,d")
F_VD = positive("shear_strength", "Design shear strength.", "MPa", "f_v,d")
F_MD = positive(
    "bending_strength", "Design bending strength for the strong axis, from mechanical/J-5101.", "MPa", "f_m,y,d"
)
F_MZD = positive(
    "bending_strength_weak",
    "Design bending strength for the weak axis, if its size factor differs. Without it the strong axis counts.",
    "MPa",
    "f_m,z,d",
    required=False,
)
E_05 = positive("modulus_5", "Modulus of elasticity along the grain, 5 % value.", "MPa", "E_0,05")
MOMENT_Y = not_negative(
    "moment", "Design moment about the strong axis.", "kN*m", "M_y", required=False, default=0.0, default_reason="none"
)
MOMENT_Z = not_negative(
    "moment_weak",
    "Design moment about the weak axis.",
    "kN*m",
    "M_z",
    required=False,
    default=0.0,
    default_reason="none",
)


def board(calc_id: str, material: str, service_class: str):
    """k_mod row, k_def and γ_M of a material in a service class."""
    durations, creep, factor = MATERIALS[material]
    row = int(service_class)
    if row not in durations:
        raise scope_error(
            calc_id, "this material may not be used in this service class.", "Choose a moisture-proof one."
        )
    return durations[row], creep[row], factor


def bending_stresses(v) -> tuple[float, float]:
    """Stress in MPa from the moments about the strong and the weak axis of a rectangle."""
    width, depth = v["width"], v["depth"]
    return 6e6 * v["moment"] / (width * depth**2), 6e6 * v["moment_weak"] / (depth * width**2)


def two_axes(axial: float, strong: float, weak: float, k_m: float) -> float:
    """Larger of the two interaction sums for bending about both axes with an axial part."""
    return axial + max(strong + k_m * weak, k_m * strong + weak)


def column_factor(relative: float, timber: str) -> float:
    """Factor k_c for buckling, equations 6.25 to 6.29."""
    if relative <= 0.3:
        return 1.0
    k = 0.5 * (1.0 + (0.2 if timber == "solid" else 0.1) * (relative - 0.3) + relative**2)
    return 1.0 / (k + math.sqrt(k**2 - relative**2))


def torsion_inertia(ratio: float) -> float:
    """Coefficient β of the torsion constant β·long·short³ of a rectangle with this ratio of the sides (Saint-Venant)."""
    series = sum(math.tanh(n * math.pi * ratio / 2.0) / n**5 for n in range(1, 60, 2))
    return (1.0 - 192.0 / (math.pi**5 * ratio) * series) / 3.0


def torsion_modulus(long: float, short: float) -> float:
    """Coefficient α of the torsion modulus α·long·short² of a rectangle (Saint-Venant)."""
    ratio, edge = long / short, 0.0
    for n in range(1, 60, 2):
        x = n * math.pi * ratio / 2.0
        edge += 1.0 / (math.cosh(x) * n**2) if x < 300.0 else 0.0
    return torsion_inertia(ratio) / (1.0 - 8.0 / math.pi**2 * edge)


# ---- GB 50005 (China) ----
_LIBRARY = "https://www.yuanlin8.com/guifan/jiegou/"
_MOHURD = "Ministry of Housing and Urban-Rural Development of the PRC"
gb50005 = _read("GB 50005-2017, Standard for design of timber structures", _MOHURD, 2017, _LIBRARY + "92f4ec9de3.html")
GB_SCOPE = (
    "Follows GB 50005-2017. GB 55005-2021 has applied on top since 2022 and replaced some clauses, among them the "
    "ones that make the strength tables mandatory; it gives principles and no other values."
)
# Grade: bending, compression, tension, shear, bearing across the grain (whole face, part of a face, washer), E
GB_GRADES = {  # Table 4.3.1-3
    "TC17A": (17.0, 16.0, 10.0, 1.7, 2.3, 3.5, 4.6, 10000.0),
    "TC17B": (17.0, 15.0, 9.5, 1.6, 2.3, 3.5, 4.6, 10000.0),
    "TC15A": (15.0, 13.0, 9.0, 1.6, 2.1, 3.1, 4.2, 10000.0),
    "TC15B": (15.0, 12.0, 9.0, 1.5, 2.1, 3.1, 4.2, 10000.0),
    "TC13A": (13.0, 12.0, 8.5, 1.5, 1.9, 2.9, 3.8, 10000.0),
    "TC13B": (13.0, 10.0, 8.0, 1.4, 1.9, 2.9, 3.8, 9000.0),
    "TC11A": (11.0, 10.0, 7.5, 1.4, 1.8, 2.7, 3.6, 9000.0),
    "TC11B": (11.0, 10.0, 7.0, 1.2, 1.8, 2.7, 3.6, 9000.0),
    "TB20": (20.0, 18.0, 12.0, 2.8, 4.2, 6.3, 8.4, 12000.0),
    "TB17": (17.0, 16.0, 11.0, 2.4, 3.8, 5.7, 7.6, 11000.0),
    "TB15": (15.0, 14.0, 10.0, 2.0, 3.1, 4.7, 6.2, 10000.0),
    "TB13": (13.0, 12.0, 9.0, 1.4, 2.4, 3.6, 4.8, 8000.0),
    "TB11": (11.0, 10.0, 8.0, 1.3, 2.1, 3.2, 4.1, 7000.0),
}
GB_WOOD = Param(
    "wood",
    "strong: sawn timber or logs of TC15, TC17 and TB20. other_sawn: TC11, TC13, TB11, TB13, TB15 and TB17. "
    "dimension: dimension lumber, imported sawn and structural timber. glulam: graded glued laminated timber.",
    kind="choice",
    choices=("strong", "other_sawn", "dimension", "glulam"),
)
GB_E_K = positive(
    "modulus_k",
    "Characteristic modulus of elasticity from Annex E. Needed for dimension lumber and glulam.",
    "MPa",
    "E_k",
    required=False,
)
# Table 5.1.4: a_c, b_c, c_c, β and E_k/f_ck
GB_COLUMN = {
    "strong": (0.92, 1.96, 4.13, 1.00, 330.0),
    "other_sawn": (0.95, 1.43, 5.28, 1.00, 300.0),
    "dimension": (0.88, 2.44, 3.68, 1.03, None),
    "glulam": (0.91, 3.69, 3.45, 1.05, None),
}
# Table 4.3.9-3: largest depth in mm; bending at 40 and 65 mm width and at 90 mm; compression; tension
GB_SIZE = (
    (90.0, 1.5, 1.5, 1.15, 1.5),
    (115.0, 1.4, 1.4, 1.1, 1.4),
    (140.0, 1.3, 1.3, 1.1, 1.3),
    (185.0, 1.2, 1.2, 1.05, 1.2),
    (235.0, 1.1, 1.2, 1.0, 1.1),
    (285.0, 1.0, 1.1, 1.0, 1.0),
)


def gb_size_factors(calc_id: str, width: float, depth: float) -> tuple[float, float, float]:
    """Size factors of dimension lumber for bending, compression and tension; between two sizes the larger counts."""
    if depth > 285.0 or width > 90.0:
        raise scope_error(calc_id, "Table 4.3.9-3 ends at 90 mm by 285 mm.", "Use a grade for larger sections.")
    row = next(r for r in GB_SIZE if depth <= r[0])
    return (row[1] if width <= 65.0 else row[2]), row[3], row[4]


def gb_ratio(calc_id: str, v, strength: str, sawn: float | None) -> float:
    """E_k over the characteristic strength, fixed for sawn timber and logs."""
    if sawn is not None:
        return sawn
    if v["modulus_k"] is None or v[strength] is None:
        raise missing(calc_id, f"this timber needs modulus_k and {strength}.", "Take both from Annex E of GB 50005.")
    return v["modulus_k"] / v[strength]


def gb_column_factor(calc_id: str, v, slenderness: float) -> float:
    """Stability factor φ of a column, equations 5.1.4-1 to 5.1.4-4."""
    a, b, c, beta, sawn = GB_COLUMN[v["wood"]]
    stiffness = beta * gb_ratio(calc_id, v, "compressive_strength_k", sawn)
    if slenderness > c * math.sqrt(stiffness):
        return a * math.pi**2 * stiffness / slenderness**2
    return 1.0 / (1.0 + slenderness**2 / (b * math.pi**2 * stiffness))


# Tables 6.1.2 and 6.1.3: shear length over notch depth, factor ψ_v
GB_STEP_SINGLE = ((4.5, 5.0, 6.0, 7.0, 8.0), (0.95, 0.89, 0.77, 0.70, 0.64))
GB_STEP_DOUBLE = ((6.0, 7.0, 8.0, 10.0), (1.00, 0.93, 0.85, 0.71))
STEP_FORCE = positive("force", "Design compressive force in the strut or rafter.", "kN", "N")
STEP_ANGLE = Param(
    "angle",
    "Angle between the strut and the chord.",
    unit="deg",
    symbol="α",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=59.0,
)
STEP_PRODUCT = Param(
    "product",
    "sawn: chord of sawn timber. log: chord made from a log, with flat faces at the joint.",
    kind="choice",
    choices=("sawn", "log"),
    required=False,
    default="sawn",
    default_reason="a sawn chord",
)
STEP_FC90 = positive(
    "bearing_strength",
    "Design bearing strength across the grain for notched joints, the value for a part of the face.",
    "MPa",
    "f_c,90",
)
FACTORS = {"no": 1.0, "yes": 0.8}  # Table 6.2.5, for moisture above 15 % and for heat
MOIST = Param(
    "moist",
    "yes: the timber has more than 15 % moisture in use.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="dry timber",
)
HOT = Param(
    "hot",
    "yes: production heats the surface of the timber to 40 to 50 °C for long periods.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="normal temperature",
)
GROUP_FACTOR = Param(
    "group_factor",
    "Factor for several fasteners in a row along the force, from Annex K.",
    symbol="k_g",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
    required=False,
    default=1.0,
    default_reason="one fastener in a row",
)
RELATIVE_DENSITY = Param(
    "relative_density",
    "Relative density of the oven-dry timber from Table L.0.1, for example 0.55 for larch from the north-east of "
    "China, 0.42 for Korean pine and spruce-pine-fir, 0.34 for Chinese fir.",
    symbol="G",
    hard_min=0.2,
    hard_max=1.0,
)
PLATE_FORCE = positive("force", "Design force that the plates pass on.", "kN", "T")
PLATE_T = positive(
    "tensile_strength",
    "Design tensile strength of the plates per width, for both plates together and for the direction of the force.",
    "N/mm",
    "t_r",
)
PLATE_WIDTH = positive("plate_width", "Size of the plate at right angles to the chord.", "mm", "w")
CHORD_DEPTH = positive("chord_depth", "Depth of the chord.", "mm", "h")
PLATE_FILLER = Param(
    "filler",
    "yes: a wooden filler as wide as the chord lies below the part of the plate that stands out, for example a web.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="no filler",
)


def on_line(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    """Value on straight lines between the points of a table; outside the table the end values hold."""
    if x <= xs[0]:
        return ys[0]
    for low, high, first, second in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= high:
            return between(first, second, (x - low) / (high - low))
    return ys[-1]


def gb_inclined_strength(calc_id: str, along: float, across: float, angle: float) -> float:
    """Bearing strength at an angle to the grain in degrees, equations 4.3.3-1 and 4.3.3-2."""
    if across > along:
        raise scope_error(
            calc_id, "the strength across the grain is above the one along it.", "Check that the two are not swapped."
        )
    if angle <= 10.0:
        return along
    return along / (1.0 + (along / across - 1.0) * (angle - 10.0) / 80.0 * math.sin(math.radians(angle)))


def gb_step_depth_ok(ctx, v, notch: float) -> None:
    """Limits of 6.1.1 for the depth of a notch at the support of a truss."""
    least = 20.0 if v["product"] == "sawn" else 30.0
    if notch < least or notch > v["depth"] / 3.0 * (1.0 + 1e-9):
        ctx.warn("notch_depth", f"The notch must be at least {least:.0f} mm and at most a third of the chord deep.")


def gb_splice_width(calc_id: str, v) -> tuple[float, float]:
    """Counted width b_t in mm and factor k of the plates at a chord splice, clause 6.3.7."""
    width, chord = v["plate_width"], v["chord_depth"]
    if width <= chord:
        return width, 1.0
    filled = v["filler"] == "yes"
    extra = min(width - chord, 89.0 if filled else 13.0)
    if not filled or extra <= 25.0:
        return chord + extra, 1.0
    if not 65.0 <= chord <= 285.0:
        raise scope_error(calc_id, "Table 6.3.7 covers chords of 65 to 285 mm.", "Use a plate no wider than the chord.")
    depths = (65.0, 90.0, 185.0, 285.0)
    first = on_line(chord, depths, (0.96, 0.962, 0.962, 0.97))
    second = on_line(chord, depths, (-0.228, -0.288, -0.288, -0.079))
    return chord + extra, first + extra / chord * second


# Largest rope effect as a share of the yield part, 8.2.2(2)
ROPE = {"round_nail": 0.15, "square_nail": 0.25, "other_nail": 0.50, "screw": 1.0, "bolt": 0.25, "dowel": 0.0}
FASTENER = Param(
    "fastener",
    "round_nail: smooth round nail. square_nail: square or grooved nail. other_nail: for example a ring nail. "
    "screw, bolt or dowel. It sets how much of the rope effect counts.",
    kind="choice",
    choices=tuple(ROPE),
)
FASTENER_D = positive(
    "diameter", "Diameter of the fastener, for screws the effective one.", "mm", "d", metric_thread=True
)
YIELD_MOMENT = positive(
    "yield_moment",
    "Characteristic yield moment of the fastener, from mechanical/J-7203 for nails and J-7206 for bolts.",
    "N*mm",
    "M_y",
)
AXIAL_K = not_negative(
    "axial_capacity",
    "Characteristic withdrawal capacity of one fastener, for the rope effect. 0 leaves it out.",
    "kN",
    "F_ax",
    required=False,
    default=0.0,
    default_reason="no rope effect",
)
K_MOD = Param(
    "modification_factor",
    "Factor for load duration and moisture from mechanical/J-5101. For two materials the root of their product.",
    symbol="k_mod",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.1,
)
GAMMA_JOINT = Param(
    "material_factor",
    "Partial factor for connections.",
    symbol="γ_M",
    hard_min=1.0,
    required=False,
    default=1.3,
    default_reason="recommended for connections",
)
EFFECTIVE_NUMBER = positive(
    "effective_number",
    "Effective number of fasteners in the joint: rows times n_ef of a row.",
    "1",
    "n_ef",
    required=False,
    default=1.0,
    default_reason="one fastener",
)
RHO_K = positive("density", "Characteristic density of the timber, for example 350 kg/m³ for C24.", "kg/m**3", "ρ_k")


def yield_plus_rope(modes, fastener: str, axial: float) -> tuple[int, float, float]:
    """Governing mode, its capacity with the rope effect and the rope part in N.

    modes holds (number, yield part in N, whether the rope effect belongs to it).
    """
    totals = []
    for number, part, with_rope in modes:
        rope = min(axial / 4.0, ROPE[fastener] * part) if with_rope else 0.0
        totals.append((part + rope, number, rope))
    total, number, rope = min(totals)
    return number, total, rope


def yield_part(embedment: float, thick: float, diameter: float, moment: float, ratio: float) -> float:
    """Yield part in N of the mode with one hinge outside the member that turns, equations 8.6 (d) and 8.7 (j)."""
    root = math.sqrt(
        2.0 * ratio * (1.0 + ratio) + 4.0 * ratio * (2.0 + ratio) * moment / (embedment * diameter * thick**2)
    )
    return 1.05 * embedment * thick * diameter / (2.0 + ratio) * (root - ratio)


def ec5_embedment(density: float, diameter: float, angle: float, wood: str) -> tuple[float, float, float]:
    """Embedment strength for bolts along the grain, factor k_90 and strength at the angle, 8.31 to 8.33."""
    along = 0.082 * (1.0 - 0.01 * diameter) * density
    k_90 = {"softwood": 1.35, "lvl": 1.30, "hardwood": 0.90}[wood] + 0.015 * diameter
    turn = math.radians(angle)
    return along, k_90, along / (k_90 * math.sin(turn) ** 2 + math.cos(turn) ** 2)


def bolts_in_row(count: float, spacing: float | None, diameter: float, angle: float) -> float:
    """Effective number of bolts or dowels in a row along the grain, 8.34 and 8.35."""
    if count == 1 or spacing is None:
        return count
    along = min(count, count**0.9 * (spacing / (13.0 * diameter)) ** 0.25)
    return along + (count - along) * angle / 90.0


BOLT_WOOD = Param(
    "wood",
    "softwood, lvl (laminated veneer lumber) or hardwood.",
    kind="choice",
    choices=("softwood", "lvl", "hardwood"),
    required=False,
    default="softwood",
    default_reason="sawn softwood or glulam",
)
GRAIN_ANGLE = Param(
    "angle",
    "Angle between the force and the grain.",
    unit="deg",
    symbol="α",
    hard_min=0.0,
    hard_max=90.0,
    required=False,
    default=0.0,
    default_reason="force along the grain",
)
TENSILE_K = positive("tensile_strength", "Characteristic tensile strength of the fastener steel.", "MPa", "f_u")


en1995_fire = _read(
    "EN 1995-1-2:2004, Design of timber structures, Part 1-2: General, structural fire design",
    _CEN,
    2004,
    "https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.2.2004.pdf",
)
EC5_FIRE_SCOPE = (
    "Follows the first generation of EN 1995-1-2 for the standard fire curve and the values that it recommends. The "
    "National Annex of your country can set others, and a second generation exists."
)
WALL_HEIGHT = positive("height", "Height of the wall.", "m", "h")
FASTENER_CAPACITY = positive(
    "fastener_capacity",
    "Design shear capacity of one nail or screw at the sheet, from mechanical/J-7201, without the increase for edges.",
    "kN",
    "F_f",
)
FASTENER_SPACING = positive("spacing", "Spacing of the fasteners along the edges of the sheets.", "mm", "s")
RACKING_FORCE = not_negative(
    "force",
    "Design horizontal force at the top of the wall. Brings the utilization and the uplift.",
    "kN",
    "F_v,E",
    required=False,
    default=0.0,
    default_reason="only the capacity is wanted",
)


# ---- Light timber frames, cross-laminated timber and fire to GB 50005 ----
jgj265 = _read("JGJ/T 265-2012, Technical code for light wood trusses", _MOHURD, 2012, _LIBRARY + "60588ab671.html")
beam_theory = Source(
    title="Own derivation from beam theory",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Continuous beams with equal spans; the coefficients were checked by a separate stiffness calculation.",
)
PANEL_DAMP = Param(
    "damp_panels",
    "yes: the panels hold 16 % to 19 % moisture. no: less than 16 %.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="dry panels",
)
FRAME_SPECIES = {"larch_pine": 1.0, "hemlock_fir": 0.9, "spruce_fir": 0.8, "other": 0.7}  # Table 9.2.4-2
FRAME_WOOD = Param(
    "frame_wood",
    "larch_pine: larch, Douglas fir-larch, southern pine, European pine, larch and spruce. hemlock_fir: also "
    "European Douglas fir. spruce_fir: Chinese fir, spruce-pine-fir, radiata pine. other: other North American wood.",
    kind="choice",
    choices=tuple(FRAME_SPECIES),
)
SHORT_LOAD = Param(
    "wind_or_earthquake",
    "yes: wind or earthquake acts, and the strength of the table rises by 1.25.",
    kind="choice",
    choices=("yes", "no"),
    required=False,
    default="yes",
    default_reason="the usual horizontal load",
)
NAIL_RATIO = positive(
    "nail_ratio",
    "Diameter of your nails over that of the table, for nails of another size.",
    "1",
    "r_d",
    required=False,
    default=1.0,
    default_reason="nails of the table",
)


def panel_strength(v) -> float:
    """Factor on the shear strength of the tables in Annexes N and P."""
    factor = 0.8 if v["damp_panels"] == "yes" else 1.0
    factor *= FRAME_SPECIES[v["frame_wood"]] * v["nail_ratio"] ** 2
    return factor * (1.25 if v["wind_or_earthquake"] == "yes" else 1.0)


LAYERS = Param(
    "layers",
    "Layers from the bottom to the top. Boards across the span get along = 0.",
    kind="table",
    fields=(
        positive("thickness", "Thickness of the layer.", "mm", "t_i"),
        Param("along", "1: the boards run along the span. 0: across it.", hard_min=0.0, hard_max=1.0, whole=True),
        positive("modulus", "Modulus of elasticity along the grain.", "MPa", "E_i"),
    ),
    min_rows=3,
    max_rows=15,
)
PANEL_WIDTH = positive(
    "width",
    "Width of the panel that is checked.",
    "mm",
    "b",
    required=False,
    default=1000.0,
    default_reason="1 m strip",
)


def cross_laminated(calc_id: str, v) -> tuple[float, float, list[tuple[float, float, float]]]:
    """Depth, bending stiffness for 1 mm of width, and the layers along the span as (E, t, e)."""
    rows = v["layers"]
    if any(
        abs(a["thickness"] - b["thickness"]) > 1e-6
        or a["along"] != b["along"]
        or (a["along"] == 1.0 and abs(a["modulus"] - b["modulus"]) > 1e-6)
        for a, b in zip(rows, reversed(rows), strict=True)
    ):
        raise scope_error(calc_id, "the layers must be the same from both faces.", "Give a symmetrical layup.")
    if rows[0]["along"] == 0.0:
        raise scope_error(calc_id, "the outer layers must run along the span.", "Turn the panel, or drop these layers.")
    depth = sum(row["thickness"] for row in rows)
    along, stiffness, level = [], 0.0, -depth / 2.0
    for row in rows:
        thick, centre = row["thickness"], level + row["thickness"] / 2.0
        level += thick
        if row["along"] == 1.0:
            along.append((row["modulus"], thick, centre))
            stiffness += row["modulus"] * (thick**3 / 12.0 + thick * centre**2)
    return depth, stiffness, along


def gb_bent_column(push: float, side: float, offset: float, phi: float) -> tuple[float, float]:
    """Strength and stability of 5.3.2 from N/(A f_c), M_0/(W f_m), N e_0/(W f_m) and the factor φ."""
    bend = side + offset
    grow = 1.0 + math.sqrt(push)
    reduction = max(1.0 - bend / grow, 0.0) ** 2 * max(1.0 - offset / grow, 0.0)
    return push + bend, push / (phi * max(reduction, 1e-6))


# ---- Timber to the Indian code IS 883 ----
is883 = _read(
    "IS 883:2016, Design of structural timber in building: Code of practice",
    "Bureau of Indian Standards",
    2016,
    "https://archive.org/stream/gov.in.is.883.2016/is.883.2016_djvu.txt",
)
IS_SCOPE = (
    "Follows IS 883:2016, a code of permissible stresses: loads and moments are working values, without load factors."
)
IS_FCP = positive(
    "compressive_strength", "Permissible compression along the grain, with its factors from J-5201.", "MPa", "f_cp"
)
IS_E = positive("modulus", "Modulus of elasticity, for columns with the factor for duration.", "MPa", "E")
IS_FORCE = not_negative("force", "Axial compression under working loads.", "kN", "N")
IS_LENGTH = positive("length", "Unsupported length of the column between hinged ends.", "m", "S")


def is_column_stress(ratio: float, strength: float, modulus: float, restraint: float = 1.0) -> tuple[float, float, str]:
    """Permissible stress of a solid or spaced column, the limit K_8 or K_10, and the class (7.6.1 and 7.6.3)."""
    limit = 0.584 * math.sqrt(restraint * modulus / strength)
    if ratio <= 11.0:
        return strength, limit, "short"
    if ratio <= limit:
        return strength * (1.0 - (ratio / limit) ** 4 / 3.0), limit, "intermediate"
    # The printed equation for long columns starts at 0.96 f_cp, where the one for intermediate columns ends at 2/3 f_cp.
    return min(2.0 / 3.0 * strength, 0.329 * restraint * modulus / ratio**2), limit, "long"


# ---- Timber to the American standard NDS ----
nds2024 = _read(
    "ANSI/AWC NDS-2024, National Design Specification for Wood Construction",
    "American Wood Council",
    2024,
    "https://awc.org/resources/2024-nds/",
)
NDS_SCOPE = "Follows NDS 2024 with its errata to September 2026. Take loads and design values from one method, ASD or LRFD, and never mix them."
NDS_E_MIN = positive(
    "modulus_min", "Adjusted modulus for stability, E_min' of the reference table with its factors.", "MPa", "E_min'"
)
NDS_COLUMN_C = {"sawn": 0.8, "round_pole": 0.85, "glulam": 0.9}


def nds_stability(ratio: float, c: float) -> float:
    """Stability factor of a beam (c = 0.95) or a column from the buckling stress over the strength."""
    half = (1.0 + ratio) / (2.0 * c)
    # The same root as printed, written so that it stays exact when the buckling stress is very small or very large.
    return ratio / c / (half + math.sqrt(half**2 - ratio / c))


NDS_JOINT_SCOPE = "Follows NDS 2024 with its errata to September 2026. The specific gravity comes from Table 12.3.3A with the 2026 addenda, for example 0.55 southern pine, 0.50 Douglas fir-larch, 0.43 hem-fir, 0.42 spruce-pine-fir."
NDS_FACTOR = positive(
    "factor",
    "Product of the other factors. ASD: C_D·C_M·C_t with C_D of 1.6 at most. LRFD: 3.32·0.65·λ·C_M·C_t.",
    "1",
    "k_a",
    default=1.0,
    default_reason="ASD, ten-year load, dry and not hot",
)
QUARTER_INCH = 6.35 * (1.0 - 1e-9)
PSI = 0.006894757293168361


def dowel_yield(d: float, main: tuple, side: tuple, bending: float, terms: tuple, double: bool) -> dict[str, float]:
    """Yield limit equations of NDS Table 12.3.1A, in N. ``main`` and ``side`` hold the length and the bearing strength,
    ``terms`` the reduction terms of modes I, II and III to IV. Mode II and III_m are 0 in double shear."""
    (long, f_main), (short, f_side) = main, side
    crush, turn, bend = terms
    r = f_main / f_side
    t = long / short
    k1 = (math.sqrt(r + 2.0 * r**2 * (1.0 + t + t**2) + t**2 * r**3) - r * (1.0 + t)) / (1.0 + r)
    hinge = 2.0 * bending * d**2 / (3.0 * f_main)
    k2 = math.sqrt(2.0 * (1.0 + r) + hinge * (1.0 + 2.0 * r) / long**2) - 1.0
    k3 = math.sqrt(2.0 * (1.0 + r) / r + hinge * (2.0 + r) / short**2) - 1.0
    planes = 2.0 if double else 1.0
    return {
        "mode_1m": d * long * f_main / crush,
        "mode_1s": planes * d * short * f_side / crush,
        "mode_2": 0.0 if double else k1 * d * short * f_side / turn,
        "mode_3m": 0.0 if double else k2 * d * long * f_main / (1.0 + 2.0 * r) / bend,
        "mode_3s": planes * k3 * d * short * f_main / (2.0 + r) / bend,
        "mode_4": planes * d**2 / bend * math.sqrt(2.0 * f_main * bending / (3.0 * (1.0 + r))),
    }


# ---- American wind and seismic provisions, and fire design ----
sdpws2027 = _read(
    "ANSI/AWC SDPWS-2027, Special Design Provisions for Wind and Seismic",
    "American Wood Council",
    2027,
    "https://awc.org/resources/2027-sdpws/",
)
fds2024 = _read(
    "ANSI/AWC FDS-2024, Fire Design Specification for Wood Construction",
    "American Wood Council",
    2024,
    "https://web-media.awc.org/wp-content/uploads/2023/11/17210021/AWC_FDS2024_with-Commentary_20240710_AWCWebsite.pdf",
)
SDPWS_SCOPE = "Follows SDPWS 2027. Take the force from the same load type and method, ASD or LRFD, as the strength."
SDPWS_LOAD = Param("load", "What the force comes from.", kind="choice", choices=("wind", "seismic"))
SDPWS_METHOD = Param(
    "method",
    "Design method of the force.",
    kind="choice",
    choices=("ASD", "LRFD"),
    required=False,
    default="ASD",
    default_reason="allowable stress design",
)
SDPWS_NOMINAL = positive(
    "nominal_shear",
    "Nominal unit shear capacity from the tables of SDPWS for the sheathing and its nails.",
    "kN/m",
    "ν_n",
)
SDPWS_GRAVITY = Param(
    "gravity",
    "Specific gravity of the framing. Below 0.5 it lowers the value of wood structural panels.",
    symbol="G",
    required=False,
    default=0.5,
    default_reason="Douglas fir-larch, no reduction",
    hard_min=0.31,
    hard_max=0.73,
)


def sdpws_factor(load: str, method: str) -> float:
    """Factor on the nominal shear capacity, 4.1.4."""
    if load == "seismic":
        return 1.0 / 2.8 if method == "ASD" else 0.5
    return 0.5 if method == "ASD" else 0.8


esr1336 = _read(
    "ESR-1336, Joint Evaluation Report, BCI Prefabricated Wood I-Joists",
    "ICC Evaluation Service",
    2023,
    "https://www.icc-es.org/wp-content/uploads/report-directory/ESR-1336.pdf",
)


_IS_SCANS = "https://law.resource.org/pub/in/bis/S03/"
_BIS = "Bureau of Indian Standards"
is2366 = _read(
    "IS 2366:1983, Code of practice for nail-jointed timber construction", _BIS, 1983, _IS_SCANS + "is.2366.1983.pdf"
)
is11096 = _read(
    "IS 11096:1984, Code of practice for design and construction of bolt jointed timber construction",
    _BIS,
    1984,
    _IS_SCANS + "is.11096.1984.pdf",
)
is4983 = _read(
    "IS 4983:1968, Code of practice for design and construction of nailed laminated timber beams",
    _BIS,
    1968,
    _IS_SCANS + "is.4983.1968.pdf",
)
is3670 = _read(
    "IS 3670:1989, Construction of timber floors: Code of practice", _BIS, 1989, _IS_SCANS + "is.3670.1989.pdf"
)
sp33 = _read("SP 33:1986, Handbook on timber engineering", _BIS, 1986, _IS_SCANS + "is.sp.33.1986.pdf")
IS_DURATION = {"normal": 1.0, "two_months": 1.15, "seven_days": 1.25, "wind_earthquake": 1.33, "impact": 2.0}


def whole_up(x: float) -> int:
    """Next whole number, with room for rounding in the last digits."""
    return math.ceil(x - 1e-9)


# ---- Eurocode: composite parts, statics ----
en1995_bridge = _read(
    "EN 1995-2:2004, Design of timber structures, Part 2: Bridges",
    _CEN,
    2004,
    "https://www.phd.eng.br/wp-content/uploads/2015/02/en.1995.2.2004.pdf",
)
TIMBER_STATICS = Source(
    title="Statics of rigid bodies and of elastic sections",
    license_status="own_derivation",
    note="Balance of forces and moments with plane sections, derived for this page.",
)


def lateral_factor(relative: float) -> float:
    """Factor k_crit for a beam that tips sideways, equation 6.34."""
    if relative <= 0.75:
        return 1.0
    return 1.56 - 0.75 * relative if relative <= 1.4 else 1.0 / relative**2


# ---- Glued laminated timber to GB/T 50708 ----
gb50708 = _read(
    "GB/T 50708-2012, Technical code of glued laminated timber structures", _MOHURD, 2012, _LIBRARY + "58efafb548.html"
)
GLU_SCOPE = (
    "Follows GB/T 50708-2012. GB 50005-2017 has its own rules and strength tables for glulam, with other grade "
    "names; take strengths and rules from one of the two."
)
GLU_E = positive("modulus", "Design modulus of elasticity.", "MPa", "E")
GLU_ENDS = {  # Table 5.4.7, the same as Table 5.1.6 of GB 50005; None: any other support
    "fixed_at_large_end": 0.7,
    "fixed_at_small_end": 0.3,
    "pinned_one_taper": 0.5,
    "pinned_two_tapers": 0.7,
    "other": None,
}
ENDS = Param(
    "ends",
    "fixed_at_large_end or fixed_at_small_end: the other end is pinned or free. pinned_one_taper: pinned ends, "
    "smaller towards one of them. pinned_two_tapers: pinned ends, smaller towards both. other: anything else.",
    kind="choice",
    choices=tuple(GLU_ENDS),
    required=False,
    default="other",
    default_reason="the rule for any support",
)


def effective_side(small: float, large: float, ends: str) -> float:
    """Side of the even column that stands for a tapered one."""
    a = GLU_ENDS[ends]
    share = 1.0 / 3.0 if a is None else a - 0.15 * (1.0 - small / large)
    return small + (large - small) * share


def _glu_curve(ratio: float, c: float) -> float:
    """Smaller root of the stability curve that beams (c = 0.95) and columns (c = 0.9) share."""
    middle = (1.0 + ratio) / (2.0 * c)
    return ratio / c / (middle + math.sqrt(middle**2 - ratio / c))


def glu_beam(
    calc_id: str, length: float, depth: float, width: float, modulus: float, strength: float, gain: float = 1.0
) -> tuple[float, float, float]:
    """Slenderness, critical stress and factor φ_l of a beam, 5.1.4. The length is in mm."""
    slender = math.sqrt(length * depth) / width
    if slender > 50.0 * (1.0 + 1e-9):
        raise scope_error(calc_id, "the slenderness of the beam is above 50.", "Hold it closer or make it wider.")
    critical = gain * 0.67 * modulus / slender**2
    return slender, critical, _glu_curve(critical / strength, 0.95)


def glu_column(calc_id: str, slender: float, modulus: float, strength: float, gain: float = 1.0) -> tuple[float, float]:
    """Critical stress and factor φ of a column with the ratio l_0/b, 5.4.4 and 5.4.5."""
    if slender > 50.0 * (1.0 + 1e-9):
        raise scope_error(calc_id, "l_0/b is above 50.", "Hold the column closer or make it thicker.")
    critical = gain * 0.47 * modulus / slender**2
    return critical, _glu_curve(critical / strength, 0.9)


GROUP_SIDE = Param(
    "side_material",
    "wood or steel side members.",
    kind="choice",
    choices=("wood", "steel"),
    required=False,
    default="wood",
    default_reason="timber on timber",
)


def gb_group_factor(count: int, main: float, side: float, steel: bool, plate: bool = False) -> float:
    """Factor k_g of a row by the equation behind the tables of Annex K (GB 50005) and Annex F (GB/T 50708).

    The areas are in mm². The tables hold for 25 mm bolts 100 mm apart or 102 mm shear plates 230 mm apart, timber
    with 1.4 million psi and steel with 30 million psi. The equation gives every printed value to 0.01.
    """
    if count == 1:
        return 1.0
    pound = 4.4482216152605 / 25.4
    slip = (500000.0 if plate else 270000.0 if steel else 180000.0) * pound
    first, second = 1.4e6 * PSI * main, (30e6 if steel else 1.4e6) * PSI * side
    ratio = min(first / second, second / first)
    excess = slip * (228.6 if plate else 101.6) / 2.0 * (1.0 / first + 1.0 / second)
    m = 1.0 / (1.0 + excess + math.sqrt(excess * (excess + 2.0)))
    total = math.fsum(m**k for k in range(2 * count))
    return m * total * (1.0 + ratio) / (count * ((1.0 + ratio * m**count) * (1.0 + m) - 1.0 + m ** (2 * count)))


def group_outside(count: int, main: float, side: float, steel: bool) -> bool:
    """Whether a row lies outside the printed tables."""
    ratio = main / side if steel else min(main / side, side / main)
    low, high = (12.0, 50.0) if steel else (0.5, 1.0)
    return count > 12 or not low * (1.0 - 1e-9) <= ratio <= high * (1.0 + 1e-9)


BOLT_YIELD_PARTIAL = {"bolt": (4.38, 3.63, 2.22, 1.88), "nail": (3.42, 2.83, 2.22, 1.88)}  # Table 6.2.7


def gb_dowel_plane(
    diameter: float, side: tuple, main: tuple, steel_yield: float, fastener: str, double: bool
) -> tuple[float, int]:
    """Reference capacity of a shear plane in kN and its yield mode, 6.2.5 to 6.2.7; members as (thickness, embedment)."""
    ratio, thick = main[1] / side[1], main[0] / side[0]
    steel = 1.647 * steel_yield / (3.0 * side[1])
    slender = steel * (diameter / side[0]) ** 2
    # The standard prints 1 + 2R_e under the root, equilibrium gives 2 + R_e; the smaller one counts, as in J-7004.
    inner = 2.0 * (1.0 + ratio) + min(1.0 + 2.0 * ratio, 2.0 + ratio) * slender
    third = ratio / (2.0 + ratio) * (math.sqrt(inner / ratio) - 1.0)
    factors = {1: min(ratio * thick, 2.0) / 2.0 if double else min(ratio * thick, 1.0)}
    if not double:
        root = math.sqrt(ratio + 2.0 * ratio**2 * (1.0 + thick + thick**2) + thick**2 * ratio**3)
        factors[2] = (root - ratio * (1.0 + thick)) / (1.0 + ratio)
        inner = 2.0 * (1.0 + ratio) + (1.0 + 2.0 * ratio) * slender / (ratio * thick**2)
        third = min(third, thick * ratio / (1.0 + 2.0 * ratio) * (math.sqrt(inner) - 1.0))
    factors[3] = third
    factors[4] = diameter / side[0] * math.sqrt(steel * ratio / (1.0 + ratio))
    partial = BOLT_YIELD_PARTIAL[fastener]
    mode = min(factors, key=lambda number: factors[number] / partial[number - 1])
    return factors[mode] / partial[mode - 1] * side[0] * diameter * side[1] / 1000.0, mode


# ---- Timber frame walls and historic timber (China) ----
gb50361 = _read(
    "GB/T 50361-2018, Technical standard for infilling walls with timber framework",
    _MOHURD,
    2018,
    "https://www.yuanlin8.com/guifan/jianzhu/38769749a6.html",
)
gb50165 = _read(
    "GB/T 50165-2020, Technical standard for maintenance and strengthening of historic timber buildings",
    _MOHURD,
    2020,
    _LIBRARY + "49db964dfe.html",
)


EC5_BRIDGE_SCOPE = (
    "Follows the first generation of EN 1995-2 for timber bridges and the values that it recommends. The National "
    "Annex of your country can set others, and a second generation exists."
)
EC5_PARAMETRIC_SCOPE = (
    "Follows the first generation of EN 1995-1-2, Annex A, for a room fire with cooling and bare softwood. The National "
    "Annex of your country can forbid the annex or set other values, and a second generation exists."
)


# ---- poles, piles, repairs and tests ----
is5978 = _read(
    "IS 5978:1970, Code of practice for design of wood poles for overhead power and telecommunication lines",
    _BIS,
    1970,
    _IS_SCANS + "is.5978.1970.pdf",
)
is7683 = _read(
    "IS 7683:1975, Code of practice for nail-jointed timber posts for overhead electric distribution lines",
    _BIS,
    1975,
    _IS_SCANS + "is.7683.1975.pdf",
)
is2911_2 = _read(
    "IS 2911 (Part 2):2021, Design and construction of pile foundations: Timber piles",
    _BIS,
    2021,
    _IS_SCANS + "is.2911.2.2021.pdf",
)
jgj426 = _read(
    "JGJ/T 426-2018, Technical standard for the strengthening of dangerous rural houses",
    _MOHURD,
    2018,
    _LIBRARY + "a3b11e7603.html",
)
KGF = 9.80665  # N
F_CK = positive(
    "compressive_strength_k",
    "Characteristic compressive strength from Annex E. Needed for dimension lumber and glulam.",
    "MPa",
    "f_ck",
    required=False,
)


def tolerance_factor(count: int) -> float:
    """Factor k of m - k·S for the 5 % value at 75 % confidence, from the noncentral t distribution."""
    shift, free = 1.6448536269514722 * math.sqrt(count), count - 1
    top = 1.0 + 9.0 / math.sqrt(2.0 * free)
    steps = 2000
    size = top / steps
    level = math.log(2.0) + free / 2.0 * math.log(free / 2.0) - math.lgamma(free / 2.0)
    points = []
    for i in range(1, steps + 1):  # density of S/σ, by Simpson's rule
        x = i * size
        weight = 1.0 if i == steps else 4.0 if i % 2 else 2.0
        points.append((x, weight * size / 3.0 * math.exp(level + (free - 1) * math.log(x) - free * x * x / 2.0)))
    low, high = 1.0, 10.0
    for _ in range(50):
        middle = 0.5 * (low + high)
        chance = sum(w * 0.5 * math.erfc((shift - middle * math.sqrt(count) * x) / math.sqrt(2.0)) for x, w in points)
        if chance < 0.75:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


# ---- American truss plates and truss chords, from a specification of 1985 ----
tpi1985 = _read(
    "TPI 1-1985 (TPI-85), Design specification for metal plate connected wood trusses",
    "Truss Plate Institute",
    1985,
    "https://law.resource.org/pub/us/cfr/ibr/006/tpi.1985.pdf",
)
TPI_SCOPE = (
    "Follows an American specification of 1985 with allowable stresses. ANSI/TPI 1-2022 is the present one, so use "
    "the result to understand or check old trusses, not for a new design."
)
