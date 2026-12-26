"""mechanical/J-4506 — compressive strength of masonry from jacks in the wall (GB/T 50315)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, mean_of_points

CALC_ID = "mechanical/J-4506"


def _formula(v, ctx):
    rows = v["points"]
    factors = [1.25 + 0.60 * row["wall_stress"] for row in rows]
    strengths = [1000.0 * row["failure_load"] / row["area"] / factor for row, factor in zip(rows, factors, strict=True)]
    if any(row["wall_stress"] > 0.4 * value * (1.0 + 1e-9) for row, value in zip(rows, strengths, strict=True)):
        ctx.warn(
            "high_stress", "The wall stress is above 0.4 of the strength. The straight line for ξ was not tested there."
        )
    out = mean_of_points(ctx, strengths) | {"mean_factor": sum(factors) / len(factors)}
    if v["flat_jack_modulus"] is not None:
        out["elastic_modulus"] = 0.85 * v["flat_jack_modulus"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressive strength of masonry from jacks in the wall (GB/T 50315)",
        version="1.0.0",
        summary="Compressive strength of the masonry of an existing wall from the failure load between two slots, by the axial compression method or the flat jack method, with the stress from the wall above.",
        keywords=(
            "flat jack test",
            "in-situ compression test",
            "existing wall strength",
            "原位轴压法",
            "扁顶法",
            "槽间砌体",
            "现场检测",
            "抗压强度",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "points",
                "Test points of one zone, one row each.",
                kind="table",
                fields=(
                    Param(
                        "failure_load",
                        "Failure load of the masonry between the slots.",
                        unit="kN",
                        symbol="N_u",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "area",
                        "Loaded area of the masonry between the slots.",
                        unit="mm**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "wall_stress",
                        "Compression in the wall from the loads above, characteristic value.",
                        unit="MPa",
                        symbol="σ_0",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "flat_jack_modulus",
                "Elastic modulus measured between the slots with flat jacks, to convert it.",
                unit="MPa",
                symbol="E_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean compressive strength of the zone.", "MPa", "f_m"),
            Output("lowest", "Lowest strength of a point.", "MPa", "f_min"),
            Output("highest", "Highest strength of a point.", "MPa", "f_max"),
            Output("points", "Number of points.", "1", "n_1"),
            Output("mean_factor", "Mean of the factors ξ.", "1", "ξ_m"),
            Output("elastic_modulus", "Elastic modulus of standard masonry.", "MPa", "E"),
        ),
        formulas=(
            "f_u = N_u/A",
            "ξ = 1.25 + 0.60·σ_0, σ_0 in MPa",
            "f = f_u/ξ, f_m = Σf/n_1",
            "E = 0.85·E_u",
        ),
        assumptions=(
            "The load is the reading less the first reading, corrected with the calibration of the jack.",
            "Walls of fired solid or perforated bricks, with at least 1.5 m of wall at each side of the slots.",
        ),
        limitations=(
            "GB/T 50315-2011 is in force. Read the requirements for the number and the place of the tests there.",
            "Take the characteristic load above the point with the live load that is really there, without load factors.",
            "The result is a mean strength for one zone. Go on with mechanical/J-4512 for the characteristic value of the building.",
            "Not below cantilever beams, at places of high local stress, or in the walls of wall beams.",
        ),
        sources=(
            gb50315("4.4.1 to 4.4.4, 5.4.1 to 5.4.5", "Equations 4.4.2 to 4.4.4 and the factor 0.85 of the modulus."),
        ),
        related=(
            "mechanical/J-4512",
            "mechanical/J-4507",
            "mechanical/J-1007",
        ),
        formula=_formula,
    )
)
