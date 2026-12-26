"""mechanical/Y-2110 — deflection and stiffness of an end mill."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KIVANC, scope_error

CALC_ID = "mechanical/Y-2110"


CONSTANTS = {2: (7.93, 0.974), 3: (8.30, 0.965), 4: (9.05, 0.950)}


def _formula(v, ctx):
    l1, l2 = v["flute_length"], v["overhang"]
    if l1 > l2:
        raise scope_error(
            CALC_ID, "the flutes are longer than the overhang.", "Give the fluted length outside the holder."
        )
    if l2 < 2.0 * v["diameter"]:
        ctx.warn("short_tool", "The tool is shorter than two diameters: shear and the holder matter more than bending.")
    factor, power = CONSTANTS[round(v["flutes"])]
    shape = l1**3 / v["diameter"] ** 4 + (l2 - l1) * (l2**2 + l1 * l2 + l1**2) / v["shank_diameter"] ** 4
    ratio = factor * shape ** (power - 1.0) * 3.0 * math.pi / 64.0
    softness = ratio * 64.0 / (3.0 * math.pi) * shape / v["elastic_modulus"]
    out = {"deflection": softness * v["force"], "stiffness": 1.0 / softness, "solid_ratio": ratio}
    if v["greatest_deflection"] is not None:
        out["largest_force"] = v["greatest_deflection"] / softness
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and stiffness of an end mill",
        version="1.0.0",
        summary="Deflection at the tip of an end mill with 2, 3 or 4 flutes under a side force, from flute length, overhang, cutter and shank diameter, with the force that keeps a given limit.",
        keywords=(
            "end mill deflection",
            "tool deflection",
            "tool stiffness",
            "flute length",
            "立铣刀挠度",
            "让刀",
            "刀具刚度",
            "铣刀变形",
        ),
        inputs=(
            Param("flutes", "Number of flutes: 2, 3 or 4.", symbol="z", hard_max=4.0, hard_min=2.0, whole=True),
            Param(
                "force",
                "Force square to the axis at the tip.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter", "Diameter of the cutter.", unit="mm", symbol="D_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shank_diameter",
                "Diameter of the shank.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flute_length",
                "Length of the fluted part.",
                unit="mm",
                symbol="L_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overhang",
                "Length from the tip to the holder.",
                unit="mm",
                symbol="L_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus: about 200 GPa for high speed steel, 550 to 650 GPa for carbide.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "greatest_deflection",
                "Deflection allowed, for the force.",
                unit="mm",
                symbol="δ_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at the tip.", "mm", "δ"),
            Output("stiffness", "Stiffness at the tip.", "N/mm", "k"),
            Output("solid_ratio", "Deflection over that of a plain round bar of the same diameters.", "1", "r"),
            Output("largest_force", "Force that gives the deflection allowed.", "N", "F_lim"),
        ),
        formulas=(
            "δ = C·(F/E)·(L_1³/D_1⁴ + (L_2³ − L_1³)/D_2⁴)^N",
            "C = 7.93, 8.30, 9.05; N = 0.974, 0.965, 0.950 (2, 3, 4 flutes)",
            "k = F/δ, F_lim = k·δ_lim",
            "r = δ·3·π·E/(64·F·(L_1³/D_1⁴ + (L_2³ − L_1³)/D_2⁴))",
        ),
        assumptions=(
            "The tool is held rigidly at the holder and loaded at its tip; this is on the safe side for a cut along the flutes.",
        ),
        limitations=(
            "The constants were fitted to usual end mills of 6 to 20 mm; the source gives an error below 5 % against its beam model.",
            "Holder, spindle and collet add to the deflection, often as much as the tool.",
            "The formula is not free of units: it holds with lengths in mm, which this calculation takes care of.",
        ),
        sources=(KIVANC,),
        related=(
            "mechanical/Y-2007",
            "mechanical/Y-2103",
            "mechanical/Y-2104",
        ),
        formula=_formula,
    )
)
