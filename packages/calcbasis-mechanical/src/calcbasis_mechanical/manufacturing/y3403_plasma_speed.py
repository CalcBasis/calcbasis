"""mechanical/Y-3403 — plasma cutting speed: rule of thumb."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PLASMA_REPORT

CALC_ID = "mechanical/Y-3403"


def _formula(v, ctx):
    face = v["thickness"] / math.cos(math.radians(v["bevel_angle"]))
    if face > 38.1 * (1.0 + 1e-9):
        ctx.warn("thick_plate", "The report compares speeds up to 1.5 in of cut face; beyond that this is a guess.")
    # 40 in²/min = 25806.4 mm²/min
    speed = 25806.4 * (1.25 if v["material"] == "aluminium" else 1.0) / face
    out = {"speed": speed, "face_width": face}
    if v["cut_length"] is not None:
        out["time"] = 1000.0 * v["cut_length"] / speed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plasma cutting speed: rule of thumb",
        version="1.0.0",
        summary="Rough plasma cutting speed for steel, stainless steel and aluminium from the plate thickness by an old rule of the shipyards, for square and bevel cuts, with the time for a length of cut.",
        keywords=(
            "plasma cutting",
            "cutting speed",
            "rule of thumb",
            "bevel",
            "等离子切割",
            "切割速度",
            "坡口切割",
            "估算",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "material",
                "Plate material.",
                kind="choice",
                choices=("steel", "aluminium"),
                required=False,
                default="steel",
                default_reason="mild and stainless steel share one rule",
            ),
            Param(
                "bevel_angle",
                "Angle of the cut from the square cut.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="square cut",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "cut_length",
                "Length of the cut.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed", "Cutting speed.", "mm/min", "v"),
            Output("face_width", "Width of the cut face, which counts for the speed.", "mm", "b"),
            Output("time", "Time for the length of cut.", "min", "t"),
        ),
        formulas=(
            "b = s/cos β",
            "v = 40·k/b in in/min and in",
            "k = 1 for steel, 1.25 for aluminium",
        ),
        assumptions=(
            "A powerful machine torch of the kind used in shipyards in 1976, with current to suit the plate.",
        ),
        limitations=(
            "For a first estimate only: the current, the gas and the torch set the real speed, so take the cutting table of the maker for work.",
            "Thin sheet is limited by the machine, not by the arc: do not use the very high speeds that the rule gives there.",
        ),
        sources=(PLASMA_REPORT,),
        related=(
            "mechanical/Y-3401",
            "mechanical/Y-3406",
            "mechanical/Y-3407",
        ),
        formula=_formula,
    )
)
