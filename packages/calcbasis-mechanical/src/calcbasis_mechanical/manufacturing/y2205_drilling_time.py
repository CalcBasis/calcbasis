"""mechanical/Y-2205 — drilling time with the length of the drill point."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_DRILL_TIME, SHAPE, cot, one_of, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2205"


def _formula(v, ctx):
    d, d0 = v["diameter"], v["pilot_diameter"]
    if d0 >= d:
        raise scope_error(CALC_ID, "the hole is already as wide as the drill.", "Check the two diameters.")
    if one_of(CALC_ID, v, ("cutting_speed", "spindle_speed")) == "cutting_speed":
        n = spindle_speed(v["cutting_speed"], d)
    else:
        n = v["spindle_speed"]
    slope = cot(math.radians(v["point_angle"] / 2.0))
    point = max(0.0, (d - d0) / 2.0 * slope)
    through = v["hole"] == "through"
    travel = v["depth"] + v["approach"] + point + (v["overrun"] if through else 0.0)
    one = travel / (n * v["feed"])
    out = {
        "point_length": point,
        "travel": travel,
        "spindle_speed": n,
        "feed_rate": n * v["feed"],
        "time_per_hole": one,
        "total_time": v["holes"] * (one + v["time_between"]),
    }
    if not through:
        out["bottom_depth"] = v["depth"] + max(0.0, d / 2.0 * slope)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drilling time with the length of the drill point",
        version="1.0.0",
        summary="Time to drill through and blind holes from cutting speed and feed, with the length of the drill point, approach, overrun, a pilot hole and the time between holes.",
        keywords=(
            "drilling time",
            "drill point length",
            "machining time",
            "through hole",
            "钻孔时间",
            "钻尖长度",
            "通孔",
            "盲孔",
        ),
        inputs=(
            Param(
                "hole",
                "through: the point leaves the work. blind: the depth is that of the full diameter.",
                kind="choice",
                choices=("through", "blind"),
            ),
            Param("diameter", "Diameter of the drill.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Thickness of the work, or depth of the full diameter of a blind hole.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cutting_speed",
                "Cutting speed. Give this or spindle_speed.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "Spindle speed. Give this or cutting_speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_angle",
                "Point angle.",
                unit="deg",
                symbol="σ",
                required=False,
                default=118.0,
                default_reason="usual twist drill",
                hard_max=180.0,
                hard_min=30.0,
            ),
            Param(
                "pilot_diameter",
                "Diameter of a hole that is there.",
                unit="mm",
                symbol="d_0",
                required=False,
                default=0.0,
                default_reason="solid material",
                hard_min=0.0,
            ),
            Param(
                "approach",
                "Travel at feed rate before the point touches.",
                unit="mm",
                symbol="A",
                required=False,
                default=2.0,
                default_reason="usual value",
                hard_min=0.0,
            ),
            Param(
                "overrun",
                "Travel after the full diameter is through; not used for blind holes.",
                unit="mm",
                symbol="U",
                required=False,
                default=2.0,
                default_reason="usual value",
                hard_min=0.0,
            ),
            Param(
                "holes",
                "Number of holes.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one hole",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "time_between",
                "Time to retract and move to the next hole.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("point_length", "Length of the point that must pass before the full diameter cuts.", "mm", "p"),
            Output("travel", "Travel at feed rate for one hole.", "mm", "L_t"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("feed_rate", "Feed rate.", "mm/min", "v_f"),
            Output("time_per_hole", "Cutting time of one hole.", "min", "t_1"),
            Output("total_time", "Time for all holes.", "min", "t"),
            Output("bottom_depth", "Depth of a blind hole at the tip of the drill.", "mm", "L_b"),
        ),
        formulas=(
            "p = (D − d_0)/(2·tan(σ/2))",
            "L_t = L + A + p + U (through), L + A + p (blind)",
            "t_1 = L_t/(n·f)",
            "t = N·(t_1 + t_r)",
        ),
        assumptions=("With a pilot hole the drill starts to cut where its cone meets the edge of that hole.",),
        limitations=(
            "Pecking is not included; put the time for the extra strokes into the time between holes.",
            "The chisel edge is taken as a point.",
        ),
        sources=(
            NPTEL_DRILL_TIME,
            SHAPE,
        ),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-2201",
            "mechanical/Y-2204",
        ),
        formula=_formula,
    )
)
