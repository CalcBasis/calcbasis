"""mechanical/Q-1204 — stability of a head curve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE_SHAPE, scope_error

CALC_ID = "mechanical/Q-1204"


def _formula(v, ctx):
    points = [(r["flow"], r["head"]) for r in v["points"]]
    rated = v["rated_flow"]
    if points[0][0] != 0.0 or any(b[0] <= a[0] for a, b in zip(points, points[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the points must start at zero flow and rise in flow.",
            hint="Give the shutoff head as the first row.",
        )
    if rated > points[-1][0]:
        raise scope_error(CALC_ID, "the rated flow lies beyond the last point.", "Add points up to the rated flow.")
    k = next(i for i, p in enumerate(points) if p[0] >= rated)
    (q1, h1), (q2, h2) = points[k - 1], points[k]
    slope = (h2 - h1) / (q2 - q1)
    head = h1 + slope * (rated - q1)
    top = max(h for _, h in points)
    stable = max((b[0] for a, b in zip(points, points[1:], strict=False) if b[1] >= a[1]), default=0.0)
    rise = points[0][1] / head - 1.0
    if stable > 0.0:
        ctx.warn(
            "unstable_curve",
            "The head does not fall all the way: below the least stable flow one head belongs to several flows, so pumps "
            "in parallel or a system with much static head can hunt.",
        )
    if stable >= rated:
        ctx.warn("rated_point_unstable", "The rated flow itself lies in the unstable part.")
    if v["required_rise"] is not None and rise < v["required_rise"]:
        ctx.warn("rise_too_small", "The rise to shutoff is smaller than asked for.")
    return {
        "shutoff_head": points[0][1],
        "rated_head": head,
        "rise_to_shutoff": rise,
        "largest_head": top,
        "flow_at_largest_head": max(q for q, h in points if h == top),
        "hump_height": top - points[0][1],
        "least_stable_flow": stable,
        "slope_at_rated": -slope * rated / head,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stability of a head curve",
        version="1.0.0",
        summary="Checks whether the head of a pump or fan falls all the way from zero flow: rise from the rated point to shutoff, height and place of a hump, the flow below which the curve is unstable, and the slope at the rated point.",
        keywords=(
            "head rise to shutoff",
            "drooping head curve",
            "unstable pump curve",
            "hump in pump curve",
            "性能曲线稳定性",
            "驼峰",
            "关死点扬程",
            "关死点上升率",
        ),
        inputs=(
            Param(
                "points",
                "Points of the curve from zero flow upwards, in the order of the flow.",
                kind="table",
                fields=(
                    Param("flow", "Flow.", unit="m**3/h", hard_min=0.0),
                    Param("head", "Head.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=3,
                max_rows=40,
            ),
            Param("rated_flow", "Rated flow.", unit="m**3/h", symbol="Q_r", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "required_rise",
                "Least rise from the rated head to shutoff that is asked for, as 0.1 for 10 %.",
                symbol="r_z",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shutoff_head", "Head at zero flow.", "m", "H_0"),
            Output("rated_head", "Head at the rated flow.", "m", "H_r"),
            Output("rise_to_shutoff", "Shutoff head over the rated head, less one.", "1", "r"),
            Output("largest_head", "Largest head on the curve.", "m", "H_max"),
            Output("flow_at_largest_head", "Largest flow at which the head still reaches this value.", "m**3/h", "Q_h"),
            Output("hump_height", "Largest head less the shutoff head.", "m", "ΔH"),
            Output("least_stable_flow", "Flow above which the head falls all the way.", "m**3/h", "Q_st"),
            Output(
                "slope_at_rated",
                "Relative fall of the head per relative rise of the flow at the rated point.",
                "1",
                "e",
            ),
        ),
        formulas=(
            "r = H_0/H_r − 1",
            "ΔH = H_max − H_0",
            "Q_st: end of the last part where H does not fall",
            "e = −(dH/dQ)·Q_r/H_r",
        ),
        assumptions=("Between the points the curve is straight; at a point the slope is that of the part before it.",),
        limitations=(
            "Scatter of measured points can look like a hump: smooth them first with mechanical/Q-1201.",
            "Whether a system hunts also depends on the system curve and is not decided here.",
        ),
        sources=(CURVE_SHAPE,),
        related=(
            "mechanical/Q-1201",
            "mechanical/Q-1202",
            "mechanical/Q-2006",
            "mechanical/Q-6006",
        ),
        formula=_formula,
    )
)
