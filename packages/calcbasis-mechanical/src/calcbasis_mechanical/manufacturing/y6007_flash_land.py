"""mechanical/Y-6007 — flash land of a closed forging die."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLASH_LAND, FLASH_RING

CALC_ID = "mechanical/Y-6007"


def _formula(v, ctx):
    slim, mass, billet = (
        v["part_diameter"] / v["part_height"],
        v["part_mass"],
        v["shape_complexity"] * v["billet_diameter"],
    )
    height = 2.1681 * slim**0.1178 * mass**0.3444 * billet**-0.0618
    ratio = 2.4246 * slim**0.0175 * mass**-0.2612 * billet**0.1689
    width = ratio * height
    relative = billet / height
    old = -0.09 + 2.0 * mass ** (1.0 / 3.0) - 0.01 * mass
    ring = (v["part_diameter"] + width) * width * height + (v["part_diameter"] + 2.0 * width) * v["gutter_section"]
    flash = v["density"] * math.pi * ring * 1.0e-9
    out = {
        "land_height": height,
        "land_width": width,
        "land_ratio": ratio,
        "relative_complexity": relative,
        "flash_mass": flash,
        "flash_share": 100.0 * flash / mass,
    }
    if old > 0.0 and mass <= 450.0:
        out["teterin_height"] = old
        out["teterin_width"] = old * (-0.02 + 0.0038 * billet / old + 4.93 / mass**0.2)
    if not (1.5 <= slim <= 7.5 and 1.0 <= mass <= 450.0 and 23.0 <= relative <= 485.0):
        ctx.warn(
            "outside_data",
            "The part lies outside the data behind the equations: diameter over height 1.5 to 7.5, mass 1 to 450 kg, "
            "relative complexity 23 to 485.",
        )
    solid = v["density"] * math.pi / 4.0 * v["part_diameter"] ** 2 * v["part_height"] * 1.0e-9
    if mass > solid * 1.001:
        ctx.warn(
            "mass_too_large", "The part weighs more than a full cylinder of its diameter and height: check the inputs."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flash land of a closed forging die",
        version="1.0.0",
        summary="Height and width of the flash land of a die for round forgings from the size, mass and shape of the part, with Teterin's formulas beside them, and the mass of the flash.",
        keywords=(
            "flash land",
            "flash thickness",
            "closed die forging",
            "flash gutter",
            "forging die design",
            "飞边槽",
            "飞边桥部",
            "飞边厚度",
            "模锻",
            "飞边重量",
        ),
        inputs=(
            Param(
                "part_diameter",
                "Diameter of the forged part without flash.",
                unit="mm",
                symbol="D_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_height",
                "Height of the forged part.",
                unit="mm",
                symbol="H_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_mass",
                "Mass of the forged part without flash.",
                unit="kg",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape_complexity",
                "Degree of shape complexity after Teterin: 1 for a plain disc, about 2 to 4 with hub and rim, up to about 7 for thin webs and high ribs.",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "billet_diameter",
                "Diameter of the round billet.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gutter_section",
                "Section of the metal that flows into the gutter behind the land.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                default=0.0,
                default_reason="only the land itself is filled",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the metal.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("land_height", "Height of the flash land.", "mm", "h_f"),
            Output("land_width", "Width of the flash land.", "mm", "b_f"),
            Output("land_ratio", "Width over height of the land.", "1", "r_b"),
            Output("relative_complexity", "Relative degree of shape complexity.", "1", "S_r", intermediate=True),
            Output("teterin_height", "Height after Teterin.", "mm", "h_T"),
            Output("teterin_width", "Width after Teterin.", "mm", "b_T"),
            Output("flash_mass", "Mass of the flash.", "kg", "m_g"),
            Output("flash_share", "Mass of the flash over the mass of the part.", "percent", "p_g"),
        ),
        formulas=(
            "h_f = 2.1681·(D_f/H_f)^0.1178·m_f^0.3444·(S·D_0)^−0.0618",
            "r_b = 2.4246·(D_f/H_f)^0.0175·m_f^−0.2612·(S·D_0)^0.1689, b_f = r_b·h_f",
            "h_T = −0.09 + 2·∛m_f − 0.01·m_f",
            "b_T = h_T·(−0.02 + 0.0038·S·D_0/h_T + 4.93/m_f^0.2)",
            "m_g = ρ·π·((D_f + b_f)·b_f·h_f + (D_f + 2·b_f)·A_g)",
        ),
        assumptions=(
            "The part is round and is struck across its axis, so that the flash runs all around it.",
            "The die closes until the flash is as thick as the land is high; the flash fills the whole land.",
        ),
        limitations=(
            "A regression through 33 dies of hammers and presses; single dies differ by some tenths of a millimetre in height and more in width.",
            "Give the degree of complexity from the pictures of the source or from similar parts; the calculation does not derive it from a drawing.",
            "Flash that is left in the gutter must be given; without it the mass of the flash is a lower limit.",
        ),
        sources=(
            FLASH_LAND,
            FLASH_RING,
        ),
        related=(
            "mechanical/Y-6005",
            "mechanical/Y-6006",
            "mechanical/Y-6008",
        ),
        formula=_formula,
    )
)
