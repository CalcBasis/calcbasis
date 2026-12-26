"""mechanical/Y-7005 — riser size from modulus and shrinkage volume."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RISER_BALANCE, round_area, scope_error

CALC_ID = "mechanical/Y-7005"


def _formula(v, ctx):
    shrink, share, tall = v["shrinkage"], v["feed_share"], v["height_ratio"]
    if share <= shrink:
        raise scope_error(
            CALC_ID, "the riser cannot even feed its own shrinkage.", "feed_share must be larger than shrinkage."
        )
    ends = 1.0 if v["position"] == "top" else 2.0
    shape = (4.0 * tall + ends) / tall
    by_modulus = v["modulus_ratio"] * v["casting_modulus"] * shape
    by_volume = (4.0 * shrink * v["casting_volume"] / (share - shrink) / (math.pi * tall)) ** (1.0 / 3.0)
    diameter = max(by_modulus, by_volume)
    volume = round_area(diameter) * tall * diameter
    if by_volume > by_modulus:
        ctx.warn("volume_governs", "The metal needed governs, as it does for compact castings with a small modulus.")
    return {
        "riser_diameter": 10.0 * diameter,
        "riser_height": 10.0 * tall * diameter,
        "diameter_modulus": 10.0 * by_modulus,
        "diameter_volume": 10.0 * by_volume,
        "riser_volume": volume,
        "riser_modulus": diameter / shape,
        "needed_metal": shrink / 100.0 * (v["casting_volume"] + volume),
        "casting_yield": 100.0 * v["casting_volume"] / (v["casting_volume"] + volume),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Riser size from modulus and shrinkage volume",
        version="1.0.0",
        summary="Diameter of a round riser that freezes later than the casting by a given ratio of the moduli and that holds enough liquid metal for the shrinkage; the larger diameter governs.",
        keywords=(
            "riser modulus",
            "feeder modulus",
            "shrinkage volume",
            "riser design",
            "冒口模数",
            "补缩",
            "收缩体积",
            "模数法",
        ),
        inputs=(
            Param(
                "casting_modulus",
                "Modulus of the casting, volume over cooling surface.",
                unit="cm",
                symbol="M_C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "casting_volume",
                "Volume of the casting fed by this riser.",
                unit="cm**3",
                symbol="V_C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_ratio",
                "Modulus of the riser over that of the casting.",
                symbol="k_M",
                hard_max=3.0,
                hard_min=1.0,
            ),
            Param(
                "shrinkage",
                "Shrinkage of the volume from pouring to solid.",
                unit="percent",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "feed_share",
                "Share of the riser that can flow into the casting.",
                unit="percent",
                symbol="ε_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "height_ratio",
                "Height of the riser over its diameter.",
                symbol="h_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "position", "Place of the riser: on top its foot does not cool.", kind="choice", choices=("top", "side")
            ),
        ),
        outputs=(
            Output("riser_diameter", "Diameter of the riser.", "mm", "D_R"),
            Output("riser_height", "Height of the riser.", "mm", "H_R"),
            Output("diameter_modulus", "Diameter needed to freeze later.", "mm", "D_1"),
            Output("diameter_volume", "Diameter needed to hold enough metal.", "mm", "D_2"),
            Output("riser_volume", "Volume of the riser.", "cm**3", "V_R"),
            Output("riser_modulus", "Modulus of the riser.", "cm", "M_R"),
            Output("needed_metal", "Metal that flows out of the riser.", "cm**3", "V_f"),
            Output("casting_yield", "Casting over casting and riser.", "percent", "Y_c"),
        ),
        formulas=(
            "M_R = D_R·h_r/(4·h_r + j), j = 1 on top, 2 at the side",
            "D_1 = k_M·M_C·(4·h_r + j)/h_r",
            "V_R ≥ β·V_C/(ε_f − β), D_2 = (4·V_R/(π·h_r))^(1/3)",
        ),
        assumptions=(
            "Round riser with flat ends in the same sand as the casting.",
            "Casting and riser shrink by the same share.",
        ),
        limitations=(
            "The surface lost at the joint is counted only at the foot of a top riser.",
            "Ratio, shrinkage and feed share depend on metal and riser; take them from the own practice or the maker of the sleeves.",
            "The feeding distance is a separate check.",
        ),
        sources=(RISER_BALANCE,),
        related=(
            "mechanical/Y-7001",
            "mechanical/Y-7003",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
