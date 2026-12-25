"""mechanical/H-4109 — effective emissivity of a cavity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._radiation import emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-4109"


CAVITY = own(
    "Opening of a cavity as one grey surface",
    "Derived from the balance of a grey wall that sees itself and its opening: the opening acts as a black surface of "
    "cold surroundings joined to the wall by one surface and one space resistance.",
)
NEEDS = {
    "cylinder": ("diameter", "depth"),
    "cone": ("diameter", "depth"),
    "sphere": ("diameter", "opening_diameter"),
    "areas": ("wall_area", "opening_area"),
}


def _areas(v) -> tuple[float, float]:
    """Area of the wall and of the opening in mm²."""
    if v["shape"] == "areas":
        return v["wall_area"], v["opening_area"]
    big, deep = v["diameter"], v["depth"]
    d = v["opening_diameter"] if v["opening_diameter"] is not None else big
    if d > big or (v["shape"] == "cone" and d != big):
        raise scope_error(
            CALC_ID,
            "the opening does not fit the cavity.",
            "It may not be wider than hole or sphere; a cone is open over its whole mouth.",
        )
    if v["shape"] == "cone":
        return math.pi * big / 2.0 * math.hypot(deep, big / 2.0), math.pi * big**2 / 4.0
    mouth = math.pi * d**2 / 4.0
    if v["shape"] == "sphere":
        return math.pi * big**2 / 2.0 * (1.0 + math.sqrt(1.0 - (d / big) ** 2)), mouth
    return math.pi * big * deep + math.pi * big**2 / 4.0 + math.pi * (big**2 - d**2) / 4.0, mouth


def _formula(v, ctx):
    names = NEEDS[v["shape"]]
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: {v['shape']} needs {' and '.join(names)}.", hint="Give both of them."
        )
    wall, mouth = _areas(v)
    if mouth > wall:
        raise scope_error(CALC_ID, "the opening is larger than the wall.", "No cavity has such areas.")
    ratio = mouth / wall
    effective = 1.0 / (1.0 + ratio * (1.0 / v["wall_emissivity"] - 1.0))
    out = {
        "effective_emissivity": effective,
        "area_ratio": ratio,
        "inner_area": wall / 100.0,
        "mouth_area": mouth / 100.0,
    }
    if v["wall_temperature"] is not None:
        power = effective * emissive_power(v["wall_temperature"])
        out |= {"power": power * mouth / 1e6, "black_temperature": temperature_of(power)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective emissivity of a hole or cavity",
        version="1.0.0",
        summary=(
            "Emissivity that the opening of a hole, cone or hollow sphere shows, always higher than that of its "
            "wall, the power it sends out and the error a pyrometer makes: calibration sources, sight holes, "
            "blind holes for measuring temperature, furnace doors."
        ),
        keywords=(
            "cavity effective emissivity",
            "blackbody cavity",
            "hohlraum emissivity",
            "blind hole emissivity",
            "pyrometer sight hole",
            "空腔等效发射率",
            "黑体空腔",
            "盲孔发射率",
            "开孔发射率",
            "测温孔",
        ),
        inputs=(
            Param(
                "shape",
                "Cylindrical hole, cone, sphere with a round opening, or any cavity given by its areas.",
                kind="choice",
                choices=("cylinder", "cone", "sphere", "areas"),
            ),
            emissivity("wall_emissivity", "Emissivity of the wall of the cavity.", "ε"),
            positive(
                "diameter",
                "Diameter of the hole, of the mouth of the cone, or of the sphere.",
                "mm",
                "D",
                required=False,
            ),
            positive("depth", "Depth of the hole or cone.", "mm", "L", required=False),
            positive(
                "opening_diameter",
                "Diameter of the opening, if it is smaller than the hole, or that of the sphere.",
                "mm",
                "d",
                required=False,
            ),
            positive("wall_area", "Area of the wall of another cavity.", "mm**2", "A_a", required=False),
            positive("opening_area", "Area of its opening, flat.", "mm**2", "A_b", required=False),
            temperature("wall_temperature", "Temperature of the wall, for power and reading.", "t", required=False),
        ),
        outputs=(
            Output("effective_emissivity", "Emissivity of the opening.", "1", "ε_e"),
            Output("area_ratio", "Area of the opening over that of the wall.", "1", "x_A"),
            Output("inner_area", "Area of the wall.", "cm**2", "A_w"),
            Output("mouth_area", "Area of the opening.", "cm**2", "A_o"),
            Output("power", "Radiation that leaves the opening, in cold surroundings.", "W", "P"),
            Output(
                "black_temperature",
                "Temperature that a total radiation pyrometer set to emissivity 1 reads.",
                "degC",
                "t_r",
            ),
        ),
        formulas=(
            "cylinder: A_w = π·D·L + π·D²/4 + π·(D² − d²)/4, A_o = π·d²/4",
            "cone: A_w = π·D/2·√(L² + D²/4), A_o = π·D²/4",
            "sphere: A_w = π·D²/2·(1 + √(1 − (d/D)²)), A_o = π·d²/4",
            "areas: A_w = A_a, A_o = A_b; x_A = A_o/A_w",
            "ε_e = 1/(1 + x_A·(1/ε − 1))",
            "P = A_o·ε_e·σ·T⁴, T_r = ε_e^(1/4)·T, T = t + 273.15 K",
        ),
        assumptions=(
            (
                "The wall has one temperature and reflects diffusely, and what falls on it is spread evenly over it; "
                "for a sphere this is exact."
            ),
        ),
        limitations=(
            (
                "A deep hole seen straight on looks blacker at its bottom than the mean of its opening; a wall that "
                "cools towards the mouth looks less black."
            ),
            "Mirror-like walls need another method.",
        ),
        sources=(CAVITY,),
        related=(
            "mechanical/H-4001",
            "mechanical/H-4004",
            "mechanical/H-4102",
        ),
        formula=_formula,
    )
)
