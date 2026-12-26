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
