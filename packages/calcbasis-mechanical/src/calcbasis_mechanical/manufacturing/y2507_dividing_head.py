"""mechanical/Y-2507 — dividing head: simple and differential indexing."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import INDEXING, one_of, scope_error

CALC_ID = "mechanical/Y-2507"


def _formula(v, ctx):
    ratio = v["ratio"]
    trial = v["trial_divisions"]
    if one_of(CALC_ID, v, ("divisions", "angle")) == "divisions":
        turns = ratio / v["divisions"]
    else:
        turns = ratio * v["angle"] / 360.0
    out = {}
    target = turns
    if trial is not None:
        if v["divisions"] is None:
            raise scope_error(CALC_ID, "differential indexing needs a number of divisions.", "Give divisions.")
        target = ratio / trial
        out["gear_ratio"] = ratio * (trial - v["divisions"]) / trial
    best = None
    for n in sorted({round(row["holes"]) for row in v["circles"]}, reverse=True):
        steps = round(target * n)
        miss = abs(steps / n - target)
        # a larger circle wins unless a smaller one is clearly better
        if steps > 0 and (best is None or miss < best[0] - 1e-9 * target):
            best = (miss, n, steps)
    if best is None:
        raise scope_error(CALC_ID, "the step is smaller than one hole of every circle.", "Use a plate with more holes.")
    miss, n, steps = best
    exact = miss <= 1e-9 * target
    if trial is not None and not exact:
        raise scope_error(
            CALC_ID, "the plates cannot do the trial number of divisions exactly.", "Choose another trial number."
        )
    error = 0.0 if exact else (steps / n - target) / ratio * 360.0 * 3600.0
    if not exact:
        ctx.warn("not_exact", "No circle gives this step exactly; the nearest setting is shown with its error.")
    out["angle_error"] = error
    if v["divisions"] is not None:
        out["sum_error"] = error * v["divisions"]
    return {"crank_turns": turns, "whole_turns": steps // n, "circle": n, "holes": steps % n, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Dividing head: simple and differential indexing",
        version="1.0.0",
        summary="Crank turns, hole circle and holes for a number of divisions or an angle on a dividing head, the error of the nearest setting, and the change gear ratio for differential indexing.",
        keywords=(
            "dividing head",
            "indexing",
            "differential indexing",
            "index plate",
            "分度头",
            "分度",
            "差动分度",
            "分度盘孔数",
        ),
        inputs=(
            Param(
                "ratio",
                "Turns of the crank for one turn of the spindle.",
                symbol="R",
                required=False,
                default=40.0,
                default_reason="usual dividing head",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "divisions",
                "Number of equal divisions. Give this or angle.",
                symbol="N",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "angle",
                "Angle between two positions. Give this or divisions.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "circles",
                "Hole circles of the index plates at hand.",
                kind="table",
                fields=(
                    Param(
                        "holes",
                        "Number of holes in the circle.",
                        symbol="n_h",
                        hard_min=1.0,
                        whole=True,
                        hard_max=1000.0,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "trial_divisions",
                "Number of divisions near the one wanted that the plates can do, for differential indexing.",
                symbol="N_t",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
        ),
        outputs=(
            Output("crank_turns", "Turns of the crank for one division, as wanted.", "1", "T"),
            Output("whole_turns", "Full turns.", "1", "T_w"),
            Output("circle", "Hole circle to use.", "1", "n_h"),
            Output("holes", "Holes to go on in this circle after the full turns.", "1", "h"),
            Output("angle_error", "Error of one division with this setting.", "arcsec", "Δφ"),
            Output("sum_error", "Error after all divisions.", "arcsec", "Δφ_N"),
            Output(
                "gear_ratio",
                "Ratio of the change gears, spindle to worm; negative turns the plate against the crank.",
                "1",
                "i",
            ),
        ),
        formulas=(
            "T = R/N = R·φ/360°",
            "T ≈ T_w + h/n_h",
            "Δφ = 360°·(T_w + h/n_h − T)/R",
            "i = R·(N_t − N)/N_t (differential, crank set for N_t)",
        ),
        assumptions=("For differential indexing the plate is free and driven from the spindle by the change gears.",),
        limitations=(
            "The gears themselves are not chosen; the ratio must be made from the set at hand, and an idler sets the direction.",
            "Differential indexing cannot be used while the head is geared for a helix.",
        ),
        sources=(INDEXING,),
        related=(
            "mechanical/Y-2501",
            "mechanical/M-8107",
        ),
        formula=_formula,
    )
)
