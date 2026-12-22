"""mechanical/M-4103 — chordal tooth thickness and height for the gear tooth caliper."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gear import (
    ADDENDUM,
    HELIX,
    INVOLUTE,
    IS_7504,
    MODULE,
    PRESSURE,
    SHORTENING,
    TEETH,
    gear,
    involute,
    shift,
)

CALC_ID = "mechanical/M-4103"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    teeth = g.z * involute(g.alpha_t) / involute(g.alpha_n)
    radius = g.m_n * teeth / 2.0
    addendum = g.m_n * (v["addendum_coefficient"] + g.x - v["tip_shortening"])
    thickness = g.s_t * math.cos(g.beta) - v["thickness_reduction"]
    if thickness <= 0.0 or addendum <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tooth thickness {thickness:.6g} mm and addendum {addendum:.6g} mm have to be positive.",
            hint="Give a larger profile shift coefficient; the reference circle has to cut the tooth.",
        )
    half = thickness / (2.0 * radius)
    constant = thickness * math.cos(g.alpha_n) ** 2
    return {
        "chord": 2.0 * radius * math.sin(half),
        "chord_height": addendum + radius * (1.0 - math.cos(half)),
        "constant_chord": constant,
        "constant_chord_height": addendum - constant / 2.0 * math.tan(g.alpha_n),
        "arc_thickness": thickness,
        "virtual_teeth": teeth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chordal tooth thickness and height",
        version="1.0.0",
        summary=(
            "Settings of a gear tooth caliper: chord and height on the reference circle, and the constant chord, which does "
            "not depend on the number of teeth."
        ),
        keywords=(
            "chordal tooth thickness",
            "chordal addendum",
            "constant chord",
            "gear tooth caliper",
            "gear tooth vernier",
            "弦齿厚",
            "弦齿高",
            "固定弦齿厚",
            "齿厚卡尺",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            shift(),
            ADDENDUM,
            SHORTENING,
            Param(
                "thickness_reduction",
                "Reduction of the normal tooth thickness on the reference circle for backlash.",
                unit="mm",
                symbol="Δs_n",
                default=0.0,
                default_reason="nominal tooth without backlash",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("chord", "Chord of the tooth on the reference circle, normal section.", "mm", "s_c"),
            Output("chord_height", "Height from the tip to this chord.", "mm", "h_c"),
            Output("constant_chord", "Constant chord.", "mm", "s_cc"),
            Output("constant_chord_height", "Height from the tip to the constant chord.", "mm", "h_cc"),
            Output("arc_thickness", "Normal tooth thickness along the arc.", "mm", "s_n"),
            Output("virtual_teeth", "Virtual number of teeth.", "1", "z_v", intermediate=True),
        ),
        formulas=(
            "s_n = m_n·(π/2 + 2·x·tan α_n) − Δs_n",
            "z_v = z·inv α_t/inv α_n, ψ = s_n/(m_n·z_v)",
            "s_c = m_n·z_v·sin ψ",
            "h_c = m_n·(h_a* + x − k) + m_n·z_v·(1 − cos ψ)/2",
            "s_cc = s_n·cos²α_n",
            "h_cc = m_n·(h_a* + x − k) − (s_cc/2)·tan α_n",
        ),
        assumptions=("The caliper rests on the tip circle, which has its nominal diameter.",),
        limitations=(
            "Correct the height by half the deviation of the real tip diameter.",
            "Two sharp caliper edges wear: for close tolerances use the span or pins.",
            "External gears.",
        ),
        sources=(
            replace(
                IS_7504,
                section="6.4.1",
                note="Extended by the addendum coefficient, tip shortening and thickness reduction, which only shift the "
                "height or the arc.",
            ),
            INVOLUTE,
        ),
        related=("mechanical/M-4101", "mechanical/M-4102", "mechanical/M-4012"),
        formula=_formula,
    )
)
