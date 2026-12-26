"""mechanical/Y-5508 — cut length and start of bends of a bent tube."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_GEOMETRY, scope_error

CALC_ID = "mechanical/Y-5508"


def _formula(v, ctx):
    legs, bends = [r["leg_length"] for r in v["legs"]], v["bends"]
    if len(bends) != len(legs) - 1:
        raise scope_error(
            CALC_ID, f"{len(legs)} legs need {len(legs) - 1} bends, not {len(bends)}.", "Complete the tables."
        )
    ends, arcs = [0.0], []
    for row in bends:
        theta = math.radians(row["bend_angle"])
        ends.append(row["centre_radius"] * math.tan(0.5 * theta))
        arcs.append(row["centre_radius"] * theta)
    ends.append(0.0)
    straight = [leg - ends[i] - ends[i + 1] for i, leg in enumerate(legs)]
    shortest = min(straight)
    if shortest < -1e-9 * max(legs):
        raise scope_error(
            CALC_ID,
            f"leg {straight.index(shortest) + 1} is shorter than its bends.",
            "Check lengths, radii and angles.",
        )
    if v["clamp_length"] is not None and shortest < v["clamp_length"] * (1.0 - 1e-9):
        ctx.warn("clamp_too_short", "A straight part is shorter than the clamp of the bender needs.")
    cut = [a * (1.0 - v["stretch"] / 100.0) for a in arcs]
    return {
        "cut_length": sum(straight) + sum(cut),
        "sum_arcs": sum(arcs),
        "sum_straights": sum(straight),
        "first_start": straight[0],
        "last_start": sum(straight[:-1]) + sum(cut[:-1]),
        "shortest_straight": max(shortest, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cut length and start of bends of a bent tube",
        version="1.0.0",
        summary="Length to cut for a tube with one or more bends from the distances between its corners, with the places where the first and the last bend start and the shortest straight.",
        keywords=(
            "tube cut length",
            "developed length",
            "start of bend",
            "bend setback",
            "弯管下料",
            "展开长度",
            "起弯点",
            "弯管展开",
        ),
        inputs=(
            Param(
                "legs",
                "Distances in order: from the end to the first corner, between corners, from the last corner to the end.",
                kind="table",
                fields=(
                    Param(
                        "leg_length",
                        "Length along the centre line to the point where the centre lines cross.",
                        unit="mm",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=51,
            ),
            Param(
                "bends",
                "Bends in the same order, one fewer than the legs.",
                kind="table",
                fields=(
                    Param(
                        "bend_angle",
                        "Angle through which the tube is bent (0° is straight).",
                        unit="deg",
                        symbol="θ_i",
                        hard_max=179.0,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "centre_radius",
                        "Radius of the centre line.",
                        unit="mm",
                        symbol="R_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "stretch",
                "Growth of the tube in the bends, as a share of the arc.",
                unit="percent",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="not measured",
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "clamp_length",
                "Straight that the bender must hold between two bends or at an end.",
                unit="mm",
                symbol="l_c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("cut_length", "Length to cut.", "mm", "L"),
            Output("sum_arcs", "Sum of the arcs along the centre line.", "mm", "S_a"),
            Output("sum_straights", "Sum of the straight parts.", "mm", "S_s"),
            Output("first_start", "Distance from the end to the start of the first bend.", "mm", "x_1"),
            Output(
                "last_start",
                "Distance from the same end to the start of the last bend, on the straight tube.",
                "mm",
                "x_n",
            ),
            Output("shortest_straight", "Shortest straight part.", "mm", "s_min"),
        ),
        formulas=(
            "L = Σ s_i + Σ R_i·θ_i·(1 − s)",
            "s_i = A_i − T_(i−1) − T_i, T_i = R_i·tan(θ_i/2)",
        ),
        assumptions=(
            "The length is measured along the centre line.",
            "The bends may lie in different planes: turning the tube between them does not change the length.",
        ),
        limitations=(
            "The growth depends on tube and tooling: bend a marked test piece and enter it.",
            "Allowance for trimming the ends and for the grip of the bender is not included.",
        ),
        sources=(TUBE_GEOMETRY,),
        related=(
            "mechanical/Y-5505",
            "mechanical/Y-5506",
            "mechanical/Y-5105",
        ),
        formula=_formula,
    )
)
