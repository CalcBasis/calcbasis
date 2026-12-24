"""mechanical/R-9501 — Storey drift and drift ratio of a tall concrete building (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9501"
LIMITS = {"frame": 550.0, "frame_wall": 800.0, "wall": 1000.0, "transfer_storey": 1000.0}


def _formula(v, ctx):
    high = v["building_height"]
    low = 1.0 / LIMITS[v["system"]]
    tall = 1.0 / 500.0
    share = min(max((high - 150.0) / 100.0, 0.0), 1.0)
    limit = low + share * (tall - low)
    drift = v["drift"] / v["storey_height"]
    result = {
        "drift_ratio": drift,
        "drift_limit": limit,
        "limit_denominator": 1.0 / limit,
        "utilization": 100.0 * drift / limit,
        "allowed_drift": limit * v["storey_height"],
    }
    if drift > 0.0:
        result["drift_denominator"] = 1.0 / drift
    if drift > limit * (1.0 + 1e-9):
        ctx.warn("drift", "The storey drift is above the limit. Make the structure stiffer.")
    average = v["average_drift"]
    if average is not None:
        if average > v["drift"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: average_drift must not be above drift.",
                hint="drift is the largest value on the storey.",
            )
        ratio = v["drift"] / average
        most = 1.5 if v["height_class"] == "a" else 1.4
        if drift <= 0.4 * limit * (1.0 + 1e-9):
            most = 1.6
        result["displacement_ratio"] = ratio
        result["ratio_limit"] = most
        if ratio > most * (1.0 + 1e-9):
            ctx.warn(
                "twist_too_large",
                "The storey twists more than JGJ 3 allows. Move stiffness to the outer edges or bring its centre closer to the mass.",
            )
        elif ratio > 1.2 * (1.0 + 1e-9):
            ctx.warn("twist", "The largest drift is more than 1.2 times the average: the plan is irregular in torsion.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storey drift and drift ratio of a tall concrete building (JGJ 3)",
        version="1.0.0",
        summary="Largest storey drift under wind or the frequent earthquake against the limit for the structure and the height of the building, and the largest drift against the average of the storey, to JGJ 3, 3.7.3 and 3.4.5.",
        keywords=(
            "storey drift",
            "drift limit",
            "wind drift",
            "torsional displacement ratio",
            "tall building",
            "JGJ 3",
            "层间位移角",
            "位移比",
            "风荷载位移",
            "高层建筑",
        ),
        inputs=(
            Param(
                "system",
                "Kind of structure. frame_wall also stands for frame with core tube and slab-column with walls; wall also for tube in tube; transfer_storey is a transfer storey of any structure but a frame.",
                kind="choice",
                choices=("frame", "frame_wall", "wall", "transfer_storey"),
            ),
            positive("building_height", "Height of the building.", "m", "H"),
            positive("storey_height", "Height of the storey.", "mm", "h"),
            not_negative(
                "drift",
                "Largest storey drift of a column or wall, from an elastic analysis under the characteristic wind or frequent earthquake.",
                "mm",
                "Δu",
            ),
            positive(
                "average_drift",
                "Average drift of the storey, from the static earthquake forces with accidental eccentricity. Give it to check the twist.",
                "mm",
                "Δ_a",
                False,
            ),
            Param(
                "height_class",
                "Height class of JGJ 3: a for usual heights, b for taller, mixed and complex buildings.",
                kind="choice",
                choices=("a", "b"),
                default="a",
                default_reason="usual heights",
            ),
        ),
        outputs=(
            Output("drift_ratio", "Storey drift over storey height.", "1", "θ"),
            Output("drift_limit", "Its limit.", "1", "θ_l"),
            Output("drift_denominator", "The same as one over a number.", "1", "1/θ"),
            Output("limit_denominator", "Limit as one over a number.", "1", "n_l"),
            Output("utilization", "Drift against the limit.", "percent", "η"),
            Output("allowed_drift", "Largest drift allowed.", "mm", "Δ_l"),
            Output("displacement_ratio", "Largest drift over the average drift.", "1", "μ"),
            Output("ratio_limit", "Largest ratio that is allowed.", "1", "μ_l"),
        ),
        formulas=(
            "θ = Δu/h ≤ θ_l",
            "Up to 150 m: θ_l = 1/550 for frames, 1/800 for frames with walls, 1/1000 for walls and transfer storeys",
            "From 250 m: θ_l = 1/500; straight line in between",
            "μ = Δu/Δ_a, should be at most 1.2",
            "μ_l = 1.5 in class a, 1.4 in class b, 1.6 if θ ≤ 0.4·θ_l",
        ),
        assumptions=("The drift contains the part from bending of the whole building; nothing is taken off.",),
        limitations=(
            SCOPE_WALL,
            "JGJ 3 checks the drift without accidental eccentricity but the twist with it. With one drift for both, the drift check is on the safe side.",
            "The limits are for concrete buildings of ten storeys or more, homes above 28 m and other buildings above 24 m. For others see mechanical/L-8109.",
            "The drift under a rare earthquake is not part of this.",
        ),
        sources=(jgj3("3.7.3, Table 3.7.3, 3.4.5", "Limits of the storey drift and of the twist."),),
        related=(
            "mechanical/L-8109",
            "mechanical/R-9505",
            "mechanical/R-9502",
            "mechanical/R-9503",
        ),
        formula=_formula,
    )
)
