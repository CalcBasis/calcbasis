"""mechanical/Y-2302 — hole diameter for a thread forming tap."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import THREAD, VOLUME, bisect, one_of, scope_error

CALC_ID = "mechanical/Y-2302"


def _hole(major, pitch, share):
    """Hole with the same metal as a thread of this share of the full height."""
    height = share * 0.625 * pitch * math.sqrt(3.0) / 2.0
    outer = major / 2.0
    inner = outer - height
    # width of the groove at radius r: a + b·(outer − r)
    a, b = pitch / 8.0, 2.0 / math.sqrt(3.0)
    moment = a * height * (outer - height / 2.0) + b * height**2 * (outer / 2.0 - height / 3.0)
    return 2.0 * math.sqrt(inner**2 + 2.0 * moment / pitch), 2.0 * inner


def _formula(v, ctx):
    major, pitch = v["major_diameter"], v["pitch"]
    if major <= 1.25 * pitch:
        raise scope_error(CALC_ID, "the pitch is too large for this diameter.", "Check diameter and pitch.")
    if one_of(CALC_ID, v, ("engagement", "hole_diameter")) == "engagement":
        share = v["engagement"]
    else:
        wanted = v["hole_diameter"]
        if wanted >= major:
            raise scope_error(CALC_ID, "the hole is as wide as the thread.", "Take a smaller hole.")
        if wanted < _hole(major, pitch, 1.0)[0]:
            raise scope_error(
                CALC_ID, "the hole holds more metal than the full thread.", "Take a larger hole, or the tap will jam."
            )
        share = bisect(lambda x: major - _hole(major, pitch, x)[0] - (major - wanted), 0.0, 1.0)
    hole, minor = _hole(major, pitch, share)
    return {
        "hole_diameter": hole,
        "engagement": share,
        "formed_minor_diameter": minor,
        "cut_tap_drill": minor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hole diameter for a thread forming tap",
        version="1.0.0",
        summary="Hole diameter for a chipless forming tap from the thread engagement wanted, or the engagement from the hole, by keeping the volume of metal between hole and thread.",
        keywords=(
            "form tap",
            "roll tap",
            "thread forming",
            "chipless tapping",
            "挤压丝锥",
            "挤压攻丝",
            "无屑攻丝",
            "底孔直径",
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
                "engagement",
                "Thread height wanted as a share of 5/8 of the sharp height. Give this or hole_diameter.",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hole_diameter",
                "Diameter of the hole before tapping. Give this or engagement.",
                unit="mm",
                symbol="d_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("hole_diameter", "Diameter of the hole before tapping.", "mm", "d_h"),
            Output("engagement", "Thread height as a share of 5/8 of the sharp height.", "1", "e"),
            Output("formed_minor_diameter", "Minor diameter after forming.", "mm", "D_f"),
            Output("cut_tap_drill", "Hole that a cutting tap needs for the same engagement.", "mm", "d_c"),
        ),
        formulas=(
            "D_f = D − 1.25·e·H, H = P·√3/2",
            "w(r) = P/8 + (D − 2·r)/√3",
            "d_h² = D_f² + (8/P)·∫ r·w(r) dr from D_f/2 to D/2",
        ),
        assumptions=(
            "The thread has flanks at 60°, a groove that is flat over P/8 at the major diameter, and a flat crest.",
            "No metal flows along the hole.",
        ),
        limitations=(
            "Real crests keep a small groove in the middle, and the tap is a little larger than the nominal diameter; the drill advice of the tap maker comes first.",
            "The hole must be held more closely than for a cutting tap: the engagement changes about twice as fast.",
            "Only ductile metals can be formed.",
        ),
        sources=(
            VOLUME,
            THREAD,
        ),
        related=(
            "mechanical/Y-2301",
            "mechanical/B-01",
        ),
        formula=_formula,
    )
)
