"""mechanical/C-3303 — Angular distortion between bridge supports (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec6

CALC_ID = "mechanical/C-3303"
SCOPE = "Follows the FHWA soils and foundations manual and GEC 6. A bridge owner may set tighter limits."
LIMITS = {"continuous": 0.004, "single_span": 0.005}


def _formula(v, ctx):
    rows, full = v["supports"], v["neighbour"] == "no_settlement"
    worst, place, shortest = 0.0, 1.0, math.inf
    for number, (a, b) in enumerate(zip(rows, rows[1:], strict=False), 1):
        span = b["position"] - a["position"]
        if span <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the positions must grow from support to support.",
                hint="Count the positions from the first abutment.",
            )
        shortest = min(shortest, span)
        difference = max(a["settlement"], b["settlement"]) if full else abs(a["settlement"] - b["settlement"])
        distortion = difference / 1000.0 / span
        if distortion > worst:
            worst, place = distortion, float(number)
    limit = LIMITS[v["bridge"]]
    result = {
        "distortion": worst,
        "limit": limit,
        "utilization": worst / limit,
        "worst_span": place,
        "allowed_difference_shortest_span": 1000.0 * limit * shortest,
    }
    if worst > limit * (1.0 + 1e-9):
        ctx.warn(
            "distortion_too_large",
            "The angular distortion is above the limit. Improve the ground, change the foundation, or design the bridge for the movement.",
        )
    if v["horizontal_movement"] is not None:
        result["horizontal_utilization"] = v["horizontal_movement"] / 38.0
        if v["horizontal_movement"] > 38.0 * (1.0 + 1e-9):
            ctx.warn(
                "horizontal_movement_too_large",
                "The sideways movement is above 38 mm (1.5 in). Records call more than 50 mm intolerable.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Angular distortion between bridge supports (FHWA)",
        version="1.0.0",
        summary="Check of the settlement of bridge piers and abutments against the angular distortion and the sideways movement that bridges stand, from the FHWA manual.",
        keywords=(
            "angular distortion",
            "differential settlement",
            "bridge settlement",
            "tolerable movement",
            "abutment movement",
            "pier settlement",
            "FHWA",
            "角变形",
            "差异沉降",
            "桥梁沉降",
            "桥墩",
            "桥台",
            "容许位移",
        ),
        inputs=(
            Param(
                "supports",
                "Abutments and piers in order along the bridge.",
                kind="table",
                min_rows=2,
                max_rows=40,
                fields=(
                    Param(
                        "position", "Position of the support along the bridge.", unit="m", symbol="x_i", hard_min=0.0
                    ),
                    Param(
                        "settlement",
                        "Settlement of the support that the finished bridge feels.",
                        unit="mm",
                        symbol="s_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "bridge",
                "Spans that are continuous over the piers, or single spans.",
                kind="choice",
                choices=("continuous", "single_span"),
            ),
            Param(
                "neighbour",
                "How the difference between two supports is taken: no_settlement counts the full settlement of the worse one, calculated the difference of the two values.",
                kind="choice",
                choices=("no_settlement", "calculated"),
                default="no_settlement",
                default_reason="the manual takes the neighbour as unmoved, because settlements vary",
            ),
            Param(
                "horizontal_movement",
                "Sideways movement of an abutment or pier.",
                unit="mm",
                symbol="δ_h",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("distortion", "Largest angular distortion.", "1", "θ"),
            Output("limit", "Limit of the angular distortion.", "1", "θ_a"),
            Output("utilization", "Distortion over the limit.", "1", "η"),
            Output("worst_span", "Number of the worst span, from the first support.", "1", "k_w"),
            Output(
                "allowed_difference_shortest_span",
                "Difference in settlement that the shortest span stands.",
                "mm",
                "Δ_a",
            ),
            Output("horizontal_utilization", "Sideways movement over 38 mm.", "1", "η_h"),
        ),
        formulas=(
            "Δ_j = max(s_j, s_(j+1)), or |s_j − s_(j+1)| when calculated",
            "θ = max(Δ_j/(x_(j+1) − x_j))",
            "θ_a = 0.004 for continuous spans, 0.005 for single spans",
            "η = θ/θ_a, Δ_a = θ_a·min(x_(j+1) − x_j)",
            "η_h = δ_h/38 mm",
        ),
        assumptions=("Only settlement after the deck is connected counts. What comes before can be levelled out.",),
        limitations=(
            SCOPE,
            "The limits come from records of bridges that stood the movement. Joints, ride quality and clearance can need less.",
            "Stresses in the deck from the movement are not worked out.",
        ),
        sources=(
            fhwa_soils("8.9", "Limits 0.004 and 0.005, sideways limit, construction points and example spans."),
            gec6("5.3.1", "The same limits, with the study of bridge records behind them."),
        ),
        related=(
            "mechanical/C-3301",
            "mechanical/C-3304",
            "mechanical/C-3103",
        ),
        formula=_formula,
    )
)
