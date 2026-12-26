"""mechanical/N-3305 — sampling points and sample volume of a clean room."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50073_SAMPLING

CALC_ID = "mechanical/N-3305"


def _formula(v, ctx):
    exact = math.sqrt(v["area"])
    points = math.ceil(exact - 1e-9)
    volume = 20.0 / v["class_limit"] * 1000.0
    used = max(volume, 2.0)
    out = {
        "points": float(points),
        "points_exact": exact,
        "sample_volume": volume,
        "sample_volume_used": used,
        "sample_time": used / v["counter_flow"],
        "total_volume": used * points,
        "repeats": 3.0 if points == 1 else 1.0,
    }
    if v["counter_flow"] < 1.0:
        ctx.warn(
            "counter_too_slow",
            "Clause A.3.5 wants a counter that draws at least 1 L a minute.",
        )
    if out["sample_time"] < 1.0:
        ctx.warn(
            "sample_too_short",
            "The sample would take less than the one minute clause A.3.5 sets, so the volume has to be raised "
            "until it takes a minute.",
        )
    if v["points_given"] is not None and v["points_given"] < points:
        ctx.warn(
            "too_few_points",
            "The test uses fewer points than clause A.3.5 asks for.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sampling points and sample volume for the particle count of a clean room (GB 50073 clause A.3.5)",
        version="1.0.0",
        summary=(
            "Sampling points and sample volume for the particle count of a clean room, after clause A.3.5 of GB "
            "50073: the least number of points is the square root of the area of the room, rounded up, and each "
            "sample has to hold enough air that twenty particles would be counted at the limit of the class, "
            "never less than 2 L and never taking less than a minute."
        ),
        keywords=(
            "clean room particle count",
            "number of sampling points",
            "minimum sample volume",
            "cleanliness test",
            "particle counter",
            "洁净室采样点数",
            "最少采样量",
            "洁净度检测",
            "采样点",
            "尘埃粒子计数",
        ),
        inputs=(
            Param(
                "area",
                "Area of the clean room or of the clean zone that is being tested.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "class_limit",
                "Limit of the class of the room for the particle size that is being counted, as particles in each m³.",
                unit="1/m**3",
                symbol="C_nm",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e9,
            ),
            Param(
                "counter_flow",
                "Flow the particle counter draws. Clause A.3.5 wants at least 1 L a minute.",
                unit="L/min",
                symbol="q",
                hard_min=0.1,
                hard_max=100.0,
                default=2.83,
                default_reason="the one cubic foot a minute of a usual counter",
            ),
            Param(
                "points_given",
                "Points the test really uses, to check them against the least number. Leave it out not to check.",
                unit="1",
                symbol="N_g",
                hard_min=0.0,
                hard_max=1000.0,
                whole=True,
                required=False,
            ),
        ),
        outputs=(
            Output("points", "Least number of sampling points, rounded up as the clause asks.", "1", "N_L"),
            Output("points_exact", "Square root of the area, before it is rounded up.", "1", "N_e"),
            Output("sample_volume", "Sample volume the limit of the class asks for.", "L", "V_S"),
            Output(
                "sample_volume_used",
                "Sample volume to work with, which is never below the 2 L the clause sets.",
                "L",
                "V_u",
            ),
            Output("sample_time", "Time one sample takes with that counter.", "min", "t_s"),
            Output("total_volume", "Air of the whole test, over every point.", "L", "V_t"),
            Output(
                "repeats",
                (
                    "Times a single point has to be sampled. The clause asks for at least three where the room has only "
                    "one point."
                ),
                "1",
                "n_r",
            ),
        ),
        formulas=(
            "N_L = ceil(√A)",
            "V_S = (20/C_nm)·1000",
            "V_u = the larger of V_S and 2 L",
            "t_s = V_u/q",
        ),
        assumptions=(
            (
                "The twenty particles of the clause are what makes the count of one sample mean anything at the limit "
                "of the class."
            ),
            "The counter draws its rated flow all through the sample.",
            "The points are spread evenly over the room, which clause A.3.2 asks for.",
        ),
        limitations=(
            (
                "This gives the least number of points and the least volume. Where the points are put, and at what "
                "height, is settled by clauses A.3.2 and A.3.3, not here."
            ),
            (
                "Clause A.3.5 also asks that no sample take less than a minute, which can ask for more air than the "
                "volume worked out here. The time is reported so that it can be checked."
            ),
            (
                "For a class of 5 or cleaner at 0.5 µm the volume comes out so large that the test takes a long time "
                "at the flow of an ordinary counter."
            ),
            (
                "The counting itself, and how the results are judged, follow clause A.5, which mechanical/N-3306 "
                "works out."
            ),
        ),
        sources=(GB_50073_SAMPLING,),
        related=(
            "mechanical/N-3306",
            "mechanical/N-3308",
            "mechanical/N-3304",
            "mechanical/N-3301",
        ),
        formula=_formula,
    )
)
