"""mechanical/L-3003 — orography factor c_o(z), EN 1991-1-4 Annex A.3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length, need

CALC_ID = "mechanical/L-3003"


def crest_a(r: float) -> float:
    """Expressions (A.5) and (A.12), r = z/Le."""
    return 0.1552 * r**4 - 0.8575 * r**3 + 1.8133 * r**2 - 1.9115 * r + 1.0124


def location_factor(feature: str, x: float, z: float, lu: float, ld: float | None, le: float) -> float:
    """Orographic location factor s, expressions (A.4) to (A.13)."""
    r = z / le
    if r > 2.0:
        return 0.0
    if x <= 0.0:
        if x / lu < -1.5:
            return 0.0
        return crest_a(r) * math.exp((0.3542 * r**2 - 1.0577 * r + 2.6456) * x / lu)
    if feature == "hill":
        if x / ld > 2.0:
            return 0.0
        return crest_a(r) * math.exp((-0.3056 * r**2 + 1.0212 * r - 1.7637) * x / ld)
    u = x / le
    if u > 3.5:
        return 0.0
    w = math.log10(max(r, 0.1))
    a = -1.3420 * w**3 - 0.8222 * w**2 + 0.4609 * w - 0.0791
    b = -1.0196 * w**3 - 0.8910 * w**2 + 0.5343 * w - 0.1156
    c = 0.8030 * w**3 + 0.4236 * w**2 - 0.5738 * w + 0.1606
    if u >= 0.1:
        t = math.log10(u)
        return a * t**2 + b * t + c
    return crest_a(r) + (a - b + c - crest_a(r)) * u / 0.1


def _formula(v, ctx):
    feature, h, lu, ld = v["feature"], v["feature_height"], v["upwind_length"], v["downwind_length"]
    x, z = v["distance_from_crest"], v["height"]
    phi = h / lu
    if feature == "hill" and x > 0.0:
        need(v, CALC_ID, ("downwind_length",), "a site downwind of the crest of a hill or ridge")
    le = lu if phi < 0.3 else h / 0.3
    s = location_factor(feature, x, z, lu, ld, le)
    if phi < 0.05:
        co = 1.0
        ctx.warn("shallow", f"The upwind slope is {phi:.3g}, below 0.05: c_o = 1 (A.1).")
    else:
        co = 1.0 + (2.0 * s * phi if phi < 0.3 else 0.6 * s)
        upwind = x <= 0.0 and phi <= 0.3 and -x <= lu / 2.0
        if feature == "hill":
            down = x >= 0.0 and x < (1.6 * h if phi >= 0.3 or ld is None else ld / 2.0)
        else:
            down = x >= 0.0 and x < (5.0 * h if phi >= 0.3 else 1.5 * le)
        if not (upwind or down):
            ctx.warn(
                "outside_application",
                "The site is outside the situations listed in A.3(3); taking orography into account is optional here.",
            )
    return {"orography_factor": co, "location_factor": s, "upwind_slope": phi, "effective_length": le}


register(
    Calculation(
        id=CALC_ID,
        name="Orography factor c_o(z) for hills and escarpments (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Orography factor c_o(z) of EN 1991-1-4 Annex A.3 for isolated hills, ridges, cliffs and escarpments: "
            "the location factor s from the empirical expressions behind Figures A.2 and A.3, then "
            "c_o = 1 + 2sΦ for slopes from 0.05 to 0.3 and 1 + 0.6s for steeper ones."
        ),
        keywords=(
            "EN 1991-1-4",
            "orography factor",
            "co(z)",
            "topography",
            "hill",
            "ridge",
            "escarpment",
            "cliff",
            "欧标地形系数",
            "山丘山脊",
            "悬崖陡坡",
        ),  # fmt: skip
        inputs=(
            Param(
                "feature",
                "hill (hills and ridges) or cliff (cliffs and escarpments).",
                kind="choice",
                choices=("hill", "cliff"),
            ),  # fmt: skip
            length("feature_height", "Effective height of the feature.", "H"),
            length("upwind_length", "Actual length of the upwind slope in the wind direction.", "L_u"),
            length(
                "downwind_length",
                "Actual length of the downwind slope (hills and ridges, for sites past the crest).",
                "L_d",
                required=False,
            ),  # fmt: skip
            Param(
                "distance_from_crest",
                "Horizontal distance from the top of the crest, negative upwind.",
                unit="m",
                symbol="x",
            ),  # fmt: skip
            length("height", "Height above the ground level of the site.", "z", zero=True),
        ),
        outputs=(
            Output("orography_factor", "Orography factor at height z.", "1", "c_o"),
            Output("location_factor", "Orographic location factor.", "1", "s"),
            Output("upwind_slope", "Upwind slope H/Lu.", "1", "Φ"),
            Output("effective_length", "Effective length of the upwind slope.", "m", "L_e", intermediate=True),
        ),
        formulas=(
            "Φ = H/L_u; L_e = L_u for Φ < 0.3, H/0.3 otherwise",
            "c_o = 1 for Φ < 0.05; 1 + 2 s Φ for 0.05 ≤ Φ < 0.3; 1 + 0.6 s for Φ ≥ 0.3",
            "s = A exp(B x/L_u) upwind, s = A exp(B x/L_d) downwind of hills",
        ),
        assumptions=(
            "The feature is isolated; the wind blows straight across it.",
            "Within 0.1 Le downwind of a cliff crest s is interpolated between the crest value at the actual "
            "height and the value at x = 0.1 Le.",
        ),
        limitations=(
            "Not for undulating or mountainous regions, and not for funnelling in valleys (A.3(4)).",
            "The code asks for orography only within the distances of A.3(3); a warning marks sites beyond them.",
        ),
        sources=(
            en1991_1_4(
                "Annex A.3, expressions (A.1) to (A.13), Table A.2",
                "Location factor s from the empirical expressions for upwind slopes, cliffs and hills; s = 0 beyond "
                "the stated ranges.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3004", "mechanical/L-3005", "mechanical/L-3002"),
        formula=_formula,
    )
)
