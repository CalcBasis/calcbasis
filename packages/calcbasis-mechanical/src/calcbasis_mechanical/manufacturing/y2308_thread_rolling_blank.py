"""mechanical/Y-2308 — blank diameter for thread rolling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..machine._strength import bisect
from ._common import VOLUME_KEPT, scope_error

CALC_ID = "mechanical/Y-2308"


def _square(major, minor, pitch, root):
    """Square of the diameter of a bar with the volume of the thread; the root of the dies stays, the crest fills."""
    crest = pitch - root - (major - minor) * SLOPE
    flanks = (major - minor) * SLOPE
    mean = (major**2 + major * minor + minor**2) / 3.0
    return (crest * major**2 + root * minor**2 + flanks * mean) / pitch


SLOPE = math.tan(math.radians(30.0))


def _formula(v, ctx):
    major, minor, pitch = v["major_diameter"], v["minor_diameter"], v["pitch"]
    crest = pitch / 8.0 if v["crest_flat"] is None else v["crest_flat"]
    root = pitch - crest - (major - minor) * SLOPE
    if major <= minor or root < -1e-9 * pitch or crest >= pitch:
        raise scope_error(CALC_ID, "diameters and pitch do not make a 60° thread.", "Check them against the profile.")
    root = max(0.0, root)
    blank = math.sqrt(_square(major, minor, pitch, root))
    middle = major - (pitch / 2.0 - crest) / SLOPE
    # the volume grows with the major diameter by the width of the crest
    gain = pitch * blank / (crest * major) if crest > 0.0 else None
    out = {
        "blank": blank,
        "pitch_diameter": middle,
        "blank_offset": blank - middle,
        "root_flat": root,
    }
    if gain is not None:
        out["gain"] = gain
    if v["blank_diameter"] is not None:
        given = v["blank_diameter"] ** 2
        sharp = minor + (pitch - root) / SLOPE  # crest ends in a point
        if not minor**2 < given <= _square(sharp, minor, pitch, root):
            raise scope_error(CALC_ID, "this blank does not fill the thread.", "Take a blank closer to the result.")
        out["major_result"] = bisect(lambda x: _square(x, minor, pitch, root) - given, minor, sharp)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blank diameter for thread rolling",
        version="1.0.0",
        summary="Diameter of the blank for a rolled 60° thread from constant volume, the major diameter that a given blank leads to, and how strongly the blank acts on the thread.",
        keywords=(
            "thread rolling",
            "blank diameter",
            "rolled thread",
            "constant volume",
            "滚丝",
            "搓丝",
            "螺纹滚压",
            "坯径",
        ),
        inputs=(
            Param(
                "major_diameter",
                "Major diameter of the rolled thread, at the middle of its tolerance.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "minor_diameter",
                "Minor diameter, at the flat of the root.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param("crest_flat", "Width of the flat at the crest.", unit="mm", symbol="c", required=False, hard_min=0.0),
            Param(
                "blank_diameter",
                "Blank at hand, to get the thread it gives.",
                unit="mm",
                symbol="d_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("blank", "Blank diameter.", "mm", "d_0"),
            Output("pitch_diameter", "Pitch diameter of the thread.", "mm", "d_2"),
            Output("blank_offset", "Blank less pitch diameter.", "mm", "Δ_b"),
            Output("root_flat", "Width of the flat at the root.", "mm", "r_f"),
            Output("major_result", "Major diameter with the blank at hand.", "mm", "d_r"),
            Output("gain", "Change of the major diameter per change of the blank.", "1", "g"),
        ),
        formulas=(
            "r_f = P − c − (d − d_1)·tan 30°, c = P/8 if left out",
            "d_0² = (c·d² + r_f·d_1² + (P − c − r_f)·(d² + d·d_1 + d_1²)/3)/P",
            "g = P·d_0/(c·d)",
        ),
        assumptions=(
            "The volume stays the same and the bar does not get longer.",
            "The flanks are straight at 60°; the rounding of root and crest is left out.",
        ),
        limitations=(
            "Parts with a short thread get longer, so they need a slightly larger blank; roll a few and correct.",
            "Plating is not included: take its thickness off the thread first.",
        ),
        sources=(VOLUME_KEPT,),
        related=(
            "mechanical/Y-2302",
            "mechanical/Y-2310",
            "mechanical/Y-6001",
        ),
        formula=_formula,
    )
)
