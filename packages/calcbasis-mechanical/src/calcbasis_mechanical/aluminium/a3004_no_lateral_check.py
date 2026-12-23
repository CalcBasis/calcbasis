"""mechanical/A-3004 — aluminium beams that need no lateral buckling check (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, PROOF, choice, gb50429, positive

CALC_ID = "mechanical/A-3004"
BASE = {"top_flange": 7.8, "bottom_flange": 12.0, "side_supports": 9.5}


def _formula(v, ctx):
    most = BASE[v["case"]] * sqrt(240.0 / v["proof_strength"])
    ratio = v["free_length"] * 1.0e3 / v["flange_width"]
    if ratio > most * (1.0 + EPS):
        ctx.warn(
            "check_needed", f"l/b = {ratio:.1f} is above {most:.1f}: check lateral buckling with A-3002 and A-3003."
        )
    return {
        "utilization": ratio / most,
        "ratio": ratio,
        "ratio_limit": most,
        "longest_length": most * v["flange_width"] / 1.0e3,
        "needed_width": v["free_length"] * 1.0e3 / most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams without a lateral buckling check (GB 50429)",
        version="1.0.0",
        summary=(
            "Longest distance between side supports at which a simply supported aluminium I-beam needs no check of "
            "lateral-torsional buckling by GB 50429-2007, from the flange width and the proof strength."
        ),
        keywords=(
            "aluminium beam unbraced length limit",
            "aluminum I-beam l/b ratio",
            "side support spacing aluminium beam",
            "铝合金梁 不需计算整体稳定",
            "铝合金工字梁 侧向支承间距",
            "l/b 限值 铝合金",
        ),
        inputs=(
            choice(
                "case",
                "No side support and the load on the top flange, no side support and the load on the bottom flange, or "
                "side supports within the span with any load.",
                *BASE,
            ),
            PROOF,
            positive("free_length", "Free length of the flange in compression.", "m", "l"),
            positive("flange_width", "Width of the flange in compression.", "mm", "b"),
        ),
        outputs=(
            Output("utilization", "Ratio over its limit; at most 1 if no check is needed.", "1", "U"),
            Output("ratio", "Free length over flange width.", "1", "r"),
            Output("ratio_limit", "Largest ratio without a check.", "1", "r_lim"),
            Output("longest_length", "Longest free length without a check.", "m", "l_max"),
            Output("needed_width", "Flange width for this length.", "mm", "b_min"),
        ),
        formulas=(
            "r = l/b, r_lim = r_0·√(240 MPa/f_02)",
            "r_0 = 7.8 load on the top flange, 12.0 on the bottom flange, 9.5 with side supports",
            "l_max = r_lim·b, b_min = l/r_lim",
        ),
        assumptions=(
            "Simply supported I-beam with a constant section, supports that stop twisting.",
            "A deck that is fixed to the flange in compression and stops it from moving sideways makes the check needless "
            "at any length.",
        ),
        limitations=(GB_NOTE, "Not for channels, tees, cantilevers or continuous beams."),
        sources=(gb50429("6.2.1 and table 6.2.1", "Largest ratios of length to flange width."),),
        related=("mechanical/A-3002", "mechanical/A-3003"),
        formula=_formula,
    )
)
