"""mechanical/C-3002 — Depth of the settlement calculation (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._gb import SCOPE, gb50007, positive
from ._ground import corner, integral, step

CALC_ID = "mechanical/C-3002"


def _formula(v, ctx):
    b, length = min(v["width"], v["length"]), max(v["width"], v["length"])
    height = step(b)

    def area(top, bottom):
        return integral(lambda z: 4.0 * corner(b / 2.0, length / 2.0, z), top, bottom, b / 2.0)

    low, high = height, 200.0 * b + height
    for _ in range(60):
        mid = (low + high) / 2.0
        if area(mid - height, mid) > 0.025 * area(0.0, mid):
            low = mid
        else:
            high = mid
    short = b * (2.5 - 0.4 * math.log(b))
    if not 1.0 <= b <= 30.0:
        ctx.warn("width_outside_rule", "The short formula holds for widths from 1 to 30 m. Use tested_depth.")
    share = 100.0 * area(max(short - height, 0.0), short) / area(0.0, short) if short > 0.0 else 100.0
    return {
        "simple_depth": max(short, 0.0),
        "tested_depth": high,
        "slice_height": height,
        "simple_depth_ratio": max(short, 0.0) / b,
        "share_at_simple_depth": share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Depth of the settlement calculation (GB 50007)",
        version="1.0.0",
        summary="How deep the soil layers have to reach in a settlement calculation: the short formula of GB 50007-2011, 5.3.8, and the depth at which the test of 5.3.7 is met in uniform soil.",
        keywords=(
            "settlement depth",
            "compression depth",
            "influence depth",
            "沉降计算深度",
            "变形计算深度",
            "压缩层厚度",
            "变形比法",
            "GB 50007",
        ),
        inputs=(
            positive("width", "Side of the base.", "m", "b"),
            positive("length", "Other side of the base. For a strip take at least 10 times the width.", "m", "l"),
        ),
        outputs=(
            Output(
                "simple_depth",
                "Depth from the short formula, for the centre of a footing without neighbours.",
                "m",
                "z_n",
            ),
            Output(
                "tested_depth",
                "Depth at which the lowest slice gives 2.5 % of the settlement in uniform soil.",
                "m",
                "z_t",
            ),
            Output("slice_height", "Height of the lowest slice.", "m", "Δz"),
            Output("simple_depth_ratio", "Short formula over the width.", "1", "z_n/b"),
            Output(
                "share_at_simple_depth", "Share of the lowest slice at simple_depth in uniform soil.", "percent", "δ_n"
            ),
        ),
        formulas=(
            "z_n = b·(2.5 − 0.4·ln b), b in m, 1 to 30 m",
            "Δz = 0.3, 0.6, 0.8 or 1.0 m for b ≤ 2, 4, 8 or > 8 m",
            "A(z) = ∫ α dz from 0 to z below the centre",
            "z_t: A(z_t) − A(z_t − Δz) = 0.025·A(z_t)",
            "δ_n = [A(z_n) − A(z_n − Δz)]/A(z_n)",
        ),
        assumptions=(
            "tested_depth: the soil has the same modulus at all depths.",
            "b is the shorter side.",
        ),
        limitations=(
            SCOPE,
            "Stop at rock, at thick hard clay with a void ratio below 0.5 and a modulus above 50 MPa, or at thick dense gravel above 80 MPa.",
            "When softer soil follows below the depth, go on.",
            "With neighbouring loads only the test of 5.3.7 counts, see mechanical/C-3003.",
        ),
        sources=(gb50007("5.3.7 and 5.3.8, Table 5.3.7", "Depth of the calculation."),),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3003",
        ),
        formula=_formula,
    )
)
