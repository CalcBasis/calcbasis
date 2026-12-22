"""mechanical/L-5109 — snow overhanging the edge of a roof, EN 1991-1-3 6.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5109"
GAMMA = 3.0  # kN/m³, 6.3(2)


def _formula(v, ctx):
    s, d = v["roof_snow_load"], v["snow_depth"]
    k = min(3.0 / d, d * GAMMA)
    if v["altitude"] is not None and v["altitude"] <= 800.0:
        ctx.warn("altitude", "6.3(1) note: the clause is recommended for sites above 800 m.")
    return {"k": k, "edge_load": k * s**2 / GAMMA}


register(
    Calculation(
        id=CALC_ID,
        name="Snow overhanging a roof edge (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Line load at the roof edge from overhanging snow, se = k s²/γ with γ = 3 kN/m³ and k = 3/d but not "
            "more than dγ (d = snow depth on the roof), for the design of cantilevered roof parts (EN 1991-1-3 6.3)."
        ),
        keywords=(
            "EN 1991-1-3",
            "overhanging snow",
            "roof edge",
            "eaves",
            "欧标屋檐悬挂雪",
            "檐口雪荷载",
            "悬挑",
        ),  # fmt: skip
        inputs=(
            Param(
                "roof_snow_load", "Most onerous undrifted roof snow load s.", unit="kN/m^2", symbol="s", hard_min=0.0
            ),  # fmt: skip
            Param(
                "snow_depth",
                "Depth of the snow layer on the roof.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param("altitude", "Site altitude, for the 800 m note.", unit="m", symbol="A", required=False),
        ),
        outputs=(
            Output("edge_load", "Line load at the roof edge.", "kN/m", "s_e"),
            Output("k", "Irregular shape coefficient.", "1", "k", intermediate=True),
        ),
        formulas=("s_e = k s²/γ, γ = 3 kN/m³", "k = 3/d ≤ d γ"),
        assumptions=("The load acts at the edge of the roof in addition to the roof snow load.",),
        limitations=("The National Annex may set k and when the clause applies.",),
        sources=(
            en1991_1_3(
                "6.3, expression (6.4), Figure 6.2",
                "se = k s²/γ, γ = 3 kN/m³; recommended k = 3/d but k ≤ dγ; recommended for sites above 800 m.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5102", "mechanical/L-5113"),
        formula=_formula,
    )
)
