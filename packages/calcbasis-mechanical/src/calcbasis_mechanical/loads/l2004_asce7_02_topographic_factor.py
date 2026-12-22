"""mechanical/L-2004 — topographic factor K_zt, ASCE 7-02 6.5.7."""

from __future__ import annotations

from math import exp

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2004"

SHAPES = {  # Figure 6-4: K1/(H/Lh) for exposures B, C, D; γ; μ upwind, μ downwind
    "ridge": ((1.30, 1.45, 1.55), 3.0, 1.5, 1.5),
    "escarpment": ((0.75, 0.85, 0.95), 2.5, 1.5, 4.0),
    "hill": ((0.95, 1.05, 1.15), 4.0, 1.5, 1.5),
}
EXPOSURES = ("B", "C", "D")
LEAST_HEIGHT = {"B": 18.0, "C": 4.5, "D": 4.5}  # m, 6.5.7.1 (5)


def multipliers(shape, exposure, rise, half_length, offset, downwind, z):
    """K1, K2 and K3 from the equations of Figure 6-4."""
    slopes, gamma, up, down = SHAPES[shape]
    ratio = rise / half_length
    length = half_length
    if ratio > 0.5:
        ratio, length = 0.5, 2.0 * rise
    mu = down if downwind else up
    return (
        slopes[EXPOSURES.index(exposure)] * ratio,
        max(0.0, 1.0 - offset / (mu * length)),
        exp(-gamma * z / length),
    )


def _formula(v, ctx):
    warn_edition(ctx)
    rise, half = v["feature_height"], v["half_length"]
    k1, k2, k3 = multipliers(v["shape"], v["exposure"], rise, half, v["distance"], v["side"] == "downwind", v["height"])
    out = {"multiplier_1": k1, "multiplier_2": k2, "multiplier_3": k3, "slope_ratio": rise / half}
    if rise / half < 0.2 * (1.0 - 1e-9) or rise < LEAST_HEIGHT[v["exposure"]]:
        ctx.warn(
            "not_required",
            "H/L_h is below 0.2 or the feature is too low (6.5.7.1): the speed-up need not be included, K_zt = 1.",
        )
        return {**out, "topographic_factor": 1.0}
    return {**out, "topographic_factor": (1.0 + k1 * k2 * k3) ** 2}


register(
    Calculation(
        id=CALC_ID,
        name="Topographic factor K_zt for hills, ridges and escarpments (ASCE 7-02)",
        version="1.0.0",
        summary="Wind speed-up factor K_zt of ASCE 7-02 for a building on or near a two-dimensional ridge, an escarpment or a round hill, with the multipliers K_1, K_2 and K_3.",
        keywords=(
            "ASCE 7-02",
            "topographic factor",
            "Kzt",
            "wind speed-up hill",
            "escarpment",
            "ridge",
            "K1 K2 K3",
            "美标风荷载",
            "地形系数",
            "山丘山脊陡坡",
            "风速加速",
        ),
        inputs=(
            Param(
                "shape",
                "ridge (two-dimensional), escarpment (two-dimensional) or hill (axisymmetrical).",
                kind="choice",
                choices=tuple(SHAPES),
            ),
            Param("exposure", "Exposure category (mechanical/L-2003).", kind="choice", choices=EXPOSURES),
            Param(
                "feature_height",
                "Height of the hill, ridge or escarpment above the upwind terrain.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_length",
                "Distance upwind of the crest to where the ground is at half the height.",
                unit="m",
                symbol="L_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance", "Horizontal distance from the crest to the building.", unit="m", symbol="x", hard_min=0.0
            ),
            Param("side", "Building upwind or downwind of the crest.", kind="choice", choices=("upwind", "downwind")),
            Param("height", "Height above the local ground.", unit="m", symbol="z", hard_min=0.0),
        ),
        outputs=(
            Output("topographic_factor", "Topographic factor.", "1", "K_zt"),
            Output("multiplier_1", "Multiplier for the shape of the feature.", "1", "K_1"),
            Output("multiplier_2", "Multiplier for the distance from the crest.", "1", "K_2"),
            Output("multiplier_3", "Multiplier for the height above ground.", "1", "K_3"),
            Output("slope_ratio", "Steepness of the feature.", "1", "H/L_h"),
        ),
        formulas=(
            "K_zt = (1 + K_1 K_2 K_3)²",
            "K_1 = k H/L_h; k = 1.30, 1.45, 1.55 (ridge), 0.75, 0.85, 0.95 (escarpment), 0.95, 1.05, 1.15 (hill) for exposures B, C, D",
            "K_2 = 1 − x/(μ L_h) ≥ 0; μ = 1.5, downwind of an escarpment 4",
            "K_3 = exp(−γ z/L_h); γ = 3 (ridge), 2.5 (escarpment), 4 (hill)",
            "H/L_h > 0.5: K_1 with 0.5, and 2 H in place of L_h in K_2 and K_3",
        ),
        assumptions=("The wind blows along the steepest slope of the feature.",),
        limitations=(
            "Also needed (6.5.7.1): no similar features upwind within 100 H or 2 miles, the feature stands at least twice as high as the terrain within 2 miles, and the building is in the upper half of a hill or near the crest of an escarpment. Check these yourself.",
            "Valleys and complex terrain are not covered.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.7, Eq. 6-3, Figure 6-4; commentary C6.5.7",
                "Conditions for wind speed-up and the equations for the three multipliers.",
            ),
        ),
        related=(
            "mechanical/L-2006",
            "mechanical/L-2007",
            "mechanical/L-2003",
        ),
        formula=_formula,
    )
)
