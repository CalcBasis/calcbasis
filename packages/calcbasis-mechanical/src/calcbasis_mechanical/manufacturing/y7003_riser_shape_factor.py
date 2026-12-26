"""mechanical/Y-7003 — riser size on steel castings by the shape factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IOWA_RED, scope_error

CALC_ID = "mechanical/Y-7003"


def _formula(v, ctx):
    length, width, thick = v["length"], v["width"], v["thickness"]
    if thick > min(length, width) * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the thickness is not the smallest size.", "Give the smallest size as thickness.")
    factor = (length + width) / thick
    if factor > 40.0:
        ctx.warn("thin_plate", "The curve of the source ends at a shape factor of 40.")
    ratio = 2.51 * factor**-0.74
    casting = length * width * thick
    volume = ratio * casting
    diameter = (4.0 * volume / (math.pi * v["height_ratio"])) ** (1.0 / 3.0)
    if v["height_ratio"] > 1.5:
        ctx.warn("tall_riser", "Above 1.5 diameters more height costs metal and can leave a second cavity.")
    return {
        "riser_diameter": diameter,
        "riser_height": v["height_ratio"] * diameter,
        "shape_factor": factor,
        "volume_ratio": ratio,
        "riser_volume": volume / 1000.0,
        "casting_volume": casting / 1000.0,
        "casting_yield": 100.0 / (1.0 + ratio),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Riser size on steel castings by the shape factor",
        version="1.0.0",
        summary="Volume, diameter and height of an open round riser for a plate or bar section of steel from the shape factor (length + width)/thickness, with the casting yield.",
        keywords=(
            "riser size",
            "shape factor",
            "riser diameter",
            "steel casting",
            "feeder",
            "冒口尺寸",
            "冒口直径",
            "形状系数",
            "冒口体积",
        ),
        inputs=(
            Param(
                "length",
                "Length of the section that this riser feeds.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of that section.", unit="mm", symbol="W", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness", "Thickness of that section.", unit="mm", symbol="T", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "height_ratio",
                "Height of the riser over its diameter.",
                symbol="h_r",
                required=False,
                default=1.0,
                default_reason="height equal to diameter",
                hard_max=2.0,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("riser_diameter", "Diameter of the riser.", "mm", "D_R"),
            Output("riser_height", "Height of the riser.", "mm", "H_R"),
            Output("shape_factor", "Shape factor.", "1", "SF"),
            Output("volume_ratio", "Riser volume over casting volume.", "1", "q_V"),
            Output("riser_volume", "Volume of the riser.", "cm**3", "V_R"),
            Output("casting_volume", "Volume of the section.", "cm**3", "V_C"),
            Output("casting_yield", "Section over section and riser.", "percent", "Y_c"),
        ),
        formulas=(
            "SF = (L + W)/T",
            "q_V = V_R/V_C = 2.51·SF^(−0.74)",
            "D_R = (4·V_R/(π·h_r))^(1/3), H_R = h_r·D_R",
        ),
        assumptions=(
            "Round open riser without sleeve or hot topping.",
            "The riser feeds one section with even thickness.",
        ),
        limitations=(
            "For carbon and low alloy steel in sand moulds.",
            "The feeding distance must be checked as well: a large riser does not feed farther along a thin plate.",
            "Insulating sleeves allow much smaller risers; follow the data of their maker.",
        ),
        sources=(IOWA_RED,),
        related=(
            "mechanical/Y-7002",
            "mechanical/Y-7005",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
