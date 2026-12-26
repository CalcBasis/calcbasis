"""mechanical/U-6012 — conversion of a bed under mass transfer control."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, positive
from ._particles import TRANSFER_CHAPTER, bed_surface

CALC_ID = "mechanical/U-6012"


def _formula(v, ctx):
    surface = bed_surface(v["diameter"] / 1000.0, v["void_fraction"])
    unit = v["velocity"] / (v["transfer_coefficient"] * surface)
    if one_of(CALC_ID, v, ("length", "conversion")) == "length":
        length = v["length"]
        conversion = -math.expm1(-length / unit)
    else:
        conversion = v["conversion"]
        length = -unit * math.log1p(-conversion)
    return {
        "conversion_result": conversion,
        "length_result": length,
        "outer_surface": surface,
        "transfer_units": length / unit,
        "unit_length": unit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of a packed bed limited by mass transfer",
        version="1.0.0",
        summary=(
            "Conversion of a packed bed in which the reaction is so fast that only the mass transfer to the "
            "particles counts, or the bed length for a wanted conversion."
        ),
        keywords=(
            "mass transfer limited conversion",
            "diffusion controlled packed bed",
            "external diffusion limited reactor",
            "bed length conversion",
            "fast surface reaction",
            "传质控制",
            "外扩散控制",
            "固定床转化率",
            "床层长度",
            "快速反应",
        ),
        inputs=(
            positive("transfer_coefficient", "Mass transfer coefficient (see U-6011).", "m/s", "k_c"),
            positive(
                "diameter",
                "Diameter of the particles; for other shapes six times volume over outer surface.",
                "mm",
                "d_p",
            ),
            Param(
                "void_fraction",
                "Void fraction of the bed.",
                unit="1",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            positive("velocity", "Superficial velocity.", "m/s", "u"),
            positive("length", "Length of the bed. Give this or the conversion.", "m", "L", required=False),
            Param(
                "conversion",
                "Wanted conversion.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion.", "1", "X"),
            Output("length_result", "Length of the bed.", "m", "L_r"),
            Output("outer_surface", "Outer surface per volume of bed.", "m**2/m**3", "a_c"),
            Output("transfer_units", "Number of transfer units.", "1", "N_t"),
            Output("unit_length", "Length for one transfer unit.", "m", "L_1"),
        ),
        formulas=(
            "a_c = 6·(1 − ε)/d_p, L_1 = u/(k_c·a_c)",
            "N_t = L_r/L_1, X = 1 − exp(−N_t)",
        ),
        assumptions=("The concentration at the surface of the particles is zero; plug flow; constant velocity.",),
        limitations=(
            "This is the highest conversion that a catalyst of this size can reach, whatever its activity.",
            "Not for reversible reactions near their equilibrium.",
        ),
        sources=(TRANSFER_CHAPTER,),
        related=(
            "mechanical/U-6011",
            "mechanical/U-6007",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
