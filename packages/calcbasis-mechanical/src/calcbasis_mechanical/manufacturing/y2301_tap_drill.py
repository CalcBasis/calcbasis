"""mechanical/Y-2301 — tap drill diameter and thread engagement."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RED_SEAL, THREAD, one_of, scope_error

CALC_ID = "mechanical/Y-2301"


def _formula(v, ctx):
    major, pitch = v["major_diameter"], v["pitch"]
    sharp = pitch * math.sqrt(3.0) / 2.0
    minor = major - 1.25 * sharp
    if minor <= 0.0:
        raise scope_error(CALC_ID, "the pitch is too large for this diameter.", "Check diameter and pitch.")
    if v["drill_diameter"] is None and v["engagement"] is None:
        hole = major - pitch
    elif one_of(CALC_ID, v, ("drill_diameter", "engagement")) == "drill_diameter":
        hole = v["drill_diameter"]
    else:
        hole = major - 2.0 * v["engagement"] * sharp * (0.625 if v["basis"] == "iso" else 0.75)
    if hole >= major:
        raise scope_error(CALC_ID, "the hole is as wide as the thread.", "Take a smaller drill.")
    if hole < minor * (1.0 - 1e-9):
        ctx.warn("hole_too_small", "The hole is smaller than the basic minor diameter: the tap may jam and break.")
    return {
        "drill_diameter": hole,
        "engagement_iso": (major - hole) / (1.25 * sharp),
        "engagement_american": (major - hole) / (1.5 * sharp),
        "simple_drill": major - pitch,
        "minor_diameter": minor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tap drill diameter and thread engagement",
        version="1.0.0",
        summary="Drill diameter for a cut internal 60° thread from the thread engagement wanted, or the engagement that a drill leaves, on the basis of ISO and of American tables.",
        keywords=(
            "tap drill",
            "tapping hole",
            "percent of thread",
            "thread engagement",
            "攻丝底孔",
            "底孔直径",
            "牙高率",
            "螺纹底孔",
        ),
        inputs=(
            Param(
                "major_diameter",
                "Nominal diameter of the thread.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "drill_diameter",
                "Diameter of the hole. Give this or engagement; without both the hole is diameter less pitch.",
                unit="mm",
                symbol="d_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "engagement",
                "Thread height wanted as a share of the full height. Give this or drill_diameter.",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "basis",
                "Full height for the share: iso takes 5/8 of the sharp thread height, american 3/4, as in the usual tables of the percentage of thread.",
                kind="choice",
                choices=("iso", "american"),
                required=False,
                default="iso",
                default_reason="basic profile of ISO metric and unified threads",
            ),
        ),
        outputs=(
            Output("drill_diameter", "Diameter of the hole.", "mm", "d_h"),
            Output("engagement_iso", "Thread height as a share of 5/8 of the sharp height.", "1", "e_iso"),
            Output("engagement_american", "Thread height as a share of 3/4 of the sharp height.", "1", "e_am"),
            Output("simple_drill", "Rule of thumb: diameter less pitch.", "mm", "d_s"),
            Output("minor_diameter", "Basic minor diameter.", "mm", "D_1"),
        ),
        formulas=(
            "H = P·√3/2",
            "d_h = D − 2·e·h_f, h_f = 5·H/8 (iso), 3·H/4 (american)",
            "e_iso = (D − d_h)/(1.25·H), e_am = (D − d_h)/(1.5·H)",
            "d_s = D − P, D_1 = D − 1.25·H",
        ),
        assumptions=("The thread has flanks at 60° and is cut, not formed.",),
        limitations=(
            "The hole must also lie within the tolerance of the minor diameter; mechanical/B-57 gives it for ISO metric threads.",
            "A drill usually cuts a little larger than its own diameter.",
            "For pipe threads and other flank angles use their own tables.",
        ),
        sources=(
            RED_SEAL,
            THREAD,
        ),
        related=(
            "mechanical/B-01",
            "mechanical/B-57",
            "mechanical/Y-2302",
        ),
        formula=_formula,
    )
)
