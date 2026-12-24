"""mechanical/R-5306 — Share of the frames in the overturning moment (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
)
from ._wall import (
    SCOPE_WALL,
)

CALC_ID = "mechanical/R-5306"


def _formula(v, ctx):
    share = v["frame_moment"] / v["total_moment"]
    if share > 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: frame_moment is above total_moment.",
            hint="total_moment is that of frames and walls together.",
        )
    edges = (0.1, 0.5, 0.8)
    group = 1 + sum(share > edge * (1.0 + 1e-12) for edge in edges)
    if group == 1:
        ctx.warn(
            "wall_building",
            "Design the building as one with walls alone. Its frames still follow the rules for a building of frames and walls.",
        )
    elif group == 3:
        ctx.warn(
            "many_frames",
            "Design it as frames and walls, but take seismic grade and axial force ratio of the frames as for a frame building. It may be somewhat higher than a frame building.",
        )
    elif group == 4:
        ctx.warn(
            "few_walls",
            "Design it as frames and walls, but height, seismic grade and axial force ratio of the frames are those of a frame building.",
        )
    return {
        "share": 100.0 * share,
        "group": float(group),
        "wall_moment": v["total_moment"] - v["frame_moment"],
        "frame_rules": 1.0 if group >= 3 else 0.0,
        "frame_height": 1.0 if group == 4 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Share of the frames in the overturning moment (JGJ 3)",
        version="1.0.0",
        summary="Share of the overturning moment that the frames of a building with walls take at the foot, and the design rules that follow from it, to JGJ 3, 8.1.3.",
        keywords=(
            "dual system",
            "overturning moment ratio",
            "frame-shear wall structure",
            "structural system",
            "倾覆力矩",
            "框架承担倾覆力矩比例",
            "框架-剪力墙",
            "少墙框架",
            "JGJ 3",
        ),
        inputs=(
            not_negative(
                "frame_moment",
                "Overturning moment that the frames take in the lowest storey under the given horizontal seismic forces.",
                "kN*m",
                "M_c",
            ),
            positive("total_moment", "Whole overturning moment there.", "kN*m", "M_0"),
        ),
        outputs=(
            Output("share", "Share of the frames.", "percent", "r_M"),
            Output("group", "1 up to 10 %, 2 up to 50 %, 3 up to 80 %, 4 above.", "1", "k_g"),
            Output(
                "frame_rules",
                "1 if seismic grade and axial force ratio of the frames are those of a frame building, else 0.",
                "1",
                "k_f",
            ),
            Output("frame_height", "1 if the largest height is that of a frame building, else 0.", "1", "k_h"),
            Output("wall_moment", "Moment that the walls take.", "kN*m", "M_w"),
        ),
        formulas=(
            "r_M = M_c/M_0, M_w = M_0 − M_c",
            "k_g = 1: r_M ≤ 10 %, a building with walls alone",
            "k_g = 2: 10 % < r_M ≤ 50 %, a building of frames and walls",
            "k_g = 3: 50 % < r_M ≤ 80 %, k_f = 1",
            "k_g = 4: r_M > 80 %, k_f = 1 and k_h = 1",
        ),
        assumptions=("Both moments come from the same analysis of frames and walls together.",),
        limitations=(
            SCOPE_WALL,
            "With few walls the storey drift may miss the limit of the system. JGJ 3 then asks for a performance based check (3.11).",
        ),
        sources=(jgj3("8.1.3", "Design rules by the share of the frames in the overturning moment."),),
        related=(
            "mechanical/R-5305",
            "mechanical/R-4304",
            "mechanical/R-5102",
        ),
        formula=_formula,
    )
)
