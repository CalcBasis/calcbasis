"""mechanical/Z-9001 — volume, mass and size of a conical stockpile."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import REPOSE, G, one_of

CALC_ID = "mechanical/Z-9001"


def _formula(v, ctx):
    slope = math.tan(math.radians(v["repose_angle"]))
    given = one_of(CALC_ID, v, ("height", "diameter", "volume", "mass"))
    if given == "height":
        radius = v["height"] / slope
    elif given == "diameter":
        radius = v["diameter"] / 2.0
    else:
        if given == "mass" and v["bulk_density"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: the mass needs bulk_density.", hint="Give the bulk density.")
        volume = v["volume"] if given == "volume" else 1000.0 * v["mass"] / v["bulk_density"]
        radius = (3.0 * volume / (math.pi * slope)) ** (1.0 / 3.0)
    height, ground = radius * slope, math.pi * radius**2
    out = {
        "pile_height": height,
        "pile_diameter": 2.0 * radius,
        "pile_volume": ground * height / 3.0,
        "footprint": ground,
        "surface": ground / math.cos(math.radians(v["repose_angle"])),
    }
    if v["bulk_density"] is not None:
        out["pile_mass"] = v["bulk_density"] * out["pile_volume"] / 1000.0
        out["top_pressure"] = v["bulk_density"] * G * height / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Volume, mass and size of a conical stockpile",
        version="1.0.0",
        summary="Height, diameter, volume, mass, surface and footprint of a conical pile from the angle of repose and any one of height, diameter, volume or mass, with the load on the ground.",
        keywords=(
            "stockpile volume",
            "conical pile",
            "angle of repose",
            "pile height",
            "tonnes in a pile",
            "料堆体积",
            "圆锥料堆",
            "堆积角",
            "堆高",
            "料堆占地",
        ),
        inputs=(
            Param(
                "repose_angle",
                "Angle of repose.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "height",
                "Height. Give one of height, diameter, volume and mass.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter at the ground.",
                unit="m",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("volume", "Volume.", unit="m**3", symbol="V", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mass",
                "Mass; needs the bulk density.",
                unit="t",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pile_height", "Height.", "m", "H_p"),
            Output("pile_diameter", "Diameter at the ground.", "m", "D_p"),
            Output("pile_volume", "Volume.", "m**3", "V_p"),
            Output("pile_mass", "Mass.", "t", "M_p"),
            Output("footprint", "Ground covered.", "m**2", "A_g"),
            Output("surface", "Sloping surface, for a cover or for dust.", "m**2", "A_s"),
            Output("top_pressure", "Weight of the column below the tip.", "kPa", "p"),
        ),
        formulas=(
            "H = D/2·tan α, V = π·D²·H/12",
            "M = ρ·V, A_g = π·D²/4, A_s = A_g/cos α",
            "p = ρ·g·H",
        ),
        assumptions=("Level ground and one angle of repose all around.",),
        limitations=(
            "Coarse material rolls outwards and fine material stays in the middle: real piles are often flatter at the foot.",
            "Material in the pile is denser than loose material: take the density in the pile.",
            "The ground pressure is a simple estimate. In real piles the peak need not lie below the tip.",
        ),
        sources=(REPOSE,),
        related=(
            "mechanical/Z-9002",
            "mechanical/Z-9003",
            "mechanical/Z-4401",
        ),
        formula=_formula,
    )
)
