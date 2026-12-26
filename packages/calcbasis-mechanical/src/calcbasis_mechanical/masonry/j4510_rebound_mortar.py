"""mechanical/J-4510 — mortar strength from the rebound hammer (GB/T 50315)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, mean_of_points

CALC_ID = "mechanical/J-4510"


def _strength(rebound: float, depth: float) -> float:
    if depth <= 1.0:
        return 13.97e-5 * rebound**3.57
    if depth < 3.0:
        return 4.85e-4 * rebound**3.04
    return 6.34e-5 * rebound**3.60


def _formula(v, ctx):
    out = mean_of_points(ctx, [_strength(row["rebound"], row["carbonation"]) for row in v["positions"]])
    if not 2.0 <= out["zone_strength"] <= 15.0:
        ctx.warn(
            "outside_range",
            "Below 2 MPa or above 15 MPa. The standard says to report only that, without a number (15.0.6).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mortar strength from the rebound hammer (GB/T 50315)",
        version="1.0.0",
        summary="Strength of the mortar in the joints of a brick wall from the mean rebound number and the depth of carbonation at each test position, and the mean of the zone.",
        keywords=(
            "mortar rebound hammer",
            "pendulum hammer",
            "carbonation depth",
            "mortar strength on site",
            "砂浆回弹",
            "回弹仪",
            "碳化深度",
            "砌筑砂浆强度",
            "现场检测",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "positions",
                "Test positions of one zone, one row each.",
                kind="table",
                fields=(
                    Param(
                        "rebound",
                        "Mean rebound number: 12 readings less the largest and the smallest.",
                        symbol="R",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("carbonation", "Mean depth of carbonation.", unit="mm", symbol="d", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean strength of the mortar in the zone.", "MPa", "f_2"),
            Output("lowest", "Lowest strength of a position.", "MPa", "f_min"),
            Output("highest", "Highest strength of a position.", "MPa", "f_max"),
            Output("points", "Number of positions.", "1", "n_1"),
        ),
        formulas=(
            "f = 13.97e-5·R^3.57 for d ≤ 1.0 mm",
            "f = 4.85e-4·R^3.04 for 1.0 < d < 3.0 mm",
            "f = 6.34e-5·R^3.60 for d ≥ 3.0 mm",
            "f_2 = Σf/n_1",
        ),
        assumptions=(
            "Hammer for mortar with the test of the standard: third blow of each position counts, 12 blows, no angle.",
            "Round the rebound number to 0.1 and the depth to 0.5 mm before (12.4.1, 12.4.2).",
        ),
        limitations=(
            "GB/T 50315-2011 is in force. Read the requirements for the number and the place of the tests there.",
            "Table 3.4.3 of the standard names this method mainly for the evenness of the mortar. Check its level with a second method.",
            "Not for mortar after fire, heat, long wetting or chemical attack, and only for fired bricks.",
            "The steps between the three equations are part of the standard: at d = 1 mm and 3 mm the result jumps.",
        ),
        sources=(gb50315("12.4.1 to 12.4.4, 15.0.6", "Equations 12.4.3-1 to 12.4.3-3 and the range of the method."),),
        related=(
            "mechanical/J-4512",
            "mechanical/J-4506",
            "mechanical/J-4502",
        ),
        formula=_formula,
    )
)
