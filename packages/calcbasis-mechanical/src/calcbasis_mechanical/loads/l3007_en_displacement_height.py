"""mechanical/L-3007 — neighbouring structures and displacement height, EN 1991-1-4 Annex A.4 and A.5."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length, need

CALC_ID = "mechanical/L-3007"


def displacement(have: float, x: float, h: float) -> float:
    """Expression (A.15)."""
    if x >= 6.0 * have:
        return 0.0
    return min(0.8 * have if x <= 2.0 * have else 1.2 * have - 0.2 * x, 0.6 * h)


def neighbour_height(high: float, large: float, low: float, x: float) -> tuple[float, float]:
    """Expression (A.14): (z_n, r)."""
    r = high if high <= 2.0 * large else 2.0 * large
    if low > high / 2.0 or x >= 2.0 * r:
        return low, r
    if x <= r:
        return r / 2.0, r
    return 0.5 * (r - (1.0 - 2.0 * low / r) * (x - r)), r


def _formula(v, ctx):
    h, x = v["height"], v["distance"]
    if v["effect"] == "displacement_height":
        have = v["average_height"]
        hdis = displacement(have, x, h)
        return {"displacement_height": hdis, "reference_height": h - hdis}
    need(v, CALC_ID, ("tall_height", "tall_width"), "the effect of a tall neighbour")
    high = v["tall_height"]
    zn, r = neighbour_height(high, v["tall_width"], h, x)
    if high <= 2.0 * v["average_height"]:
        ctx.warn(
            "not_tall",
            "The neighbour is not more than twice the average height of the surrounding structures; A.4 does not "
            "ask for an increase.",
        )
    if zn < h:
        ctx.warn("below_own_height", "z_n is below the height of the structure itself; use at least its own height.")
    return {"reference_height": zn, "influence_radius": r}


register(
    Calculation(
        id=CALC_ID,
        name="Displacement height and tall neighbours (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Reference height for the peak velocity pressure when the surroundings matter: the displacement height "
            "h_dis of closely spaced buildings in terrain category IV (A.5), or the raised height z_n for a low "
            "structure near a building more than twice as tall as its surroundings (A.4)."
        ),
        keywords=(
            "EN 1991-1-4",
            "displacement height",
            "hdis",
            "neighbouring structures",
            "high-rise neighbour",
            "位移高度",
            "邻近高层建筑",
            "密集建筑",
        ),  # fmt: skip
        inputs=(
            Param(
                "effect",
                "displacement_height (dense low buildings upwind, A.5) or tall_neighbour (A.4).",
                kind="choice",
                choices=("displacement_height", "tall_neighbour"),
            ),  # fmt: skip
            length("height", "Height of the structure being designed (h, or h_low beside a tall building).", "h"),
            length("distance", "Distance to the upwind obstruction or to the tall building.", "x", zero=True),
            Param(
                "average_height",
                "Average height of the surrounding structures.",
                unit="m",
                symbol="h_ave",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=15.0,
                default_reason="A.5(1): 15 m for terrain category IV without better information.",
            ),  # fmt: skip
            length("tall_height", "Height of the tall neighbour.", "h_high", required=False),
            length("tall_width", "Larger plan dimension of the tall neighbour.", "d_large", required=False),
        ),
        outputs=(
            Output("reference_height", "Height at which to take the peak velocity pressure.", "m", "z_e"),
            Output("displacement_height", "Displacement height.", "m", "h_dis"),
            Output("influence_radius", "Radius of influence of the tall building.", "m", "r"),
        ),
        formulas=(
            "h_dis = min(0.8 h_ave, 0.6 h) for x ≤ 2 h_ave; min(1.2 h_ave − 0.2 x, 0.6 h) to 6 h_ave; then 0",
            "z_n = r/2 for x ≤ r; ½[r − (1 − 2 h/r)(x − r)] to 2r; then h",
            "r = h_high, not more than 2 d_large",
        ),
        assumptions=("With a displacement height the velocity profile is lifted by h_dis: z_e = h − h_dis.",),
        limitations=(
            "The rules depend on the wind direction: repeat for each 30° sector.",
            "A.5 is meant for terrain category IV; A.4 is a first approximation.",
        ),
        sources=(
            en1991_1_4(
                "Annex A.4, expression (A.14), and A.5, expression (A.15)",
                "z_n beside a building more than twice as high as h_ave, disregarded when h_low exceeds half of "
                "h_high; displacement height h_dis by upwind spacing.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3005", "mechanical/L-3002", "mechanical/L-3009"),
        formula=_formula,
    )
)
