"""Tables, rules and sources that the masonry calculations share (IDs J-1xxx to J-4xxx).

Forces are in kN, lengths of sections in mm, heights of walls in m and strengths in MPa.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ..foundations._concrete import CONCRETE
from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive  # noqa: F401

gb50003 = _read("GB 50003-2011, Code for design of masonry structures", _MOHURD, 2011, _LIBRARY + "0348447a.html")
gb55007 = _read("GB 55007-2021, General code for masonry structures", _MOHURD, 2021, _LIBRARY + "fa20b540.html")
jgj14 = _read(
    "JGJ/T 14-2011, Technical specification for concrete small-sized hollow block masonry building",
    _MOHURD,
    2011,
    _LIBRARY + "3c8e71f9a7.html",
)
SCOPE = (
    "Follows GB 50003-2011. GB 55007-2021 has replaced its mandatory clauses since 2022 and goes first where the two "
    "differ."
)

# Compressive strength f in MPa for workmanship class B, Tables 3.2.1-1 to 3.2.1-5. Last entry of each row: fresh mortar.
_FIRED = {
    "MU30": {"M15": 3.94, "M10": 3.27, "M7.5": 2.93, "M5": 2.59, "M2.5": 2.26, "fresh": 1.15},
    "MU25": {"M15": 3.60, "M10": 2.98, "M7.5": 2.68, "M5": 2.37, "M2.5": 2.06, "fresh": 1.05},
    "MU20": {"M15": 3.22, "M10": 2.67, "M7.5": 2.39, "M5": 2.12, "M2.5": 1.84, "fresh": 0.94},
    "MU15": {"M15": 2.79, "M10": 2.31, "M7.5": 2.07, "M5": 1.83, "M2.5": 1.60, "fresh": 0.82},
    "MU10": {"M10": 1.89, "M7.5": 1.69, "M5": 1.50, "M2.5": 1.30, "fresh": 0.67},
}
_CONCRETE_BRICK = {
    "MU30": {"M20": 4.61, "M15": 3.94, "M10": 3.27, "M7.5": 2.93, "M5": 2.59, "fresh": 1.15},
    "MU25": {"M20": 4.21, "M15": 3.60, "M10": 2.98, "M7.5": 2.68, "M5": 2.37, "fresh": 1.05},
    "MU20": {"M20": 3.77, "M15": 3.22, "M10": 2.67, "M7.5": 2.39, "M5": 2.12, "fresh": 0.94},
    "MU15": {"M15": 2.79, "M10": 2.31, "M7.5": 2.07, "M5": 1.83, "fresh": 0.82},
}
_AUTOCLAVED = {
    "MU25": {"M15": 3.60, "M10": 2.98, "M7.5": 2.68, "M5": 2.37, "fresh": 1.05},
    "MU20": {"M15": 3.22, "M10": 2.67, "M7.5": 2.39, "M5": 2.12, "fresh": 0.94},
    "MU15": {"M15": 2.79, "M10": 2.31, "M7.5": 2.07, "M5": 1.83, "fresh": 0.82},
}
BRICKS = {
    "fired_solid": _FIRED,
    "fired_perforated": _FIRED,
    "concrete_brick": _CONCRETE_BRICK,
    "autoclaved_brick": _AUTOCLAVED,
}
ALIGNED_BLOCK = {
    "MU20": {"M20": 6.30, "M15": 5.68, "M10": 4.95, "M7.5": 4.44, "M5": 3.94, "fresh": 2.33},
    "MU15": {"M15": 4.61, "M10": 4.02, "M7.5": 3.61, "M5": 3.20, "fresh": 1.89},
    "MU10": {"M10": 2.79, "M7.5": 2.50, "M5": 2.22, "fresh": 1.31},
    "MU7.5": {"M7.5": 1.93, "M5": 1.71, "fresh": 1.01},
    "MU5": {"M5": 1.19, "fresh": 0.70},
}
LIGHT_BLOCK = {
    "MU10": {"M10": 3.08, "M7.5": 2.76, "M5": 2.45, "fresh": 1.44},
    "MU7.5": {"M7.5": 2.13, "M5": 1.88, "fresh": 1.12},
    "MU5": {"M5": 1.31, "fresh": 0.78},
    "MU3.5": {"M5": 0.95, "fresh": 0.56},
}
# Table 3.2.2, MPa: axial tension, bending along toothed joints, bending along bed joints, shear.
JOINT_STRENGTH = {
    "fired_brick": {
        "M10": (0.19, 0.33, 0.17, 0.17),
        "M7.5": (0.16, 0.29, 0.14, 0.14),
        "M5": (0.13, 0.23, 0.11, 0.11),
        "M2.5": (0.09, 0.17, 0.08, 0.08),
    },
    "concrete_brick": {
        "M10": (0.19, 0.33, 0.17, 0.17),
        "M7.5": (0.16, 0.29, 0.14, 0.14),
        "M5": (0.13, 0.23, 0.11, 0.11),
    },
    "autoclaved_brick": {
        "M10": (0.12, 0.24, 0.12, 0.12),
        "M7.5": (0.10, 0.20, 0.10, 0.10),
        "M5": (0.08, 0.16, 0.08, 0.08),
    },
    "block": {"M10": (0.09, 0.11, 0.08, 0.09), "M7.5": (0.08, 0.09, 0.06, 0.08), "M5": (0.07, 0.08, 0.05, 0.06)},
    "rubble": {"M7.5": (0.07, 0.11, None, 0.19), "M5": (0.06, 0.09, None, 0.16), "M2.5": (0.04, 0.07, None, 0.11)},
}
# Partial factor of the material, GB 55007-2021, 2.0.4.
MATERIAL_FACTOR = {"A": 1.5, "B": 1.6, "C": 1.8}
# Correction of the slenderness ratio, Table 5.1.2.
SLENDERNESS_FACTOR = {
    "fired_brick": 1.0,
    "grouted_block": 1.0,
    "concrete_brick_or_block": 1.1,
    "autoclaved_brick": 1.2,
    "fine_stone": 1.2,
    "rough_stone_or_rubble": 1.5,
}
MORTAR_FACTOR = {"M5_or_more": 0.0015, "M2.5": 0.002, "fresh": 0.009}

WORKMANSHIP = Param(
    "workmanship",
    "Class of the workmanship on site, A, B or C (GB 50203). The tables hold for B.",
    kind="choice",
    choices=("A", "B", "C"),
    default="B",
    default_reason="the class for which GB 50003 gives its tables",
)
AREA = positive(
    "section_area",
    "Area of the masonry section. A small section has a lower strength; without it no such reduction is made.",
    "m**2",
    "A",
    False,
)
REINFORCED = Param(
    "reinforced",
    "yes: reinforced masonry, where only a section below 0.2 m² counts as small. no: plain masonry, below 0.3 m².",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="plain masonry",
)
CEMENT_MORTAR = Param(
    "cement_mortar",
    "yes: mortar of cement and sand without lime. It counts below M5 only.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="mortar with lime, for which the tables hold",
)
STAGE = Param(
    "stage",
    "construction: check of a member while the building goes up. service: the finished building.",
    kind="choice",
    choices=("service", "construction"),
    default="service",
    default_reason="the finished building",
)
STRENGTH = positive(
    "strength",
    "Design compressive strength of the masonry with its adjustment factors, for example from mechanical/J-1001.",
    "MPa",
    "f",
)
MASONRY = Param(
    "masonry",
    "Kind of masonry for the slenderness. fine_stone: dressed stone with smooth faces.",
    kind="choice",
    choices=tuple(SLENDERNESS_FACTOR),
)
MORTAR_RANGE = Param(
    "mortar",
    "Grade of the mortar, M, Mb or Ms. fresh: mortar that has not hardened yet.",
    kind="choice",
    choices=tuple(MORTAR_FACTOR),
    default="M5_or_more",
    default_reason="GB 55007 asks for at least M5 in most masonry",
)
SCHEME = Param(
    "scheme",
    "How the cross walls hold the building: rigid, semi_rigid or elastic (mechanical/J-1301).",
    kind="choice",
    choices=("rigid", "semi_rigid", "elastic"),
    default="rigid",
    default_reason="most buildings with cross walls",
)
SPANS = Param(
    "spans",
    "single or several: bays of the building across the wall. It counts for semi_rigid and elastic.",
    kind="choice",
    choices=("single", "several"),
    default="single",
    default_reason="the longer effective height",
)


def scope_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{calc_id}: {text} No result is returned.", hint=hint)


def missing(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("missing_input", f"{calc_id}: {text}", hint=hint)


def wrong(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("invalid_value", f"{calc_id}: {text}", hint=hint)


def look_up(calc_id: str, table: dict, unit: str, mortar: str) -> float:
    """Strength from a table of the code, or an error that lists what the table has."""
    if unit not in table:
        raise wrong(calc_id, f"the table has no {unit} for this kind of unit.", f"It has {', '.join(table)}.")
    if mortar not in table[unit]:
        raise wrong(calc_id, f"the table has no {unit} with mortar {mortar}.", f"It has {', '.join(table[unit])}.")
    return table[unit][mortar]


def adjustment(calc_id: str, v, weak_mortar: float) -> float:
    """Factor γ_a of 3.2.3 (GB 55007, 3.4.1). weak_mortar is the factor for cement mortar below M5."""
    factor = 1.0
    area = v["section_area"]
    if area is not None:
        if v["reinforced"] == "yes" and area < 0.2:
            factor *= area + 0.8
        elif v["reinforced"] == "no" and area < 0.3:
            factor *= area + 0.7
    if v.get("cement_mortar") == "yes" and v["mortar"] == "M2.5":
        factor *= weak_mortar
    if v["stage"] == "construction":
        factor *= 1.1
    return factor


def workmanship_factor(calc_id: str, v, ctx) -> float:
    if v["workmanship"] == "C":
        if v["reinforced"] == "yes":
            raise scope_error(calc_id, "reinforced masonry must not be built to class C.", "Use class A or B.")
        ctx.warn(
            "workmanship_c", "Class C is not allowed for a design working life of 50 years or more (GB 55007, 2.0.7)."
        )
    return MATERIAL_FACTOR["B"] / MATERIAL_FACTOR[v["workmanship"]]


def buckling(ratio: float, relative_eccentricity: float, alpha: float) -> tuple[float, float]:
    """φ and φ_0 of Appendix D.0.1 for the slenderness ratio β and e/h."""
    if ratio <= 3.0:
        return 1.0 / (1.0 + 12.0 * relative_eccentricity**2), 1.0
    axial = 1.0 / (1.0 + alpha * ratio**2)
    extra = math.sqrt((1.0 / axial - 1.0) / 12.0)
    return 1.0 / (1.0 + 12.0 * (relative_eccentricity + extra) ** 2), axial


def wall_height_factor(scheme: str, spans: str, height: float, spacing: float | None, calc_id: str) -> float:
    """H_0/H of a wall without a crane, Table 5.1.3."""
    if scheme == "elastic":
        return 1.5 if spans == "single" else 1.25
    if scheme == "semi_rigid":
        return 1.2 if spans == "single" else 1.1
    if spacing is None:
        raise missing(calc_id, "the rigid scheme needs the spacing of the cross walls.", "Give wall_spacing.")
    if spacing > 2.0 * height:
        return 1.0
    if spacing > height:
        return 0.4 * spacing / height + 0.2
    return 0.6 * spacing / height


def spread_factor(area_ratio: float, limit: float, masonry: str) -> float:
    """γ of 5.2.2 with its upper limits. masonry: solid, grouted_block, open_block or open_perforated."""
    if masonry in ("open_block", "open_perforated"):
        return 1.0
    if masonry == "grouted_block":
        limit = min(limit, 1.5)
    return min(1.0 + 0.35 * math.sqrt(max(area_ratio - 1.0, 0.0)), limit)


BEARING_MASONRY = Param(
    "masonry",
    "solid: solid units, or perforated bricks with their holes filled below the load. grouted_block: hollow blocks grouted below the load to 6.2.13. open_block: hollow blocks without grout. open_perforated: perforated bricks whose holes cannot be filled.",
    kind="choice",
    choices=("solid", "grouted_block", "open_block", "open_perforated"),
)
GROUT = tuple(k.replace("C", "Cb") for k in list(CONCRETE)[:5])


# ---- lintels, cantilevers and reinforced masonry ----
COMPOSITE_FACTOR = (  # Table 8.2.3: height to thickness, then the factor for 0, 0.2, 0.4, 0.6, 0.8 and 1.0 % of bars
    (8.0, (0.91, 0.93, 0.95, 0.97, 0.99, 1.00)),
    (10.0, (0.87, 0.90, 0.92, 0.94, 0.96, 0.98)),
    (12.0, (0.82, 0.85, 0.88, 0.91, 0.93, 0.95)),
    (14.0, (0.77, 0.80, 0.83, 0.86, 0.89, 0.92)),
    (16.0, (0.72, 0.75, 0.78, 0.81, 0.84, 0.87)),
    (18.0, (0.67, 0.70, 0.73, 0.76, 0.79, 0.81)),
    (20.0, (0.62, 0.65, 0.68, 0.71, 0.73, 0.75)),
    (22.0, (0.58, 0.61, 0.64, 0.66, 0.68, 0.70)),
    (24.0, (0.54, 0.57, 0.59, 0.61, 0.63, 0.65)),
    (26.0, (0.50, 0.52, 0.54, 0.56, 0.58, 0.60)),
    (28.0, (0.46, 0.48, 0.50, 0.52, 0.54, 0.56)),
)
GROUTED_STRENGTH = positive(
    "strength",
    "Design compressive strength f_g of the grouted masonry, from mechanical/J-1003.",
    "MPa",
    "f_g",
)
BAR_GRADES = {"HPB300": (270.0, 0.57), "HRB400": (360.0, 0.52)}  # design strength, limit depth of 9.2.4
WALL_WEIGHT = positive(
    "wall_weight",
    "Characteristic weight of one square metre of the wall face, with plaster.",
    "kN/m**2",
    "g_w",
)
TIP_LOAD = not_negative(
    "tip_load",
    "Design load at the free end, for example a railing or a cross beam.",
    "kN",
    "F",
    default=0.0,
    default_reason="no load at the end",
)


def between(low: float, high: float, share: float) -> float:
    return low + (high - low) * share


def composite_factor(ratio: float, percent: float) -> float:
    """Table 8.2.3 with straight lines between its values; below a ratio of 8 the first row holds."""
    ratio, percent = max(ratio, 8.0), min(percent, 1.0)
    row = min(int((ratio - 8.0) / 2.0), len(COMPOSITE_FACTOR) - 2)
    column = min(int(percent / 0.2), 4)
    down, right = (ratio - COMPOSITE_FACTOR[row][0]) / 2.0, percent / 0.2 - column
    first, second = COMPOSITE_FACTOR[row][1], COMPOSITE_FACTOR[row + 1][1]
    return between(
        between(first[column], first[column + 1], right), between(second[column], second[column + 1], right), down
    )


def tipping_distance(embedment: float, depth: float, supported: bool) -> float:
    """Distance of the tipping point from the outer face in mm, 7.4.2 (both lengths in mm)."""
    distance = 0.13 * embedment
    if embedment >= 2.2 * depth:
        distance = min(0.3 * depth, distance)
    return 0.5 * distance if supported else distance


# ---- Eurocode 6 ----
_CEN = "European Committee for Standardization (CEN)"
_EC_COPY = "https://www.phd.eng.br/wp-content/uploads/2015/02/en.1996."
en1996 = _read(
    "EN 1996-1-1:2005, Design of masonry structures, Part 1-1: General rules for reinforced and unreinforced masonry",
    _CEN,
    2005,
    _EC_COPY + "1.1.2005.pdf",
)
en1996_3 = _read(
    "EN 1996-3:2006, Design of masonry structures, Part 3: Simplified calculation methods for unreinforced masonry",
    _CEN,
    2006,
    _EC_COPY + "3.2006.pdf",
)
EC_SCOPE = (
    "Follows the first generation of Eurocode 6 with the values that it recommends. The National Annex of your country "
    "can set others, and a second generation of the code is on its way."
)
EC_UNITS = ("clay", "calcium_silicate", "aggregate_concrete", "aerated_concrete", "manufactured_stone", "natural_stone")
EC_UNIT = Param(
    "unit_material",
    "Material of the bricks or blocks. aerated_concrete: autoclaved aerated concrete.",
    kind="choice",
    choices=EC_UNITS,
)
# Table 3.3, K: general purpose mortar, thin layer mortar, lightweight mortar up to 800 kg/m³ and up to 1300 kg/m³.
EC_K = {
    ("clay", 1): (0.55, 0.75, 0.30, 0.40),
    ("clay", 2): (0.45, 0.70, 0.25, 0.30),
    ("clay", 3): (0.35, 0.50, 0.20, 0.25),
    ("clay", 4): (0.35, 0.35, 0.20, 0.25),
    ("calcium_silicate", 1): (0.55, 0.80, None, None),
    ("calcium_silicate", 2): (0.45, 0.65, None, None),
    ("aggregate_concrete", 1): (0.55, 0.80, 0.45, 0.45),
    ("aggregate_concrete", 2): (0.45, 0.65, 0.45, 0.45),
    ("aggregate_concrete", 3): (0.40, 0.50, None, None),
    ("aggregate_concrete", 4): (0.35, None, None, None),
    ("aerated_concrete", 1): (0.55, 0.80, 0.45, 0.45),
    ("manufactured_stone", 1): (0.45, 0.75, None, None),
    ("natural_stone", 1): (0.45, None, None, None),
}
EC_DESIGN_STRENGTH = positive(
    "strength",
    "Design compressive strength f_d of the masonry: f_k from mechanical/J-1101 over the partial factor.",
    "MPa",
    "f_d",
)
EC_MATERIAL_FACTOR = Param(
    "material_factor",
    "Partial factor of the masonry. EN 1996-1-1 recommends 1.5 to 3.0, by units, mortar and class of the workmanship.",
    symbol="γ_M",
    hard_min=1.0,
)
EC_PERPENDS = Param(
    "perpend_joints",
    "filled or unfilled: the upright joints between the units. Unfilled ones need units that touch each other.",
    kind="choice",
    choices=("filled", "unfilled"),
    default="filled",
    default_reason="upright joints with mortar",
)


def ec_shear_strength(initial: float, stress: float, unit_strength: float, perpends: str) -> tuple[float, float]:
    """Characteristic shear strength and its upper limit in MPa, equations 3.5 and 3.6."""
    share, limit = (1.0, 0.065 * unit_strength) if perpends == "filled" else (0.5, 0.045 * unit_strength)
    return min(share * initial + 0.4 * stress, limit), limit


def _largest(a: float, b: float, c: float, d: float, e: float, limit: float) -> float:
    """Largest value of (a - b·x)·x/(c + d·x + e·x²) for x up to the limit."""
    square = a * e + b * d
    root = math.sqrt((b * c) ** 2 + square * a * c)
    x = min((root - b * c) / square, limit) if square > 0.0 else min(a / (2.0 * b), limit)
    return (a - b * x) * x / (c + d * x + e * x * x)


def _pair(first: int, second: int) -> float:
    return (math.sqrt(1.0 + first) + math.sqrt(1.0 + second)) ** 2


def panel_four_edges(ratio: float, mu: float, left: int, right: int, bottom: int, top: int) -> float:
    """Yield line coefficient of a wall held on four edges; an edge counts 1 if it is continuous, else 0."""
    sides, ends = _pair(left, right), _pair(bottom, top)
    level = _largest(ratio / 2.0, ratio / 6.0, ratio * sides, mu * ends / ratio, 0.0, 1.0)
    upright = _largest(ratio / 2.0, 1.0 / 6.0, mu * ends, ratio * sides, 0.0, ratio)
    return max(level, upright)


def panel_free_edge(ratio: float, mu: float, left: int, right: int, bottom: int) -> float:
    """The same with a free top edge."""
    sides = _pair(left, right)
    inside = _largest(ratio / 2.0, 1.0 / 6.0, mu * (1.0 + bottom), ratio * sides, 0.0, ratio)
    through = _largest(ratio / 2.0, ratio / 6.0, ratio * sides, mu * bottom / ratio, mu / ratio, 1.0)
    return max(inside, through)


# ---- IS 1905 (India) ----
_BIS = "Bureau of Indian Standards"
_IS_COPY = "https://law.resource.org/pub/in/bis/S03/"
is1905 = _read(
    "IS 1905:1987, Code of practice for structural use of unreinforced masonry (third revision)",
    _BIS,
    1987,
    _IS_COPY + "is.1905.1987.pdf",
)
nbc_masonry = _read(
    "SP 7:2005, National Building Code of India, Part 6, Section 4: Masonry",
    _BIS,
    2005,
    _IS_COPY + "is.sp.7.2005.pdf",
)
sp20 = _read("SP 20(S&T):1991, Handbook on masonry design and construction", _BIS, 1991, _IS_COPY + "is.sp.20.1991.pdf")
IS_SCOPE = (
    "Follows IS 1905:1987, a code of permissible stresses: use loads without load factors. The tables were read from "
    "the 1987 print and compared with the National Building Code of 2005; look for later amendments."
)
IS_MORTARS = ("H1", "H2", "M1", "M2", "M3", "L1", "L2")
IS_MORTAR = Param(
    "mortar",
    "Grade of the mortar in Table 1 of the code. Cement to sand is 1:3 for H1 and 1:4 for H2, both with a little "
    "lime, 1:5 for M1, 1:6 for M2, 1:7 for M3 and 1:8 for L1.",
    kind="choice",
    choices=IS_MORTARS,
)
IS_UNIT_STRENGTH = positive(
    "unit_strength",
    "Crushing strength of the bricks or blocks.",
    "MPa",
    "f_u",
)
IS_UNIT_SHAPE = Param(
    "unit_shape",
    "Height of a brick or block over its width, as laid.",
    symbol="r_u",
    required=False,
    default=0.75,
    default_reason="flat bricks, which get no increase",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=4.0,
)
IS_STONE = Param(
    "random_rubble",
    "yes: random rubble masonry, which gets 75 % of the stress.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="bricks, blocks or stones in courses",
)
_IS_UNITS = (3.5, 5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0, 25.0, 30.0, 35.0, 40.0)
IS_BASIC = {  # Table 8, MPa, for the unit strengths above
    "H1": (0.35, 0.50, 0.75, 1.00, 1.16, 1.31, 1.45, 1.59, 1.91, 2.21, 2.50, 3.05),
    "H2": (0.35, 0.50, 0.74, 0.96, 1.09, 1.19, 1.30, 1.41, 1.62, 1.85, 2.10, 2.50),
    "M1": (0.35, 0.50, 0.74, 0.96, 1.06, 1.13, 1.20, 1.27, 1.47, 1.69, 1.90, 2.20),
    "M2": (0.35, 0.44, 0.59, 0.81, 0.94, 1.03, 1.10, 1.17, 1.34, 1.51, 1.65, 1.90),
    "M3": (0.25, 0.41, 0.56, 0.75, 0.87, 0.95, 1.02, 1.10, 1.25, 1.41, 1.55, 1.78),
    "L1": (0.25, 0.36, 0.53, 0.67, 0.76, 0.83, 0.90, 0.97, 1.11, 1.26, 1.40, 1.06),
    "L2": (0.25, 0.31, 0.42, 0.53, 0.58, 0.61, 0.65, 0.69, 0.73, 0.78, 0.85, 0.95),
}
_IS_SLENDER = (6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 27.0)
_IS_ECCENTRIC = (0.0, 1.0 / 24.0, 1.0 / 12.0, 1.0 / 6.0, 0.25, 1.0 / 3.0)
IS_REDUCTION = (  # Table 9: a row for each eccentricity ratio above, a column for each slenderness ratio
    (1.00, 0.95, 0.89, 0.84, 0.78, 0.73, 0.67, 0.62, 0.56, 0.51, 0.45, 0.43),
    (1.00, 0.95, 0.88, 0.83, 0.76, 0.71, 0.64, 0.59, 0.52, 0.47, 0.40, 0.38),
    (1.00, 0.94, 0.87, 0.81, 0.74, 0.68, 0.61, 0.55, 0.48, 0.42, 0.35, 0.33),
    (1.00, 0.93, 0.85, 0.78, 0.70, 0.63, 0.55, 0.48, 0.40, 0.33, 0.25, 0.22),
    (1.00, 0.92, 0.83, 0.75, 0.66, 0.58, 0.49, 0.41, 0.32, 0.24),
    (1.00, 0.91, 0.81, 0.72, 0.66, 0.53, 0.43, 0.34, 0.24),
)
_IS_SHAPES = (0.75, 1.0, 1.5, 2.0)
IS_SHAPE = (  # Table 10: a row for each strength of the units, a column for each shape above
    (5.0, (1.0, 1.2, 1.5, 1.8)),
    (7.5, (1.0, 1.1, 1.3, 1.5)),
    (10.0, (1.0, 1.1, 1.2, 1.3)),
    (15.0, (1.0, 1.0, 1.1, 1.2)),
)


def _on_line(points, values, x: float) -> float:
    """Value at x between the points of a table; the end values hold outside of it."""
    if x <= points[0]:
        return values[0]
    for i in range(1, len(points)):
        if x <= points[i]:
            return between(values[i - 1], values[i], (x - points[i - 1]) / (points[i] - points[i - 1]))
    return values[len(points) - 1]


def is_basic_stress(calc_id: str, v) -> float:
    """Basic compressive stress in MPa, Table 8."""
    if v["unit_strength"] < 3.5:
        raise scope_error(calc_id, "Table 8 starts at units of 3.5 MPa.", "Use stronger bricks or blocks.")
    stress = _on_line(_IS_UNITS, IS_BASIC[v["mortar"]], v["unit_strength"])
    return stress * (0.75 if v["random_rubble"] == "yes" else 1.0)


def is_stress_reduction(calc_id: str, slenderness: float, eccentricity: float) -> float:
    """Stress reduction factor for the slenderness ratio and the eccentricity over the thickness, Table 9."""
    if slenderness > 27.0:
        raise scope_error(calc_id, "the slenderness ratio is above 27.", "Use a thicker wall or closer supports.")
    if eccentricity > 1.0 / 3.0 + 1e-9:
        raise scope_error(calc_id, "the load is off centre by more than t/3.", "Bring the load closer to the middle.")
    ends = [i for i in range(1, 6) if eccentricity <= _IS_ECCENTRIC[i] + 1e-9][0]
    share = min((eccentricity - _IS_ECCENTRIC[ends - 1]) / (_IS_ECCENTRIC[ends] - _IS_ECCENTRIC[ends - 1]), 1.0)
    rows = [IS_REDUCTION[ends - 1], IS_REDUCTION[ends]]
    if any(slenderness > _IS_SLENDER[len(row) - 1] for row in rows[1 if share == 1.0 else 0 :]):
        raise scope_error(
            calc_id,
            "Table 9 gives no factor for a wall this slender with a load this far off centre.",
            "Use a thicker wall or bring the load closer to the middle.",
        )
    low, high = (_on_line(_IS_SLENDER[: len(row)], row, slenderness) for row in rows)
    return between(low, high, share)


def is_shape_factor(unit_strength: float, shape: float) -> float:
    """Shape modification factor, Table 10; 1.0 for units above 15 MPa."""
    if unit_strength > 15.0:
        return 1.0
    return _on_line([s for s, _ in IS_SHAPE], [_on_line(_IS_SHAPES, row, shape) for _, row in IS_SHAPE], unit_strength)


def is_area_factor(area: float) -> float:
    """Area reduction factor for a section in m², clause 5.4.1.2."""
    return min(0.7 + 1.5 * area, 1.0)


def is_tension(mortar: str, boundary_wall: bool) -> float:
    """Permissible tension across the bed joints in MPa, clause 5.4.2."""
    if mortar in ("H1", "H2", "M1"):
        return 0.10 if boundary_wall else 0.07
    if mortar == "M2":
        return 0.07 if boundary_wall else 0.05
    return 0.0


gb50011 = _read(
    "GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    _MOHURD,
    2024,
    _LIBRARY + "2d595270e2.html",
)
gb55002 = _read(
    "GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    _MOHURD,
    2021,
    _LIBRARY + "fd720f0fa5.html",
)
gb50924 = _read(
    "GB 50924-2014, Code for construction of masonry structures", _MOHURD, 2014, _LIBRARY + "272112861e.html"
)
SEISMIC_SCOPE = (
    "Follows GB/T 50011-2010 with its revision of 2024. GB 55002-2021 has replaced its mandatory clauses since 2022 "
    "and goes first where the two differ."
)
SEISMIC_SHEAR = positive(
    "seismic_strength",
    "Seismic shear strength f_vE of the masonry, from mechanical/J-4004.",
    unit="MPa",
    symbol="f_vE",
)
WALL_DUTY = Param(
    "duty",
    "tied: load-bearing wall with tie columns or core columns at both ends. bearing: other load-bearing wall. "
    "self_bearing: wall that carries only its own weight.",
    kind="choice",
    choices=("tied", "bearing", "self_bearing"),
)
SEISMIC_FACTOR = {"tied": 0.90, "bearing": 1.00, "self_bearing": 0.75}  # GB 55002, Table 4.3.1


def pier_flexibility(ratio: float) -> float:
    """E·t/K of a pier of one storey: shear only below a ratio of 1, shear and bending up to 4."""
    return 3.0 * ratio if ratio < 1.0 else ratio**3 + 3.0 * ratio


# ---- strengthening of masonry ----
gb50702 = _read(
    "GB 50702-2011, Code for design of strengthening masonry structures", _MOHURD, 2011, _LIBRARY + "715a132e75.html"
)
jgj116 = _read(
    "JGJ 116-2009, Technical specification for seismic strengthening of buildings",
    _MOHURD,
    2009,
    _LIBRARY + "49ab2905c2.html",
)
STRENGTHENING_SCOPE = (
    "Follows GB 50702-2011. GB 55021-2021 has replaced some of its clauses on materials since 2022, not the equations "
    "used here. No later edition of GB 50702 was found in December 2026."
)
OLD_STRENGTH = positive(
    "strength",
    "Design compressive strength of the old masonry as the appraisal of the building found it.",
    "MPa",
    "f_m0",
)
OLD_MASONRY = Param(
    "masonry",
    "brick: brick masonry. block: small hollow concrete blocks.",
    kind="choice",
    choices=("brick", "block"),
    default="brick",
    default_reason="brick masonry",
)
SHEAR_DESIGN = Param(
    "design",
    "static: without an earthquake. seismic: with the earthquake combination.",
    kind="choice",
    choices=("static", "seismic"),
)
OLD_SHEAR = positive(
    "masonry_resistance",
    "Shear resistance of the old wall: from mechanical/J-2203, or for an earthquake from mechanical/J-4005 or "
    "mechanical/J-4006, there with the seismic factor.",
    "kN",
    "V_m",
)
LAYER_MORTAR = {  # GB 50702, Table 6.2.1: design compressive strength in MPa, sprayed and by hand
    "M10": (3.8, 3.4),
    "M15": (5.6, 5.0),
    "M30": (14.3, 10.0),
    "M35": (16.7, 11.6),
    "M40": (19.1, 13.3),
    "M45": (21.1, 14.7),
}
LAYER_WORK = Param(
    "work",
    "hand: mortar put on by hand. sprayed: sprayed mortar.",
    kind="choice",
    choices=("hand", "sprayed"),
    default="hand",
    default_reason="lower strength",
)
LAYER_BARS = {"HPB300": 270.0, "HRB335": 300.0, "HRB400": 360.0}


def _strips(depth: float, layer: float, near: float, middle: float, x: float, axis: float) -> tuple[float, float]:
    """Force of the compressed strips down to x in N, and their moment about the depth `axis` in N·mm."""
    force = moment = 0.0
    for top, end, line in ((0.0, layer, near), (layer, depth - layer, middle), (depth - layer, depth, near)):
        end = min(end, x)
        if end > top:
            force += line * (end - top)
            moment += line * (end - top) * ((top + end) / 2.0 - axis)
    return force, moment


def eccentric_section(calc_id: str, section, bars, eccentricity: float, slenderness: float) -> dict:
    """Section with equal faces under an eccentric force, GB 50003, 8.2.4 and 8.2.5, and GB 50702, 5.2.2.

    section: depth, thickness of a face, and the resistance per mm of depth in the faces and between them, N/mm.
    bars: force of the near bars in N, area and strength of the far bars, limit depth, distance from the edge.
    """
    depth, layer, line, middle = section
    near, far, bar, limit, edge = bars
    extra = slenderness**2 * depth / 2200.0 * (1.0 - 0.022 * slenderness)
    axis, useful = depth / 2.0 - max(eccentricity, 0.05 * depth) - extra, depth - edge

    def stress(x: float) -> float:
        share = x / useful
        return bar if share <= limit else max(-bar, min(bar, 650.0 - 800.0 * share))

    def balance(x: float) -> float:
        moment = _strips(depth, layer, line, middle, x, axis)[1]
        return moment + near * (edge - axis) - stress(x) * far * (useful - axis)

    low, high = max(axis, 0.0), depth
    if balance(low) > 0.0 or balance(high) < 0.0:
        raise scope_error(
            calc_id, "the bars at the two faces are too unequal for the equations.", "Enter areas closer together."
        )
    for _ in range(100):
        x = (low + high) / 2.0
        low, high = (x, high) if balance(x) < 0.0 else (low, x)
    # at the step of the bar stress the lower end is kept: full tension, the lower resistance
    force = _strips(depth, layer, line, middle, low, axis)[0] + near - stress(low) * far
    return {
        "eccentric_resistance": force / 1000.0,
        "compressed_depth": low,
        "far_stress": stress(low),
        "extra_eccentricity": extra,
    }


def layered_compression(calc_id: str, v, ctx, layer_strength: float, use, limits) -> dict:
    """Compression of old masonry with a new layer on both faces, GB 50702, 5.2 and 6.2.

    use holds the factors of the layer and of the bars for central load, then both for eccentric load.
    """
    layer, wide, old = v["layer_thickness"], v["width"], v["depth"]
    depth, jacket = old + 2.0 * layer, v["arrangement"] == "jacket"
    outer = wide + 2.0 * layer if jacket else (v["layer_width"] or wide)
    if outer > wide and not jacket:
        raise wrong(calc_id, "the layer is wider than the section.", "Enter at most the width of the section.")
    fresh = 2.0 * layer * (outer + (old if jacket else 0.0))
    near, far, bar = v["near_bars"], v["far_bars"], LAYER_BARS[v["bar_grade"]]
    least = min(depth, outer) if jacket else depth
    slender, height = 1000.0 * v["effective_height"] / least, 1000.0 * v["effective_height"] / depth
    if slender > 20.0 * (1.0 + 1e-9):
        raise scope_error(calc_id, f"the slenderness of {slender:.4g} is above 20.", "Use a thicker section.")
    ratio = (near + far) / (wide * old + fresh)
    if ratio > 0.01 * (1.0 + 1e-9):
        ctx.warn("many_bars", "The table for the stability factor ends at 1 % of bars; its value for 1 % is used.")
    factor = composite_factor(slender, 100.0 * ratio)
    axial = factor * (v["strength"] * wide * old + use[0] * layer_strength * fresh + use[1] * bar * (near + far)) / 1e3
    out = {
        "axial_resistance": axial,
        "stability_factor": factor,
        "slenderness": slender,
        "layer_area": fresh,
        "bar_ratio": ratio,
    }
    resistance = axial
    if v["eccentricity"] > 0.0:
        line = use[2] * layer_strength * outer
        middle = v["strength"] * wide + (use[2] * layer_strength * 2.0 * layer if jacket else 0.0)
        part = eccentric_section(
            calc_id,
            (depth, layer, line, middle),
            (use[3] * bar * near, far, bar, limits[v["bar_grade"]], v["bar_distance"]),
            v["eccentricity"],
            height,
        )
        out |= part
        resistance = min(axial, part["eccentric_resistance"])
        if part["compressed_depth"] < 2.0 * v["bar_distance"]:
            ctx.warn("shallow", "The compressed depth is below 2·a: the bars there may not reach their strength.")
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the resistance.")
    return out | {"utilization": v["force"] / resistance, "resistance": resistance}


def with_new_shear(v, ctx, added: float, factor: float, cap: float | None = None) -> dict:
    """Old wall plus new layer in shear; factor is the seismic factor of the new part, cap the limit over the old wall."""
    gain = added / (factor if v["design"] == "seismic" else 1.0)
    old = v["masonry_resistance"]
    total = old + gain
    if cap is not None and total > cap * old:
        total = cap * old
        ctx.warn("limited", "The code limits the gain: the resistance is held at its limit over that of the old wall.")
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear is larger than the resistance.")
    return {"utilization": v["force"] / total, "resistance": total, "added_resistance": gain, "gain": total / old}


# ---- wall beams, mesh and composite brickwork ----
COMPOSITE_LIMITS = {"HPB300": 0.47, "HRB335": 0.44, "HRB400": 0.36}  # limit depth, GB 50003, 8.2.5
FACE_STRENGTH = {  # design compressive strength of the face in MPa, GB 50003, 8.2.3
    "M7.5": 2.5,
    "M10": 3.4,
    "M15": 5.0,
    **{k: CONCRETE[k][0] for k in ("C20", "C25", "C30", "C35", "C40")},
}
FACE = Param(
    "face",
    "Material of the faces: concrete C20 to C40, or cement mortar M7.5 to M15.",
    kind="choice",
    choices=tuple(FACE_STRENGTH),
    default="C20",
    default_reason="the grade that 8.2.6 names",
)
COMPOSITE_BARS = Param(
    "bar_grade",
    "Grade of the vertical bars.",
    kind="choice",
    choices=tuple(COMPOSITE_LIMITS),
    default="HPB300",
    default_reason="the grade that 8.2.6 prefers",
)
WALL_BEAM = Param(
    "beam_type",
    "simple: wall beam with one span. continuous: wall beam over several spans, or on a frame.",
    kind="choice",
    choices=("simple", "continuous"),
)
SELF_BEARING = Param(
    "self_bearing",
    "yes: the wall beam carries only its own wall. no: floors rest on the wall.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="floors rest on the wall",
)
OWN_LOAD = not_negative(
    "own_load", "Design line load on the top of the supporting beam (mechanical/J-3004).", "kN/m", "Q_1", required=False
)
TOP_LOAD = not_negative(
    "top_load", "Design line load on the top of the wall beam (mechanical/J-3004).", "kN/m", "Q_2", required=False
)


def composite_shape(calc_id: str, v) -> tuple[float, float, float, float]:
    """Width, total depth, width and thickness of each face of a composite section."""
    width, depth, face, wide = v["width"], v["depth"], v["face_thickness"], v["face_width"] or v["width"]
    if wide > width * (1.0 + 1e-9):
        raise wrong(calc_id, "the faces are wider than the section.", "Enter at most the width of the section.")
    if 2.0 * face >= depth:
        raise wrong(calc_id, "the two faces are as deep as the section.", "Enter the total depth and one face.")
    return width, depth, wide, face


def face_rules(v, ctx) -> None:
    if v["face"].startswith("M") and v["face_thickness"] > 45.0 * (1.0 + 1e-9):
        ctx.warn("thick_mortar", "Mortar faces are 30 to 45 mm thick; above 45 mm the face should be concrete.")
    if v["face"] == "M7.5":
        ctx.warn("weak_mortar", "The mortar of the faces should reach at least M10.")


def overloaded(v, ctx, resistance: float) -> float:
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the resistance.")
    return v["force"] / resistance


# ---- autoclaved aerated concrete, confined walls, seismic walls of reinforced blocks, frame-supported buildings ----
jgj13 = _read(
    "JGJ 13-2014, Technical specification for confined masonry and reinforced masonry structures",
    _MOHURD,
    2014,
    _LIBRARY + "af25630a5c.html",
)
jgj17 = _read(
    "JGJ/T 17-2020, Technical standard for application of autoclaved aerated concrete products",
    _MOHURD,
    2020,
    _LIBRARY + "9644b003a7.html",
)
jgj248 = _read(
    "JGJ 248-2012, Technical specification for earthquake-resistance of masonry buildings with frame and seismic-wall "
    "in the lower stories",
    _MOHURD,
    2012,
    _LIBRARY + "c1d7e96362.html",
)
gb55001 = _read("GB 55001-2021, General code for engineering structures", _MOHURD, 2021, _LIBRARY + "0b5f131e2e.html")
CORE_CONCRETE = {name: CONCRETE[name][1] for name in ("C20", "C25", "C30", "C35", "C40")}  # f_t in MPa
CORE_GRADE = Param(
    "concrete",
    "Concrete of the columns, C20 to C40 (Cb20 to Cb40 for grout).",
    kind="choice",
    choices=tuple(CORE_CONCRETE),
    default="C20",
    default_reason="lowest grade in common use",
)
SEISMIC_REDUCTION = Param(
    "seismic_factor",
    "Factor of the earthquake for the resistance, GB 50003, Table 10.1.5.",
    symbol="γ_RE",
    default=0.85,
    default_reason="walls of reinforced blocks",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


def on_line(points, x: float) -> float:
    """Straight lines between points (x, y) in rising order, constant beyond the ends."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def shear_wall(calc_id: str, v) -> tuple[float, float, float]:
    """Width and effective depth of a wall in mm, and its shear span ratio M/(V·h_0)."""
    deep = v["wall_length"] - v["bar_distance"]
    if deep <= 0.0:
        raise wrong(calc_id, "bar_distance is longer than the wall.", "Check wall_length and bar_distance.")
    return v["wall_thickness"], deep, 1000.0 * v["moment"] / (v["shear_force"] * deep)


# ---- tests on site, appraisal ----
gb50315 = _read(
    "GB/T 50315-2011, Technical standard for site testing of masonry engineering",
    _MOHURD,
    2011,
    _LIBRARY + "89ea9f2983.html",
)
gb50023 = _read(
    "GB 50023-2009, Standard for seismic appraisal of buildings", _MOHURD, 2009, _LIBRARY + "e514e4c659.html"
)
gb50292 = _read(
    "GB 50292-2015, Standard for appraisal of reliability of civil buildings",
    _MOHURD,
    2015,
    _LIBRARY + "8a10d7bcde.html",
)
AERATED = {  # JGJ/T 17-2020: masonry f and, for each lime product, E; then f_c, f_t, f_ck, f_tk of reinforced panels
    "A2.5": (0.67, {"sand": 1700.0, "fly_ash": 1500.0}, None),
    "A3.5": (0.90, {"sand": 1900.0, "fly_ash": 1700.0}, (2.02, 0.32, 2.83, 0.45)),
    "A5.0": (1.30, {"sand": 2300.0, "fly_ash": 2000.0}, (2.89, 0.35, 4.05, 0.49)),
    "A7.5": (1.96, {"sand": 2300.0, "fly_ash": 2000.0}, (3.91, 0.39, 5.47, 0.55)),
}
AERATED_PRODUCT = Param(
    "product",
    "sand: concrete of cement, lime and sand. fly_ash: of cement, lime and fly ash. It counts for the modulus.",
    kind="choice",
    choices=("sand", "fly_ash"),
    default="fly_ash",
    default_reason="the lower modulus",
)


def mean_of_points(ctx, strengths: list[float]) -> dict:
    """Mean of a test zone and its lowest and highest point."""
    mean = sum(strengths) / len(strengths)
    if min(strengths) <= 0.0:
        ctx.warn("no_strength", "At least one test point gives no strength above zero. Check its readings.")
    return {"zone_strength": mean, "lowest": min(strengths), "highest": max(strengths), "points": len(strengths)}


# ---- mortar mixes, light walls, Indian confined masonry and arches ----
jgj98 = _read(
    "JGJ/T 98-2010, Specification for mix proportion design of masonry mortar",
    _MOHURD,
    2010,
    _LIBRARY + "db9263d6be.html",
)
cecs281 = _read(
    "CECS 281:2010, Technical specification for self-bearing masonry walls",
    "China Association for Engineering Construction Standardization",
    2010,
    _LIBRARY + "ccfa1b7a.html",
)
is17848 = _read(
    "IS 17848:2022, Confined masonry for earthquake resistance, Code of practice",
    _BIS,
    2022,
    "https://archive.org/details/gov.in.is.17848.2022",
)
is4326 = _read(
    "IS 4326:2013, Earthquake resistant design and construction of buildings, Code of practice (third revision)",
    _BIS,
    2013,
    "https://archive.org/details/gov.in.is.4326.2013",
)
MORTAR_CLASS = Param(
    "control",
    "How evenly the site makes its mortar, Table 5.1.1.",
    kind="choice",
    choices=("good", "ordinary", "poor"),
    default="ordinary",
    default_reason="the middle class",
    required=False,
)
MORTAR_MARGIN = {"good": 1.15, "ordinary": 1.20, "poor": 1.25}  # JGJ/T 98, Table 5.1.1
SAND_DENSITY = positive("sand_density", "Loose bulk density of the dry sand.", "kg/m**3", "ρ_s")
MORTAR_VOLUME = Param(
    "volume",
    "Volume of mortar to mix.",
    unit="m**3",
    symbol="V_m",
    default=1.0,
    default_reason="masses for one cubic metre",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
POISSON = Param(
    "poisson",
    "Poisson's ratio of the masonry.",
    symbol="ν",
    default=0.15,
    default_reason="fired bricks, GB 50003, 3.2.5",
    required=False,
    hard_min=0.0,
    hard_max=0.4,
)


def plate_moments(length: float, height: float, poisson: float) -> tuple[float, float]:
    """Moments in the middle of a plate held on four edges, under a load of 1: along the length and along the height."""
    along = upright = 0.0
    for i in range(20):
        k = (2 * i + 1) * math.pi / length
        u = min(k * height / 2.0, 300.0)
        flat = 1.0 - (u * math.tanh(u) + 2.0) / (2.0 * math.cosh(u))
        curved = flat - 1.0 + 1.0 / math.cosh(u)
        term = 4.0 * (-1) ** i / (length * k**3)
        along += term * (flat - poisson * curved)
        upright += term * (poisson * flat - curved)
    return along, upright


def panel_check(v, load: float, gain: float) -> dict:
    """Bending of a wall held on four edges against its strengths across and along the bed joints."""
    along, upright = plate_moments(v["length"], v["height"], v["poisson"])
    modulus = v["thickness"] ** 2 / 6.0 / 1000.0
    ratio = v["height"] / v["length"]
    across_use = load * upright / (gain * v["bed_strength"] * modulus)
    along_use = load * along / (gain * v["toothed_strength"] * modulus)
    return {
        "utilization": max(across_use, along_use),
        "upright_utilization": across_use,
        "sideways_utilization": along_use,
        "upright_moment": load * upright,
        "sideways_moment": load * along,
        "height_ratio": ratio,
    }


BED_STRENGTH = positive(
    "bed_strength", "Design bending tensile strength across the bed joints, from mechanical/J-1005.", "MPa", "f_tm1"
)
TOOTHED_STRENGTH = positive(
    "toothed_strength", "Design bending tensile strength along the toothed joints, from J-1005.", "MPa", "f_tm2"
)


# ---- fire, and Indian rules for low strength, earthen and existing masonry ----
en1996_fire = _read(
    "EN 1996-1-2:2005, Design of masonry structures, Part 1-2: Structural fire design",
    _CEN,
    2005,
    _EC_COPY + "1.2.2005.pdf",
)
is13828 = _read(
    "IS 13828:1993, Improving earthquake resistance of low strength masonry buildings, Guidelines, with Amendments 1 to 3",
    _BIS,
    1993,
    _IS_COPY + "is.13828.1993.pdf",
)
is13827 = _read(
    "IS 13827:1993, Improving earthquake resistance of earthen buildings, Guidelines, with Amendments 1 and 2",
    _BIS,
    1993,
    "https://archive.org/details/gov.in.is.13827.1993",
)
is13935 = _read(
    "IS 13935:2009, Seismic evaluation, repair and strengthening of masonry buildings, Guidelines",
    _BIS,
    2009,
    _IS_COPY + "is.13935.2009.pdf",
)
is14142 = _read(
    "IS 14142:1994, Design and construction of floors and roofs with prefabricated brick panel, Code of practice",
    _BIS,
    1994,
    "https://archive.org/details/gov.in.is.14142.1994",
)
IS_ZONE = Param(
    "zone",
    "Seismic zone in the map of IS 1893 (Part 1).",
    kind="choice",
    choices=("II", "III", "IV", "V"),
)
IS_IMPORTANCE = Param(
    "importance",
    "Importance factor of the building: 1.5 for schools, hospitals, halls and other vital buildings.",
    kind="choice",
    choices=("1.0", "1.5"),
    required=False,
    default="1.0",
    default_reason="ordinary building",
)
IS_CATEGORY = {"1.0": {"II": "B", "III": "C", "IV": "D", "V": "E"}, "1.5": {"II": "C", "III": "D", "IV": "E", "V": "E"}}


# ---- concrete modules, gypsum panels ----
cjj230 = _read(
    "CJJ/T 230-2015, Technical specification for concrete module masonry structure of drainage works",
    _MOHURD,
    2015,
    _LIBRARY + "d371337952.html",
)
jgj217 = _read(
    "JGJ 217-2010, Technical specification for composite wall structure of hollow fibre-reinforced gypsum panels",
    _MOHURD,
    2010,
    _LIBRARY + "140466b1c8.html",
)


# ---- brick chimneys, old masonry after fire, cores ----
gb50051 = _read("GB 50051-2013, Code for design of chimneys", _MOHURD, 2013, _LIBRARY + "be7f676dfa.html")
jgj368 = _read(
    "JGJ/T 368-2015, Technical specification for masonry shear strength and mortar strength by drilled cores",
    _MOHURD,
    2015,
    _LIBRARY + "cfe3854084.html",
)
cecs252 = _read(
    "T/CECS 252-2019, Standard for the appraisal of building structures after fire",
    "China Association for Engineering Construction Standardization (CECS)",
    2019,
    _LIBRARY + "caebec6a.html",
)
CHIMNEY_SCOPE = (
    "Follows GB 50051-2013. GB/T 50051-2021 has replaced it, so take the result as a first estimate and check it "
    "against the new edition."
)


def ring_section(outer: float, wall: float) -> tuple[float, float, float]:
    """Area, radius of gyration and core distance of a round wall, all in the unit of the inputs."""
    inner = outer - 2.0 * wall
    return (
        math.pi * (outer**2 - inner**2) / 4.0,
        math.sqrt(outer**2 + inner**2) / 4.0,
        (outer**2 + inner**2) / (8.0 * outer),
    )


# ---- American reinforced masonry by working stresses, from a manual of 1992 ----
tm5809 = _read(
    "TM 5-809-3 (October 1992), Masonry structural design for buildings",
    "Departments of the Army, the Navy and the Air Force (USA)",
    1992,
    "https://www.wbdg.org/FFC/ARMYCOE/COETM/ARCHIVES/tm_5_809_3.pdf",
)
US_SCOPE = (
    "Follows an American manual of 1992 with working stresses, based on ACI 530-88. Current American design follows "
    "TMS 402, so use the result to understand or check old work, not for a new design."
)
PSI = 0.006894757293168  # MPa
US_STEEL_MODULUS = 29.0e6 * PSI
US_STEEL_STRESS = 24.0e3 * PSI  # Grade 60 bars, Table 5-8
US_WIND = 1.33  # equations 6-14 and 6-16, 7-3 and 9-5
US_STRENGTH = Param(
    "masonry_strength",
    "Compressive strength f'm of the masonry. The manual assumes 1350 psi for hollow and 1500 psi for solid units in "
    "type M or S mortar and 1000 psi in type N mortar. At most 3500 psi.",
    unit="MPa",
    symbol="f_m",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=24.14,
)
US_LOADS = Param(
    "wind_or_earthquake",
    "yes: the loads contain wind or an earthquake, so the allowable stresses rise by a third.",
    kind="choice",
    choices=("no", "yes"),
    required=False,
    default="no",
    default_reason="the safe side",
)


def root_stress(strength: float, factor: float) -> float:
    """factor·√f'm, a formula in psi, for a strength in MPa."""
    return factor * math.sqrt(strength / PSI) * PSI


def us_modulus(strength: float) -> float:
    return min(1000.0 * strength, 3.0e6 * PSI)


def us_flexure_stress(strength: float) -> float:
    return min(strength / 3.0, 900.0 * PSI)


def us_shear_stress(strength: float) -> float:
    return min(root_stress(strength, 1.0), 50.0 * PSI)


def us_rise(v) -> float:
    return US_WIND if v["wind_or_earthquake"] == "yes" else 1.0


def us_cracked(ratio: float, shell: float | None = None) -> tuple[float, float, float]:
    """k, j and the factor c in M = c·F_m·b·d² for n·p and, for hollow units, the face shell over the depth."""
    k = math.sqrt(ratio**2 + 2.0 * ratio) - ratio
    if shell is None or k <= shell:
        return k, 1.0 - k / 3.0, k * (1.0 - k / 3.0) / 2.0
    k = (ratio + 0.5 * shell**2) / (ratio + shell)
    j = (6.0 - 6.0 * shell + 2.0 * shell**2 + shell**3 / (2.0 * ratio)) / (6.0 - 3.0 * shell)
    return k, j, (1.0 - shell / (2.0 * k)) * shell * j


def us_cracked_inertia(
    width: float, depth: float, steel: float, modular: float, k: float, shell: float | None
) -> float:
    axis = k * depth
    below = 0.0 if shell is None else max(0.0, axis - shell)
    return width * (axis**3 - below**3) / 3.0 + modular * steel * (depth - axis) ** 2


def block_wall(thickness: float, shell: float, web: float, spacing: float, width: float) -> tuple[float, float]:
    """Equivalent solid thickness of a wall of hollow blocks, and the inertia of a strip of the given width."""
    hollow = thickness - 2.0 * shell
    solid = (2.0 * shell * spacing + web * hollow) / spacing
    return solid, (width * thickness**3 - max(0.0, width - web) * hollow**3) / 12.0
