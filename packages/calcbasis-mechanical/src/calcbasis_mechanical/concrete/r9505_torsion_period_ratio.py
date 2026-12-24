"""mechanical/R-9505 — Torsion of a tall concrete building: period ratio and displacement ratio (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9505"


def _formula(v, ctx):
    usual = v["height_class"] == "a"
    limit = 0.90 if usual else 0.85
    ratio = v["torsion_period"] / v["sway_period"]
    result = {
        "period_ratio": ratio,
        "period_limit": limit,
        "utilization": 100.0 * ratio / limit,
        "largest_torsion_period": limit * v["sway_period"],
    }
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn(
            "twists_first",
            "The building is too soft in torsion. Put walls or stiff frames along the outer edges, or soften the core.",
        )
    edges = (v["edge_one"], v["edge_two"])
    if (edges[0] is None) != (edges[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the displacement of both edges.",
            hint="The average is taken from the two edges of the storey.",
        )
    if edges[0] is not None:
        if max(edges) <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: one edge must move.",
                hint="Enter the displacements under the static earthquake forces.",
            )
        mean = sum(edges) / 2.0
        shift = max(edges) / mean
        most = 1.5 if usual else 1.4
        if v["small_drift"] == "yes":
            most = 1.6
        result.update({"displacement_ratio": shift, "ratio_limit": most, "ratio_utilization": 100.0 * shift / most})
        if v["width"] is not None:
            result["rotation"] = (max(edges) - min(edges)) / v["width"]
        if shift > most * (1.0 + 1e-9):
            ctx.warn("twist_too_large", "The storey twists more than JGJ 3 allows.")
        elif shift > 1.2 * (1.0 + 1e-9):
            ctx.warn(
                "irregular",
                "The ratio is above 1.2: the plan is irregular in torsion, and the earthquake must act in both directions.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of a tall concrete building: period ratio and displacement ratio (JGJ 3)",
        version="1.0.0",
        summary="First period of twisting against the first period of swaying, and the larger edge displacement of a storey against the average, with the limits of JGJ 3, 3.4.5.",
        keywords=(
            "torsional period ratio",
            "torsional irregularity",
            "displacement ratio",
            "tall building",
            "JGJ 3",
            "扭转周期比",
            "扭转不规则",
            "位移比",
            "偶然偏心",
        ),
        inputs=(
            positive("torsion_period", "First period in which the building mainly twists.", "s", "T_t"),
            positive("sway_period", "First period in which the building mainly sways.", "s", "T_1"),
            Param(
                "height_class",
                "Height class of JGJ 3: a for usual heights, b for taller, mixed and complex buildings.",
                kind="choice",
                choices=("a", "b"),
                default="a",
                default_reason="usual heights",
            ),
            not_negative(
                "edge_one",
                "Displacement or storey drift at one edge of the storey, under the static earthquake forces with accidental eccentricity.",
                "mm",
                "δ_1",
                False,
            ),
            not_negative("edge_two", "The same at the other edge.", "mm", "δ_2", False),
            positive("width", "Distance between the two edges, across the direction of the force.", "m", "B", False),
            Param(
                "small_drift",
                "Is the largest storey drift at most 40 % of its limit (mechanical/R-9501)? Then the ratio may go up to 1.6.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the stricter limit",
            ),
        ),
        outputs=(
            Output("period_ratio", "Period of twisting over period of swaying.", "1", "r_T"),
            Output("period_limit", "Largest ratio.", "1", "r_l"),
            Output("utilization", "Period ratio against its limit.", "percent", "η"),
            Output("largest_torsion_period", "Longest period of twisting that is allowed.", "s", "T_tm"),
            Output("displacement_ratio", "Larger edge displacement over the average.", "1", "μ"),
            Output("ratio_limit", "Largest value of it.", "1", "μ_l"),
            Output("ratio_utilization", "This ratio against its limit.", "percent", "η_μ"),
            Output("rotation", "Rotation of the floor.", "mm/m", "φ"),
        ),
        formulas=(
            "r_T = T_t/T_1 ≤ r_l, r_l = 0.90 in class a, 0.85 in class b",
            "μ = max(δ_1, δ_2)/δ_a, δ_a = (δ_1 + δ_2)/2",
            "μ should be at most 1.2, and must be at most μ_l = 1.5 in class a, 1.4 in class b",
            "μ_l = 1.6 if the drift is at most 40 % of its limit",
            "φ = |δ_1 − δ_2|/B",
        ),
        assumptions=("The floor is stiff in its plane, so the average is the mean of the two edges.",),
        limitations=(
            SCOPE_WALL,
            "Whether a period belongs to twisting or swaying shows in the mode shape. Look for the first mode in which rotation is the larger part.",
            "A long ledge, a large hole or a step in the plan are other irregularities (3.4.3, 3.4.6).",
            "A soft floor needs an analysis with its real stiffness.",
        ),
        sources=(jgj3("3.4.5", "Limits of the period ratio and of the displacement ratio."),),
        related=(
            "mechanical/R-9501",
            "mechanical/L-8105",
            "mechanical/R-5308",
            "mechanical/L-6204",
        ),
        formula=_formula,
    )
)
