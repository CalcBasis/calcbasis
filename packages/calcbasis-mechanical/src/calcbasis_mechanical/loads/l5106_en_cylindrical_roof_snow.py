"""mechanical/L-5106 — snow shape coefficient for cylindrical roofs, EN 1991-1-3 5.3.5."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5106"


def _formula(v, ctx):
    h, b = v["rise"], v["span"]
    m3 = min(0.2 + 10.0 * h / b, v["mu3_max"])
    if 0.2 + 10.0 * h / b > v["mu3_max"]:
        ctx.warn("capped", f"μ3 capped at the upper value {v['mu3_max']:g}.")
    # circular arc through the springings and the crown: radius and the chord where the slope is ≤ 60°
    r = (b * b / 4.0 + h * h) / (2.0 * h)
    half_angle = 2.0 * math.atan(2.0 * h / b)  # above 90° when the arc is more than a half circle
    edge_slope = math.degrees(half_angle)
    ls = 2.0 * r * math.sin(math.radians(min(60.0, edge_slope)))
    if edge_slope > 60.0:
        ctx.warn(
            "steep_edges",
            f"The roof is steeper than 60° outside the width of {ls:.4g} m, up to {edge_slope:.3g}° at the springings. There "
            "μ3 = 0; the values given are for the part inside.",
        )
    return {"mu3": m3, "mu3_half": 0.5 * m3, "undrifted": 0.8, "drift_length": ls, "edge_slope": edge_slope}


register(
    Calculation(
        id=CALC_ID,
        name="Snow shape coefficient, cylindrical roofs (EN 1991-1-3)",
        version="1.0.1",
        summary=(
            "Cylindrical roof coefficient μ3 = 0.2 + 10h/b, at most 2.0 (recommended), for the drifted case (ii) "
            "of Figure 5.6 (0.5μ3 and μ3 over quarters of ls), the undrifted 0.8, and ls, the width of roof "
            "flatter than 60° on a circular arc (μ3 = 0 where the slope exceeds 60°)."
        ),
        keywords=(
            "EN 1991-1-3",
            "cylindrical roof",
            "barrel vault",
            "mu3",
            "欧标圆筒形屋面积雪",
            "拱形屋面",
            "形状系数",
        ),  # fmt: skip
        inputs=(
            Param("rise", "Rise of the roof.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param("span", "Span of the roof.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mu3_max",
                "Upper value of μ3.",
                unit="1",
                symbol="μ_3,max",
                default=2.0,
                default_reason="5.3.5(1) note 1: recommended upper value 2.0.",
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("mu3", "Drifted coefficient μ3 on the leeward side, within l_s. Outside l_s it is 0.", "1", "μ_3"),
            Output("mu3_half", "Coefficient on the windward side, within l_s.", "1", "0.5 μ_3"),
            Output("undrifted", "Undrifted coefficient, case (i).", "1", "μ_1"),
            Output("drift_length", "Width ls of the roof with slope ≤ 60°.", "m", "l_s"),
            Output("edge_slope", "Slope at the springings (circular arc).", "deg", "β_e", intermediate=True),
        ),
        formulas=(
            "μ_3 = 0.2 + 10 h/b ≤ μ_3,max (β ≤ 60°); μ_3 = 0 (β > 60°)",
            "R = (b²/4 + h²)/(2h); β_e = 2 atan(2h/b); l_s = 2R sin(min(60°, β_e))",
        ),  # fmt: skip
        assumptions=("Circular arc for ls; other profiles need their own ls.",),
        limitations=("Snow fences on cylindrical roofs are left to the National Annex.",),
        sources=(
            en1991_1_3(
                "5.3.5, expressions (5.4), (5.5), Figures 5.5 and 5.6",
                "μ3 = 0 for β > 60°, μ3 = 0.2 + 10h/b for β ≤ 60°, recommended upper value 2.0; case (i) "
                "0.8, case (ii) 0.5μ3 and μ3 over ls/4 segments.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5104",),
        formula=_formula,
    )
)
