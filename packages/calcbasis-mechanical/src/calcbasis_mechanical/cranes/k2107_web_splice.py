"""mechanical/K-2107 — bolts in the web splice of a crane girder (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-2107"


def _formula(v, ctx):
    rows, columns, pitch = int(v["rows"]), int(v["columns"]), v["row_pitch"]
    shift = v["group_offset"]
    places = [shift + (j - (rows - 1) / 2.0) * pitch for j in range(rows)]
    outer = max(abs(y) for y in places)
    edge = v["flange_distance"]
    if v["web_inertia"] >= v["girder_inertia"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the web is stiffer than the whole girder.",
            hint="web_inertia must be smaller than girder_inertia. Both count about the neutral axis of the girder.",
        )
    if outer >= edge:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outer bolts lie outside the girder.",
            hint="Lower rows, row_pitch or group_offset, or check flange_distance.",
        )
    count = rows * columns
    squares = columns * sum(y**2 for y in places)
    moment = v["moment"] * v["web_inertia"] / v["girder_inertia"]
    down = v["shear"] / count * 1000.0
    side = moment * 1e6 * outer / squares if squares > 0.0 else 0.0
    if squares == 0.0 and moment > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: one row on the neutral axis cannot carry a moment.",
            hint="Use two rows of bolts or more.",
        )
    most = math.hypot(down, side)
    out = {
        "web_moment": moment,
        "bolt_count": float(count),
        "outer_distance": outer,
        "squares": squares,
        "shear_force": down / 1000.0,
        "moment_force": side / 1000.0,
        "bolt_force": most / 1000.0,
    }
    if v["bolt_capacity"] is not None:
        allowed = v["bolt_capacity"] * outer / edge if v["reduce"] == "yes" else v["bolt_capacity"]
        out |= {"allowed_force": allowed, "utilization": most / 10.0 / allowed}
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The outer bolt carries more than its allowable force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web splice bolts of a crane girder (IS 807)",
        version="1.0.0",
        summary="Force on the outer bolt in the web splice of a plate or box girder from shear and the share of the moment that the web carries, with the reduced allowable bolt force of IS 807.",
        keywords=(
            "web splice bolts crane girder",
            "bolted web joint moment and shear",
            "IS 807 web joint plate girder",
            "主梁 腹板 拼接 螺栓",
            "腹板拼接 弯矩 剪力 螺栓受力",
            "起重机 主梁 接头 高强螺栓",
        ),
        inputs=(
            optional_zero("moment", "Bending moment of the girder at the splice.", "kN*m", "M", "no moment"),
            optional_zero("shear", "Shear force in this web at the splice.", "kN", "F", "no shear"),
            positive("girder_inertia", "Second moment of area of the whole girder section.", "cm**4", "I"),
            positive(
                "web_inertia",
                "Second moment of area of this one web about the neutral axis of the girder.",
                "cm**4",
                "I_w",
            ),
            Param(
                "rows",
                "Bolts above each other on one side of the splice.",
                symbol="n_r",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "columns", "Vertical lines of bolts on one side.", symbol="n_c", whole=True, hard_min=1.0, hard_max=20.0
            ),
            positive("row_pitch", "Vertical distance between two bolts.", "mm", "p"),
            optional_zero(
                "group_offset",
                "Middle of the bolt group from the neutral axis of the girder.",
                "mm",
                "e",
                "at the neutral axis",
            ),
            positive(
                "flange_distance",
                "Outer face of the flange from the neutral axis, on the side of the outer bolt.",
                "mm",
                "y_f",
            ),
            positive("bolt_capacity", "Allowable force of one bolt.", "kN", "R_a", required=False),
            Param(
                "reduce",
                "Lower the allowable force with the distance from the neutral axis, as IS 807 asks: yes or no.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="clause 18.3 of IS 807",
            ),
        ),
        outputs=(
            Output("bolt_force", "Largest force on a bolt.", "kN", "R"),
            Output("shear_force", "Its part from shear.", "kN", "R_F"),
            Output("moment_force", "Its part from the moment.", "kN", "R_M"),
            Output("web_moment", "Moment that the web carries.", "kN*m", "M_w"),
            Output("bolt_count", "Bolts on one side of the splice.", "1", "n"),
            Output("outer_distance", "Outer bolt from the neutral axis.", "mm", "y_n"),
            Output("squares", "Sum of the squared distances of all bolts on one side.", "mm**2", "S_y"),
            Output("allowed_force", "Allowable force of the outer bolt.", "kN", "R_r"),
            Output("utilization", "Force over allowable force.", "percent", "η"),
        ),
        formulas=(
            "M_w = M·I_w/I",
            "n = n_r·n_c, y_j = e + (j − (n_r + 1)/2)·p, y_n = max |y_j|, S_y = n_c·Σ y_j²",
            "R_F = F/n, R_M = M_w·y_n/S_y, R = √(R_F² + R_M²)",
            "R_r = R_a·y_n/y_f, or R_r = R_a without the reduction; η = R/R_r",
        ),
        assumptions=(
            "Every bolt takes the same share of the shear force.",
            "The forces from the moment run along the girder and grow with the distance from its neutral axis.",
            "The flanges have their own splice that carries the rest of the moment.",
        ),
        limitations=(
            INDIAN,
            "Clause 18.3 describes the reduction only in words. This page reads it as the distance of the outer bolt over the distance of the flange, so that bolts and flange reach their limits together.",
            "The shear force acts off the middle of the bolt group and adds a small moment. IS 807 leaves it out. It matters for short webs with many bolt lines.",
            "The splice plates, the net section of the web, and bolt spacing need their own check.",
            "An axial force in the girder is not covered.",
        ),
        sources=(
            is807(
                "clause 18.3 and figure 23",
                "Moment share of the web, force on the outer bolt, and reduced bolt strength.",
            ),
            STATICS,
        ),
        related=("mechanical/K-2105", "mechanical/K-3007", "mechanical/K-2101", "mechanical/K-3409"),
        formula=_formula,
    )
)
