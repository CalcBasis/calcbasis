"""mechanical/Y-5009 — round blanks in one or more rows: strip width and yield."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NESTING

CALC_ID = "mechanical/Y-5009"


def _formula(v, ctx):
    d, rows = v["diameter"], v["rows"]
    pitch = d + v["bridge"]
    step = pitch * math.sqrt(3.0) / 2.0
    area = math.pi * d**2 / 4.0

    def width(k: float) -> float:
        return d + (k - 1.0) * step + 2.0 * v["edge_bridge"]

    use, single = rows * area / (pitch * width(rows)), area / (pitch * width(1.0))
    if v["largest_width"] is not None and width(rows) > v["largest_width"]:
        ctx.warn("strip_too_narrow", "The strip on hand is too narrow for this number of rows.")
    return {
        "pitch": pitch,
        "row_distance": step,
        "strip_width": width(rows),
        "use": use,
        "single_row_use": single,
        "saving": 1.0 - single / use,
        "limit_use": area / (pitch * step),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Round blanks in one or more rows: strip width and yield",
        version="1.0.0",
        summary="Strip width, pitch and use of the material for round blanks in one or several staggered rows, compared with a single row.",
        keywords=(
            "round blanks",
            "staggered rows",
            "nesting",
            "material yield",
            "圆片排样",
            "错排",
            "多排",
            "材料利用率",
        ),
        inputs=(
            Param("diameter", "Diameter of the blank.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("bridge", "Bridge between two blanks.", unit="mm", symbol="a", hard_min=0.0),
            Param("edge_bridge", "Bridge to the edge of the strip.", unit="mm", symbol="e", hard_min=0.0),
            Param("rows", "Number of rows.", symbol="k", hard_min=1.0, whole=True, hard_max=1000.0),
            Param(
                "largest_width",
                "Largest width of strip that is on hand.",
                unit="mm",
                symbol="W_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pitch", "Distance of the blanks in a row.", "mm", "C"),
            Output("row_distance", "Distance of two rows.", "mm", "r"),
            Output("strip_width", "Width of the strip.", "mm", "W"),
            Output("use", "Area of the blanks over the area of the strip.", "1", "η"),
            Output("single_row_use", "The same for one row.", "1", "η_1"),
            Output("saving", "Strip area saved against one row, for the same number of blanks.", "1", "s"),
            Output("limit_use", "Use that endless rows would reach.", "1", "η_i"),
        ),
        formulas=(
            "C = D + a, r = C·√3/2",
            "W = D + (k − 1)·r + 2·e",
            "η = k·π·D²/(4·C·W)",
            "s = 1 − η_1/η, η_i = π·D²/(2·√3·C²)",
        ),
        assumptions=(
            "The rows are shifted by half a pitch, so each blank has the same bridge to its six neighbours.",
            "Losses at the two ends of the strip are left out.",
        ),
        limitations=("More rows need a wider press and a tool with more punches or a strip that is fed in a zigzag.",),
        sources=(NESTING,),
        related=(
            "mechanical/Y-5008",
            "mechanical/Y-5001",
        ),
        formula=_formula,
    )
)
