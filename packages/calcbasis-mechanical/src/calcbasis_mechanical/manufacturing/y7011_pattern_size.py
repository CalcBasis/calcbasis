"""mechanical/Y-7011 — pattern size with contraction and machining allowance."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHRINKAGE, scope_error

CALC_ID = "mechanical/Y-7011"


def _formula(v, ctx):
    sign = 1.0 if v["size_kind"] == "outer" else -1.0
    casting = v["finished_size"] + sign * v["machined_faces"] * v["machining_allowance"]
    if casting <= 0.0:
        raise scope_error(CALC_ID, "the allowance closes the bore.", "Cast it solid and drill it.")
    first, second = v["contraction"] / 100.0, v["master_contraction"] / 100.0
    if v["counted_from"] == "casting":
        factor = (1.0 + first) * (1.0 + second)
    else:
        factor = 1.0 / ((1.0 - first) * (1.0 - second))
    pattern = factor * casting
    wide = pattern + sign * 2.0 * v["draft_height"] * math.tan(math.radians(v["draft_angle"]))
    if wide <= 0.0:
        raise scope_error(CALC_ID, "the draft closes the bore.", "Use less draft or a core.")
    return {
        "casting_size": casting,
        "pattern_size": pattern,
        "wide_end": wide,
        "scale_factor": factor,
        "shrinkage_allowance": pattern - casting,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pattern size with contraction and machining allowance",
        version="1.0.0",
        summary="Size of a pattern from the finished size, the machining allowance and the contraction of the metal, also for a master pattern that shrinks twice, with the draft added over the height.",
        keywords=(
            "pattern allowance",
            "shrinkage allowance",
            "contraction",
            "patternmaker",
            "draft",
            "模样尺寸",
            "收缩余量",
            "缩尺",
            "拔模斜度",
        ),
        inputs=(
            Param(
                "finished_size",
                "Finished size of the part.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machining_allowance",
                "Allowance on one machined face.",
                unit="mm",
                symbol="z",
                required=False,
                default=0.0,
                default_reason="not machined",
                hard_min=0.0,
            ),
            Param(
                "machined_faces",
                "Faces with allowance at the ends of this size: 0, 1 or 2.",
                symbol="n",
                required=False,
                default=2,
                default_reason="both ends",
                hard_max=2.0,
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "size_kind",
                "Outer size, or a bore whose allowance goes inward.",
                kind="choice",
                choices=("outer", "bore"),
                required=False,
                default="outer",
                default_reason="outer size",
            ),
            Param(
                "contraction",
                "Linear contraction of the metal.",
                unit="percent",
                symbol="s",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "counted_from",
                "Size the contraction is counted from.",
                kind="choice",
                choices=("casting", "pattern"),
                required=False,
                default="casting",
                default_reason="rule of the contraction scale",
            ),
            Param(
                "master_contraction",
                "Contraction of the metal of the working pattern, for a master pattern.",
                unit="percent",
                symbol="s_2",
                required=False,
                default=0.0,
                default_reason="no master pattern",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "draft_height",
                "Height over which draft is added.",
                unit="mm",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="no draft",
                hard_min=0.0,
            ),
            Param(
                "draft_angle",
                "Draft angle on each side.",
                unit="deg",
                symbol="φ",
                required=False,
                default=0.0,
                default_reason="no draft",
                hard_min=0.0,
                hard_max=15.0,
            ),
        ),
        outputs=(
            Output("casting_size", "Size of the raw casting at the narrow end.", "mm", "L_c"),
            Output("pattern_size", "Size of the pattern at the narrow end.", "mm", "L_p"),
            Output("wide_end", "Size of the pattern at the wide end.", "mm", "L_w"),
            Output("scale_factor", "Pattern size over casting size.", "1", "f"),
            Output("shrinkage_allowance", "Pattern size less casting size.", "mm", "Δ_s"),
        ),
        formulas=(
            "L_c = L ± n·z",
            "L_p = f·L_c, f = (1 + s)·(1 + s_2) from the casting, 1/((1 − s)·(1 − s_2)) from the pattern",
            "L_w = L_p ± 2·h·tan φ",
        ),
        assumptions=(
            "The casting contracts freely and evenly.",
            "Draft adds metal to an outer size and takes it from a bore.",
        ),
        limitations=(
            "Cores and ribs hinder the contraction; the real value is then smaller than the free one.",
            "Values for the contraction are not part of this calculation; they belong to the metal and the shape.",
            "Tolerances and machining allowances of castings are in mechanical/M-1009.",
        ),
        sources=(SHRINKAGE,),
        related=(
            "mechanical/M-1009",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
