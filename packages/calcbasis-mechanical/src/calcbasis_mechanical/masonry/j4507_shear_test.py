"""mechanical/J-4507 — shear strength of masonry from tests in the wall (GB/T 50315)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, mean_of_points

CALC_ID = "mechanical/J-4507"


def _formula(v, ctx):
    rows = v["points"]
    if v["method"] == "single":
        if any(row["wall_stress"] > 0.0 for row in rows):
            ctx.warn("stress_unused", "The single shear test has no term for the wall stress. It is left out.")
        strengths = [1000.0 * row["failure_load"] / row["area"] for row in rows]
    else:
        factor = 0.32 if v["brick"] == "solid" else 0.29
        strengths = [factor * 1000.0 * row["failure_load"] / row["area"] - 0.70 * row["wall_stress"] for row in rows]
    return mean_of_points(ctx, strengths)


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of masonry from tests in the wall (GB/T 50315)",
        version="1.0.0",
        summary="Shear strength of the bed joints of an existing brick wall from pushing out one or two bricks, or from the single shear test below a window.",
        keywords=(
            "in-situ shear test",
            "push test",
            "shove test",
            "bed joint shear",
            "原位单剪法",
            "原位双剪法",
            "单砖双剪",
            "通缝抗剪强度",
            "现场检测",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "method",
                "single: one bed joint below a window. double: one or two bricks with a joint above and below them.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param(
                "brick",
                "Bricks, for the double shear test.",
                kind="choice",
                choices=("solid", "perforated"),
                required=False,
                default="solid",
                default_reason="fired solid bricks",
            ),
            Param(
                "points",
                "Test points of one zone, one row each.",
                kind="table",
                fields=(
                    Param(
                        "failure_load",
                        "Shear force at failure.",
                        unit="kN",
                        symbol="N_v",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "area",
                        "Area of the joint in shear. For double shear the area of ONE joint.",
                        unit="mm**2",
                        symbol="A_v",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "wall_stress",
                        "Compression from the wall above in double shear. 0 when the joint above is cut free.",
                        unit="MPa",
                        symbol="σ_0",
                        required=False,
                        default=0.0,
                        default_reason="stress released",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean shear strength of the zone.", "MPa", "f_vm"),
            Output("lowest", "Lowest strength of a point.", "MPa", "f_min"),
            Output("highest", "Highest strength of a point.", "MPa", "f_max"),
            Output("points", "Number of points.", "1", "n_1"),
        ),
        formulas=(
            "single: f_v = N_v/A_v",
            "double, solid: f_v = 0.32·N_v/A_v - 0.70·σ_0",
            "double, perforated: f_v = 0.29·N_v/A_v - 0.70·σ_0",
        ),
        assumptions=(
            "The load is corrected with the calibration of the jack.",
            "Fired solid or perforated bricks.",
        ),
        limitations=(
            "GB/T 50315-2011 is in force. Read the requirements for the number and the place of the tests there.",
            "Two bricks side by side only in walls 240 mm thick.",
            "The result is a mean strength for one zone. Go on with mechanical/J-4512 for the characteristic value.",
        ),
        sources=(gb50315("7.4.1 to 7.4.3, 8.4.1 to 8.4.3", "Equations 7.4.2, 8.4.1 and 8.4.2."),),
        related=(
            "mechanical/J-4512",
            "mechanical/J-4506",
            "mechanical/J-1005",
        ),
        formula=_formula,
    )
)
