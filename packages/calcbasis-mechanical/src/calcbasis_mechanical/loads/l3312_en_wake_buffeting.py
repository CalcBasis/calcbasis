"""mechanical/L-3312 — check for wake buffeting, EN 1991-1-4 6.3.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4

CALC_ID = "mechanical/L-3312"

SLENDER = {"building": 4.0, "chimney": 6.5}


def _formula(v, ctx):
    limit = SLENDER[v["structure"]]
    ratio = v["height"] / v["width"]
    spacing = v["distance"] / v["upstream_width"]
    slender = ratio > limit
    far, stiff = spacing > 25.0, v["natural_frequency"] > 1.0
    needed = slender and not far and not stiff
    if needed:
        ctx.warn(
            "specialist_needed",
            "Wake buffeting is not negligible: EN 1991-1-4 asks for wind tunnel tests or specialist advice.",
        )
    if not slender:
        ctx.warn("not_slender", f"h/d is not above {limit:g}; the clause does not ask for this check.")
    return {
        "buffeting_check": 1.0 if needed else 0.0,
        "slenderness": ratio,
        "slenderness_limit": limit,
        "relative_distance": spacing,
        "free_distance": 25.0 * v["upstream_width"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wake buffeting check for neighbouring towers (EN 1991-1-4 6.3.3)",
        version="1.0.0",
        summary="Tells if turbulence in the wake of an upstream building or chimney can be neglected for a slender building or chimney: distance above 25 upstream widths, or natural frequency above 1 Hz.",
        keywords=(
            "EN 1991-1-4",
            "wake buffeting",
            "tandem chimneys",
            "grouped buildings",
            "interference",
            "6.3.3",
            "尾流抖振",
            "相邻烟囱",
            "群体干扰",
            "高层建筑干扰",
        ),
        inputs=(
            Param("structure", "Type of the downstream structure.", kind="choice", choices=tuple(SLENDER)),
            Param(
                "height",
                "Height of the downstream structure.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Depth or diameter of the downstream structure.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance",
                "Distance between the two structures.",
                unit="m",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upstream_width",
                "Cross-wind dimension of the upstream structure.",
                unit="m",
                symbol="b_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "natural_frequency",
                "Lowest natural frequency of the downstream structure.",
                unit="Hz",
                symbol="n_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "buffeting_check",
                "1 when wind tunnel tests or specialist advice are needed, 0 when wake buffeting is negligible.",
                "1",
                "i_w",
            ),
            Output("slenderness", "Slenderness of the downstream structure.", "1", "h/d"),
            Output("slenderness_limit", "Slenderness above which the clause applies.", "1", "(h/d)_lim"),
            Output("relative_distance", "Distance in upstream widths.", "1", "a/b_u"),
            Output("free_distance", "Distance beyond which wake buffeting is negligible.", "m", "25 b_u"),
        ),
        formulas=(
            "clause applies: h/d > 4 (buildings), h/d > 6.5 (chimneys)",
            "negligible: a > 25 b_u or n_1 > 1 Hz",
        ),
        assumptions=("The two structures stand in line with the wind or in a group.",),
        limitations=(
            "The standard gives no amplification factor; the size of the effect comes from tests or specialist advice.",
            "Vortex shedding and interference galloping are separate checks (mechanical/L-3306, mechanical/L-3310).",
        ),
        sources=(
            en1991_1_4(
                "6.3.3(1), (2) and NOTE",
                "Limits h/d 4 and 6.5, distance 25 times the cross-wind dimension, frequency 1 Hz.",
            ),
        ),
        related=(
            "mechanical/L-3306",
            "mechanical/L-3310",
        ),
        formula=_formula,
    )
)
