"""mechanical/Y-6004 — heading: stock length and limit of free length."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import OPEN_UPSET, VOLUME_KEPT, scope_error

CALC_ID = "mechanical/Y-6004"


def _formula(v, ctx):
    bar, wide, high, shape = v["bar_diameter"], v["head_diameter"], v["head_height"], v["head_shape"]
    if wide <= bar:
        raise scope_error(CALC_ID, "the head is not wider than the bar.", "Check the diameters.")
    most = v["ratio_limit"] * bar * math.pi * bar**2 / 4.0 / (1.0 + v["flash_share"] / 100.0)
    if shape == "cylinder":
        volume = math.pi * wide**2 * high / 4.0
        largest = math.sqrt(4.0 * most / (math.pi * high))
    elif shape == "cone":
        volume = math.pi * high * (wide**2 + wide * bar + bar**2) / 12.0
        largest = -0.5 * bar + math.sqrt(max(12.0 * most / (math.pi * high) - 0.75 * bar**2, 0.0))
    else:
        volume = math.pi * high * (0.75 * wide**2 + high**2) / 6.0
        largest = math.sqrt(max((6.0 * most / (math.pi * high) - high**2) / 0.75, 0.0))
    stock = volume * (1.0 + v["flash_share"] / 100.0) / (math.pi * bar**2 / 4.0)
    ratio = stock / bar
    if ratio > v["ratio_limit"] * (1.0 + 1e-9):
        ctx.warn("buckles", "The free length is above the limit: upset in two or more steps with a tapered recess.")
    elif ratio > 2.5:
        ctx.warn("near_limit", "The free length is above 2.5 diameters, the usual practice for one blow.")
    out = {
        "head_volume": volume / 1000.0,
        "stock_length": stock,
        "length_ratio": ratio,
        "limit_use": ratio / v["ratio_limit"],
        "strain": math.log(stock / high),
    }
    if largest > bar:
        out["largest_head"] = largest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heading: stock length and limit of free length",
        version="1.0.0",
        summary="Length of bar needed for a cylindrical, conical or domed head and whether this free length can be upset in one blow without buckling.",
        keywords=(
            "heading",
            "cold heading",
            "upset head",
            "free length",
            "镦头",
            "冷镦",
            "高径比",
            "镦锻料长",
        ),
        inputs=(
            Param("bar_diameter", "Diameter of the bar.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("head_shape", "Shape of the head.", kind="choice", choices=("cylinder", "cone", "dome")),
            Param(
                "head_diameter",
                "Largest diameter of the head.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("head_height", "Height of the head.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flash_share",
                "Metal lost in flash or trimming, over the volume of the head.",
                unit="percent",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="no flash",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "ratio_limit",
                "Largest free length in bar diameters for one blow.",
                symbol="s_lim",
                required=False,
                default=3.0,
                default_reason="limit of the source",
                hard_max=10.0,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("head_volume", "Volume of the head.", "cm**3", "V"),
            Output("stock_length", "Length of bar that goes into the head.", "mm", "l_0"),
            Output("length_ratio", "That length over the bar diameter.", "1", "s"),
            Output("limit_use", "Ratio over limit.", "1", "u"),
            Output("strain", "True strain of the length, cylinder of the same volume and height.", "1", "ε"),
            Output(
                "largest_head",
                "Diameter of the largest head of this height and shape that one blow can make.",
                "mm",
                "D_max",
            ),
        ),
        formulas=(
            "l_0 = V·(1 + f)/(π·d²/4)",
            "cylinder V = π·D²·H/4, cone V = π·H·(D² + D·d + d²)/12, dome V = π·H·(3·D²/4 + H²)/6",
            "s = l_0/d ≤ s_lim",
            "ε = ln(l_0/H)",
        ),
        assumptions=(
            "The shank is held in a die and keeps its diameter.",
            "The bar is round, cut square and hit along its axis.",
        ),
        limitations=(
            "The limit is a rule of practice; poorly cut ends or an offset blow buckle shorter lengths.",
            "The flat between an underhead radius and the shank is not included.",
        ),
        sources=(
            OPEN_UPSET,
            VOLUME_KEPT,
        ),
        related=(
            "mechanical/Y-6001",
            "mechanical/Y-6008",
            "mechanical/Y-6009",
        ),
        formula=_formula,
    )
)
