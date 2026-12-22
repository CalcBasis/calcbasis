"""mechanical/L-8009 — seismic amplification on hills and slope edges, GB 55002-2021 4.1.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb55002

CALC_ID = "mechanical/L-8009"

HEIGHTS = {"soil": (5.0, 15.0, 25.0), "rock": (20.0, 40.0, 60.0)}


def _formula(v, ctx):
    height, run, distance = v["terrain_height"], v["slope_run"], v["edge_distance"]
    slope = height / run
    steps = sum(height >= x for x in HEIGHTS[v["ground"]]) + sum(slope >= x for x in (0.3, 0.6, 1.0))
    increase = steps / 10.0
    ratio = distance / height
    adjustment = 1.0 if ratio < 2.5 else 0.6 if ratio < 5.0 else 0.3
    calculated = 1.0 + adjustment * increase
    factor = min(max(calculated, 1.1), 1.6)
    if calculated < 1.1:
        ctx.warn("minimum_governs", "The calculated factor is below the lower limit of 1.1 for unfavourable ground.")
    out = {
        "amplification_factor": factor,
        "calculated_factor": calculated,
        "increase": increase,
        "distance_adjustment": adjustment,
        "average_slope": slope,
    }
    if v["maximum_influence_coefficient"] is not None:
        out["amplified_coefficient"] = factor * v["maximum_influence_coefficient"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic amplification on hills and slope edges (GB 55002)",
        version="1.0.0",
        summary="Amplification factor of the horizontal seismic influence coefficient for buildings on hills, ridges, slopes and terrace edges, from the height, the slope and the distance to the edge, by the commentary to GB 55002-2021 4.1.1.",
        keywords=(
            "GB 55002",
            "topographic amplification",
            "hill",
            "slope edge",
            "unfavourable site",
            "seismic influence coefficient",
            "不利地段放大系数",
            "局部突出地形",
            "边坡地震放大",
            "山包 地震",
            "水平地震影响系数增大",
        ),
        inputs=(
            Param("ground", "soil: ground that is not rock; rock.", kind="choice", choices=("soil", "rock")),
            Param(
                "terrain_height",
                "Height of the hill or terrace above its foot.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slope_run",
                "Horizontal length of the slope.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Smallest distance of the site from the edge of the terrace or slope.",
                unit="m",
                symbol="L_1",
                hard_min=0.0,
            ),
            Param(
                "maximum_influence_coefficient",
                "Largest horizontal seismic influence coefficient (mechanical/L-8003).",
                symbol="α_max",
                required=False,
                hard_max=3.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("amplification_factor", "Amplification factor, 1.1 to 1.6.", "1", "λ"),
            Output(
                "amplified_coefficient",
                "Largest horizontal seismic influence coefficient with amplification.",
                "1",
                "λ α_max",
            ),
            Output("calculated_factor", "Factor before the limits.", "1", "λ_c"),
            Output("increase", "Increase for the height and the slope.", "1", "a"),
            Output("distance_adjustment", "Adjustment for the distance to the edge.", "1", "ξ"),
            Output("average_slope", "Average slope.", "1", "H/L"),
        ),
        formulas=(
            "λ = 1 + ξ a, 1.1 ≤ λ ≤ 1.6",
            "a = 0.1 (i + j), i = number of height steps reached: 5, 15, 25 m (soil) or 20, 40, 60 m (rock), j = number of slope steps reached: H/L = 0.3, 0.6, 1.0",
            "ξ = 1.0 for L_1/H < 2.5, 0.6 for 2.5 ≤ L_1/H < 5, 0.3 for L_1/H ≥ 5",
        ),
        assumptions=("The step rule gives exactly the values of Table 4 of the commentary, 0 to 0.6.",),
        limitations=(
            "Only the horizontal influence coefficient is increased, not the vertical one.",
            "The factor does not replace the check of slope stability.",
            "Distance from an active fault and near-fault effects within 10 km are not included.",
        ),
        sources=(
            gb55002(
                "4.1.1 item 2 and commentary, Table 4",
                "Limits 1.1 and 1.6; λ = 1 + ξ a; steps of height, slope and L1/H.",
            ),
        ),
        related=(
            "mechanical/L-8002",
            "mechanical/L-8003",
        ),
        formula=_formula,
    )
)
