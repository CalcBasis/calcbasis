"""mechanical/N-6102 — air diffusion performance index."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_DRAFT, NPTEL_JETS

CALC_ID = "mechanical/N-6102"


def _formula(v, ctx):
    points = v["points"]
    count = len(points)
    mean = sum(p["temperature"] for p in points) / count
    centre = mean if v["room_temperature"] is None else v["room_temperature"]
    good = cool = warm = fast = 0
    for point in points:
        draft = point["temperature"] - centre - 8.0 * (point["velocity"] - 0.15)
        low, high, quick = draft < -1.7 - 1e-9, draft > 1.1 + 1e-9, point["velocity"] >= 0.35
        cool, warm, fast = cool + low, warm + high, fast + quick
        good += not (low or high or quick)
    index = 100.0 * good / count
    if index < 80.0:
        ctx.warn("low_index", "The index is below 80 %, the usual aim.")
    if count < 9:
        ctx.warn("few_points", "So few points do not describe a room.")
    return {
        "index": index,
        "comfortable_points": good,
        "total_points": count,
        "mean_temperature": mean,
        "mean_velocity": sum(p["velocity"] for p in points) / count,
        "cool_points": cool,
        "warm_points": warm,
        "fast_points": fast,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air diffusion performance index (ADPI) from measured points",
        version="1.0.0",
        summary=(
            "Share of the points in the occupied zone whose effective draft temperature and velocity are "
            "comfortable, from measured or simulated temperatures and velocities, with the points that are too "
            "cool, too warm or too fast."
        ),
        keywords=(
            "air diffusion performance index",
            "ADPI",
            "air distribution test",
            "draught survey",
            "room air measurement",
            "effective draft temperature",
            "空气分布特性指标",
            "ADPI",
            "气流组织测试",
            "气流组织评价",
            "不均匀系数",
        ),
        inputs=(
            Param(
                "points",
                "Points in the occupied zone, spread evenly.",
                kind="table",
                min_rows=1,
                max_rows=500,
                fields=(
                    Param("temperature", "Air temperature.", unit="degC", symbol="t_x", hard_min=0.0, hard_max=50.0),
                    Param("velocity", "Air velocity.", unit="m/s", symbol="v_x", hard_min=0.0, hard_max=5.0),
                ),
            ),
            Param(
                "room_temperature",
                "Mean temperature of the zone; the mean of the points if left out.",
                unit="degC",
                symbol="t_r",
                hard_min=0.0,
                hard_max=50.0,
                required=False,
            ),
        ),
        outputs=(
            Output("index", "Air diffusion performance index.", "percent", "ADPI"),
            Output("comfortable_points", "Points that are comfortable.", "1", "N_c"),
            Output("total_points", "All points.", "1", "N_t"),
            Output("mean_temperature", "Mean temperature of the points.", "degC", "t_m"),
            Output("mean_velocity", "Mean velocity of the points.", "m/s", "v_m"),
            Output("cool_points", "Points below −1.7 K.", "1", "N_l"),
            Output("warm_points", "Points above 1.1 K.", "1", "N_h"),
            Output("fast_points", "Points with 0.35 m/s or more.", "1", "N_v"),
        ),
        formulas=(
            "θ_i = (t_x − t_c) − 8.0·(v_x − 0.15), t_c = t_r or t_m",
            "comfortable: −1.7 ≤ θ_i ≤ 1.1 K and v_x < 0.35 m/s",
            "ADPI = 100·N_c/N_t",
            "t_m = Σ t_x/N_t, v_m = Σ v_x/N_t",
        ),
        assumptions=(
            "The points are spread evenly over the occupied zone, so that each stands for the same part of it.",
            "Sitting persons with light work.",
        ),
        limitations=(
            "Good outlets reach 80 % or more when cooling. A point can count as too cool and too fast at once.",
            (
                "Lecture 39 of NPTEL uses another factor for the velocity, which comes from a slip of units, so its "
                "example gives another share."
            ),
            "A few points say little: tests used more than 200.",
        ),
        sources=(
            NIST_DRAFT,
            NPTEL_JETS,
        ),
        related=(
            "mechanical/N-6101",
            "mechanical/N-6005",
            "mechanical/N-6006",
        ),
        formula=_formula,
    )
)
