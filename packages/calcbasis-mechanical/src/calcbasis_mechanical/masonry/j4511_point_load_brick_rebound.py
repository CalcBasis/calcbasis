"""mechanical/J-4511 — mortar strength from point loads and brick strength from the rebound hammer (GB/T 50315)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, mean_of_points, missing

CALC_ID = "mechanical/J-4511"


def _piece(row, ctx) -> float:
    if not (5.0 <= row["thickness"] <= 12.0 and 15.0 <= row["radius"] <= 25.0):
        ctx.warn(
            "piece_size",
            "A piece is not 5 to 12 mm thick or its radius not 15 to 25 mm, as the standard asks (13.3.1).",
        )
    size = 1.0 / (0.05 * row["radius"] + 1.0)
    thin = 1.0 / (0.03 * row["thickness"] * (0.10 * row["thickness"] + 1.0) + 0.40)
    return max(33.30 * size * thin * row["force"] - 1.10, 0.0) ** 1.09


def _formula(v, ctx):
    mortar = v["method"] == "point_load"
    table = "pieces" if mortar else "bricks"
    if not v[table]:
        raise missing(CALC_ID, f"method {v['method']} needs the table {table}.", f"Give {table}.")
    if mortar:
        strengths = [_piece(row, ctx) for row in v["pieces"]]
    elif v["method"] == "solid_brick":
        strengths = [max(0.02 * row["rebound"] ** 2 - 0.45 * row["rebound"] + 1.25, 0.0) for row in v["bricks"]]
    else:
        strengths = [0.0017 * row["rebound"] ** 2.48 for row in v["bricks"]]
    out = mean_of_points(ctx, strengths)
    low, high = (2.0, 15.0) if mortar else (6.0, 30.0)
    if not low <= out["zone_strength"] <= high:
        ctx.warn("outside_range", f"The method covers {low:g} to {high:g} MPa. Do not report a number outside it.")
    if out["points"] < (5 if mortar else 10):
        ctx.warn("few_points", "The standard asks for 5 mortar pieces, or 10 bricks, in a zone.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mortar strength from point loads and brick strength from the rebound hammer (GB/T 50315)",
        version="1.0.0",
        summary="Strength of mortar pieces broken between two points, or of the bricks in a wall from the rebound of a hammer, with the mean of the test zone.",
        keywords=(
            "point load test",
            "brick rebound hammer",
            "brick strength on site",
            "mortar strength on site",
            "点荷法",
            "点荷载值",
            "烧结砖回弹法",
            "砖抗压强度换算",
            "砂浆强度推定",
            "现场检测",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "method",
                "point_load: mortar pieces broken between two points. solid_brick or perforated_brick: rebound hammer on fired bricks.",
                kind="choice",
                choices=("point_load", "solid_brick", "perforated_brick"),
            ),
            Param(
                "pieces",
                "Mortar pieces of one zone, for point_load.",
                kind="table",
                fields=(
                    Param("force", "Load at failure.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "radius",
                        "Shortest distance from the point of the load to the edge of the crack.",
                        unit="mm",
                        symbol="r",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "thickness",
                        "Thickness of the piece.",
                        unit="mm",
                        symbol="t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "bricks",
                "Bricks of one zone, for the hammer. The standard asks for 10.",
                kind="table",
                fields=(
                    Param(
                        "rebound",
                        "Mean rebound of the 5 blows on the brick.",
                        symbol="R",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean strength of the zone.", "MPa", "f_z"),
            Output("lowest", "Lowest strength.", "MPa", "f_min"),
            Output("highest", "Highest strength.", "MPa", "f_max"),
            Output("points", "Number of pieces or bricks.", "1", "n_1"),
        ),
        formulas=(
            "mortar: f_2 = (33.30·ξ_4·ξ_5·N - 1.10)^1.09",
            "ξ_4 = 1/(0.05·r + 1), ξ_5 = 1/(0.03·t·(0.10·t + 1) + 0.40)",
            "solid brick: f_1 = 0.02·R² - 0.45·R + 1.25; perforated: f_1 = 0.0017·R^2.48",
        ),
        assumptions=(
            "Hammer for bricks with a direct scale, held level against the long face of the brick, 5 blows on each brick.",
            "Mortar pieces in the state of moisture of the wall.",
        ),
        limitations=(
            "Follows GB/T 50315-2011. Look for a later edition before you report a result.",
            "Not for bricks with a weathered or frost-damaged face, and not for walls after fire, heat or chemical attack.",
            "For the strength of a whole part of the building put the zones together with mechanical/J-4512.",
        ),
        sources=(
            gb50315("13.3.1, 13.4.1, 13.4.2", "Equations 13.4.1-1 to 13.4.1-3 for the point load."),
            gb50315("14.1.2, 14.4.1 to 14.4.4", "Equations 14.4.2-1 and 14.4.2-2 for the rebound of fired bricks."),
        ),
        related=(
            "mechanical/J-4509",
            "mechanical/J-4510",
            "mechanical/J-4512",
            "mechanical/J-1001",
        ),
        formula=_formula,
    )
)
