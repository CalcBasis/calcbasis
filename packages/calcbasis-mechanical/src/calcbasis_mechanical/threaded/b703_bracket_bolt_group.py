"""mechanical/B-703 — bracket bolted to a wall or column: overturning about the heel plus shear."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import BOLT_GROUP_ELASTIC, OWN_STATICS, reject

CALC_ID = "mechanical/B-703"

ROWS = Param(
    "bolt_rows",
    "Rows of bolts parallel to the tipping edge (the heel), one row per line of bolts: the distance of the row "
    "from the heel and the number of bolts in it.",
    kind="table",
    fields=(
        Param(
            "distance",
            "Distance of the bolt row from the heel, measured on the mounting face perpendicular to the heel. "
            "Zero for a row on the heel line itself.",
            unit="mm",
            hard_min=0.0,
            hard_max=1.0e5,
        ),
        Param("count", "Number of bolts in this row.", hard_min=1.0, hard_max=100.0),
    ),
    min_rows=1,
    max_rows=50,
)


def _formula(v, ctx):
    rows = v["bolt_rows"]
    for index, row in enumerate(rows):
        if row["count"] != round(row["count"]):
            raise reject(CALC_ID, f"bolt_rows[{index}].count is not a whole number", "Give whole numbers of bolts.")
    n = sum(row["count"] for row in rows)
    sum_sq = sum(row["count"] * row["distance"] ** 2 for row in rows)
    far = max(row["distance"] for row in rows)
    if sum_sq <= 0.0:
        raise reject(
            CALC_ID,
            "all bolt rows lie on the heel line",
            "Bolts on the tipping edge cannot resist overturning; give the row distances from the heel.",
        )
    shear = v["shear_force"]
    moment = shear * v["load_arm"]  # N·mm
    pull = v["pull_out_force"] or 0.0
    tension_moment = moment * far / sum_sq
    out = {
        "max_bolt_tension": tension_moment + pull / n,
        "tension_from_moment": tension_moment,
        "shear_per_bolt": shear / n,
        "overturning_moment": moment / 1000.0,
        "bolt_count": float(n),
        "sum_distance_squared": sum_sq,
    }
    # Compression on the heel = Σ bolt tensions from the moment minus the pull-out force (balance normal to the face).
    out["heel_compression"] = sum(row["count"] * moment * row["distance"] / sum_sq for row in rows) - pull
    if out["heel_compression"] < 0.0:
        ctx.warn(
            "heel_lifts",
            "The pull-out force exceeds the bolt tensions from overturning, so the heel lifts off and the bracket "
            "does not tip about it. The result then overstates the moment arm; treat the joint as in pure "
            "tension and bending with mechanical/B-702.",
        )
    for kind, value in (("tension", out["max_bolt_tension"]), ("shear", out["shear_per_bolt"])):
        capacity = v[f"bolt_{kind}_capacity"]
        if capacity is not None:
            out[f"{kind}_utilization"] = value / capacity
            if out[f"{kind}_utilization"] > 1.0:
                ctx.warn(
                    f"{kind}_capacity_exceeded",
                    f"The most loaded bolt carries {out[f'{kind}_utilization']:.2f} times the bolt {kind} capacity "
                    "given.",
                )
    ctx.warn(
        "combine_tension_and_shear",
        "Each bolt carries tension and shear at the same time. Check the most loaded bolt for the combination "
        "with mechanical/B-18 (or the interaction rule of the code used: B-19, B-22, B-28).",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bracket bolt group: overturning about the heel and shear",
        version="1.0.0",
        summary=(
            "Bolt forces in a bracket, angle or console bolted to a wall or column face and loaded by a force "
            "parallel to the face at a distance from it. The bracket is taken to tip about its heel (the edge on "
            "the compression side), so the bolt tensions grow with their distance from the heel; the force "
            "parallel to the face is shared equally as shear. Returns the tension in the farthest row, the shear "
            "per bolt, the heel compression and utilizations if capacities are given."
        ),
        keywords=(
            "bracket bolts",
            "cantilever bracket",
            "overturning moment",
            "prying about heel",
            "console bolts",
            "wall bracket",
            "支架螺栓",
            "托架",
            "悬臂托座",
            "倾覆力矩",
            "螺栓组受拉剪",
        ),
        inputs=(
            ROWS,
            Param(
                "shear_force",
                "Force on the bracket parallel to the mounting face and perpendicular to the heel (for example the "
                "weight hanging on a wall bracket).",
                unit="N",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e9,
            ),
            Param(
                "load_arm",
                "Distance from the mounting face to the line of action of the force, measured perpendicular to "
                "the face.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                hard_max=1.0e5,
            ),
            Param(
                "pull_out_force",
                "Force pulling the bracket straight off the face, taken to be shared equally by the bolts. "
                "Optional: omit if zero.",
                unit="N",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_max=1.0e9,
            ),
            Param(
                "bolt_tension_capacity",
                "Tensile force one bolt may carry. Optional and without default.",
                unit="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_shear_capacity",
                "Shear force one bolt may carry. Optional and without default.",
                unit="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("max_bolt_tension", "Tension in a bolt of the row farthest from the heel.", "N", "F_t,max"),
            Output("tension_from_moment", "Part of max_bolt_tension caused by the overturning moment.", "N"),
            Output("shear_per_bolt", "V / n.", "N", "F_v"),
            Output("overturning_moment", "V · e.", "N*m", "M"),
            Output("bolt_count", "Total number of bolts.", "1", "n", intermediate=True),
            Output("sum_distance_squared", "Σ n_j · h_j².", "mm**2", intermediate=True),
            Output(
                "heel_compression",
                "Compressive force on the heel: the sum of the bolt tensions from the moment minus the pull-out force.",
                "N",
                "C",
            ),
            Output("tension_utilization", "max_bolt_tension / bolt_tension_capacity (only when it is given).", "1"),
            Output("shear_utilization", "shear_per_bolt / bolt_shear_capacity (only when it is given).", "1"),
        ),
        formulas=(
            "M = V · e",
            "F_t,i = M · h_i / Σ (n_j · h_j²) + P / n",
            "F_v = V / n",
            "C = Σ n_j · M · h_j / Σ (n_j · h_j²) − P",
        ),
        assumptions=(
            "The bracket is rigid and tips about its heel; the bolt elongations, and so their tensions, are "
            "proportional to their distance from the heel.",
            "The contact force is concentrated on the heel line.",
            "The shear force is shared equally by all bolts; friction is ignored.",
            "Preload is not included; the method treats the bolts as carrying the whole overturning moment.",
        ),
        limitations=(
            "A well preloaded joint whose interface stays closed behaves closer to rotation about the centroid "
            "of the bolts (mechanical/B-702); the heel method is the usual conservative choice for brackets.",
            "Rows must be parallel to the heel; for a general layout or a moment in two directions use "
            "mechanical/B-702 or the hosted mechanical/B-34.",
            "No prying from a flexible flange (see the hosted mechanical/B-30) and no code check.",
        ),
        sources=(BOLT_GROUP_ELASTIC, OWN_STATICS),
        related=("mechanical/B-702", "mechanical/B-701", "mechanical/B-18", "mechanical/B-34", "mechanical/B-30"),
        formula=_formula,
    )
)
