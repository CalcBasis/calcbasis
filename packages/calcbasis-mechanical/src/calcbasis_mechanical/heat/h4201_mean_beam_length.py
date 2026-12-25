"""mechanical/H-4201 — mean beam length of a gas body."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._gas import AHTT_GAS

CALC_ID = "mechanical/H-4201"


NEEDS = {
    "sphere": ("diameter",),
    "cylinder": ("diameter", "length"),
    "long_cylinder": ("diameter",),
    "box": ("length", "width", "height"),
    "slab": ("width",),
    "tube_bank": ("diameter", "pitch_across", "pitch_along"),
    "other": ("volume", "surface"),
}


def _space(shape: str, x: list[float]) -> tuple[float, float]:
    """Volume and surface of the gas."""
    if shape == "sphere":
        return math.pi * x[0] ** 3 / 6.0, math.pi * x[0] ** 2
    if shape == "cylinder":
        return math.pi * x[0] ** 2 * x[1] / 4.0, math.pi * x[0] * x[1] + math.pi * x[0] ** 2 / 2.0
    if shape == "long_cylinder":
        return math.pi * x[0] ** 2 / 4.0, math.pi * x[0]
    if shape == "box":
        return x[0] * x[1] * x[2], 2.0 * (x[0] * x[1] + x[1] * x[2] + x[2] * x[0])
    if shape == "slab":
        return x[0], 2.0
    if shape == "tube_bank":
        return x[1] * x[2] - math.pi * x[0] ** 2 / 4.0, math.pi * x[0]
    return x[0], x[1]


def _formula(v, ctx):
    names = NEEDS[v["shape"]]
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: {v['shape']} needs {' and '.join(names)}.", hint="Give all of them."
        )
    if v["shape"] == "tube_bank" and (v["pitch_across"] < v["diameter"] or v["pitch_along"] < v["diameter"] / 2.0):
        raise scope_error(CALC_ID, "the tubes overlap.", "Check pitches and diameter.")
    volume, surface = _space(v["shape"], [v[n] for n in names])
    if surface**3 < 36.0 * math.pi * volume**2 * (1.0 - 1e-9) and v["shape"] == "other":
        raise scope_error(CALC_ID, "the surface is smaller than that of a sphere of this volume.", "Check both.")
    length = 4.0 * volume / surface
    return {
        "mean_beam_length": v["correction"] * length,
        "geometric_length": length,
        "gas_volume": volume,
        "wall_surface": surface,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean beam length of a gas space",
        version="1.0.0",
        summary=(
            "Length that stands for the size of a body of hot gas when it radiates to its walls: sphere, "
            "cylinder, box, gap between plates, space between tubes, or any volume with its surface, with the "
            "corrected value for real gas."
        ),
        keywords=(
            "mean beam length",
            "radiating gas layer thickness",
            "gas emissivity path length",
            "furnace volume to surface",
            "tube bank gas radiation length",
            "平均射线长度",
            "有效辐射层厚度",
            "气体辐射行程",
            "炉膛有效辐射层",
            "管束射线长度",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the gas space: sphere, cylinder with its ends, very long cylinder, box, gap between large plates, space between long tubes, or other.",
                kind="choice",
                choices=("sphere", "cylinder", "long_cylinder", "box", "slab", "tube_bank", "other"),
            ),
            positive(
                "diameter", "Diameter of sphere or cylinder, or outer diameter of the tubes.", "m", "D", required=False
            ),
            positive("length", "Length of the cylinder, or first side of the box.", "m", "l", required=False),
            positive("width", "Second side of the box, or width of the gap.", "m", "b", required=False),
            positive("height", "Third side of the box.", "m", "H", required=False),
            positive("pitch_across", "Distance of neighbouring tubes in a row.", "m", "s_1", required=False),
            positive("pitch_along", "Distance from row to row.", "m", "s_2", required=False),
            positive("volume", "Volume of another gas space.", "m**3", "V_o", required=False),
            positive("surface", "Surface of its boundary that receives the radiation.", "m**2", "A_o", required=False),
            positive(
                "correction",
                "Factor for gas that absorbs a good part of its own radiation.",
                "1",
                "C",
                hard_max=1.0,
                default=0.9,
                default_reason="10 % less, for combustion gas",
            ),
        ),
        outputs=(
            Output("mean_beam_length", "Mean beam length to use for the emissivity.", "m", "L"),
            Output("geometric_length", "Mean beam length of a gas that hardly absorbs.", "m", "L_0"),
            Output(
                "gas_volume",
                "Volume of the gas, per metre for long cylinders and tubes and per area for a gap.",
                "m**3",
                "V",
            ),
            Output("wall_surface", "Surface around it, on the same base.", "m**2", "A"),
        ),
        formulas=(
            "sphere: V = π·D³/6, A = π·D²",
            "cylinder: V = π·D²·l/4, A = π·D·l + π·D²/2",
            "long_cylinder, per metre: V = π·D²/4, A = π·D",
            "box: V = l·b·H, A = 2·(l·b + b·H + H·l)",
            "slab, per area: V = b, A = 2",
            "tube_bank, per tube and metre: V = s_1·s_2 − π·D²/4, A = π·D",
            "other: V = V_o, A = A_o",
            "L_0 = 4·V/A, L = C·L_0",
        ),
        assumptions=("The gas has one temperature and composition and radiates to its whole boundary.",),
        limitations=(
            "For the radiation to one small part of the wall, such as the bottom only, the length differs.",
            "The factor of 0.9 is a mean; it lies nearer 1 for thin gas.",
        ),
        sources=(AHTT_GAS,),
        related=(
            "mechanical/H-4202",
            "mechanical/H-4203",
        ),
        formula=_formula,
    )
)
