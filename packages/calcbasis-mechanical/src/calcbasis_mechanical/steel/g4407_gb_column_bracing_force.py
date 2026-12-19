"""mechanical/G-4407 — GB 50017 bracing force for members in axial compression."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4407"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.5.1 expressions (7.5.1-1) to (7.5.1-4), 7.5.2",
    note="Force in a brace that shortens the buckling length of a compression member: N/60 for one brace at "
    "mid-height, N/(240·α·(1 − α)) for one brace at α·l, N/(42·√(m + 1)) at each of m braces, "
    "ΣN_i/60·(0.6 + 0.4/n) for a row of n columns with one brace near mid-height, and "
    "ΣN/(42·√(m + 1))·(0.6 + 0.4/n) for the bracing of truss compression chords. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

ARRANGEMENTS = ("single_brace", "multiple_braces", "column_row", "truss_chords")


def bracing_force(arrangement: str, force: float, position: float, braces: int, members: int) -> float:
    """Bracing force for the arrangement; `force` is N or the sum of the member forces."""
    if arrangement == "single_brace":
        return force / (240.0 * position * (1.0 - position))
    if arrangement == "multiple_braces":
        return force / (42.0 * math.sqrt(braces + 1.0))
    group = 0.6 + 0.4 / members
    if arrangement == "column_row":
        return force / 60.0 * group
    return force / (42.0 * math.sqrt(braces + 1.0)) * group


def _formula(v, ctx):
    kind = v["arrangement"]
    if kind in ("multiple_braces", "truss_chords") and v["brace_count"] is None:
        raise CalcError(
            "invalid_value",
            "The number of braces along the member is needed for this arrangement.",
            hint="Enter brace_count: the number of braced points along the column, or the number of "
            "longitudinal tie lines of the truss bracing (bracing panels minus one).",
        )
    if kind in ("column_row", "truss_chords") and v["member_count"] is None:
        raise CalcError(
            "invalid_value",
            "The number of braced members is needed for this arrangement.",
            hint="Enter member_count, the number of columns in the row or of trusses braced, and give their "
            "total compression as axial_force.",
        )
    if kind == "single_brace" and v["brace_position"] >= 1.0:
        raise CalcError(
            "out_of_scope",
            "The brace position has to be between the two ends of the column.",
            hint="Enter brace_position as a fraction between 0 and 1, for example 0.5 for mid-height.",
        )
    force = bracing_force(kind, v["axial_force"], v["brace_position"], v["brace_count"] or 1, v["member_count"] or 1)
    if kind == "column_row" and v["member_count"] > 8:
        ctx.warn(
            "many_columns",
            "The commentary advises that one bracing frame should not brace more than 8 columns in one direction.",
        )
    return {"bracing_force": force, "force_ratio": force / v["axial_force"] if v["axial_force"] > 0 else 0.0}


register(
    Calculation(
        id=CALC_ID,
        name="Bracing force for compression members (GB 50017)",
        version="1.0.0",
        summary=(
            "Force that a brace must resist to reduce the buckling length of an axially compressed member, "
            "GB 50017 clause 7.5.1: one brace at mid-height or elsewhere, several braces along one column, or "
            "one brace line for a row of columns. Also the node bracing force of clause 7.5.2 for the lateral "
            "bracing of truss compression chords."
        ),
        keywords=(
            "GB 50017 bracing force",
            "column brace force N/60",
            "strut bracing force",
            "truss chord lateral bracing force",
            "支撑力",
            "轴心受压构件支撑",
            "柱间支撑力 N/60",
            "桁架受压弦杆支撑力",
            "减小计算长度的支撑",
        ),
        inputs=(
            Param(
                "arrangement",
                "single_brace: one brace on one column; multiple_braces: m braces at about equal spacing on one "
                "column; column_row: one brace near mid-height for a row of n columns; truss_chords: lateral "
                "bracing of the compression chords of n trusses with m longitudinal tie lines.",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
            Param(
                "axial_force",
                "Largest axial compression N of the braced member; for column_row and truss_chords the sum of "
                "the compressions that act together in all braced members.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
            ),
            Param(
                "brace_position",
                "Position of a single brace as a fraction α of the column length from one end.",
                symbol="α",
                default=0.5,
                default_reason="a brace at mid-height",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "brace_count",
                "Number m of braces along the column, or of longitudinal tie lines of the truss bracing "
                "(bracing panels minus one).",
                symbol="m",
                required=False,
                whole=True,
                hard_min=1,
                hard_max=50,
            ),
            Param(
                "member_count",
                "Number n of columns in the row, or of trusses braced.",
                symbol="n",
                required=False,
                whole=True,
                hard_min=1,
                hard_max=100,
            ),
        ),
        outputs=(
            Output("bracing_force", "Force the brace must resist at each braced point.", "kN", "F_b"),
            Output("force_ratio", "Bracing force divided by the axial force entered.", "1", "F_b/N", intermediate=True),
        ),
        formulas=(
            "one brace at mid-height: F_b1 = N/60",
            "one brace at α·l: F_b1 = N/(240·α·(1 − α))",
            "m braces: F_bm = N/(42·√(m + 1))",
            "row of n columns: F_bn = ΣN_i/60·(0.6 + 0.4/n)",
            "truss chords: F = ΣN/(42·√(m + 1))·(0.6 + 0.4/n)",
        ),
        assumptions=(
            "For several braces the spacing is equal, or differs from the average by no more than 20 %.",
            "The brace holds the member at the braced point against both translation and twist.",
        ),
        limitations=(
            "When the brace also carries other effects, combine them with the bracing force as they can "
            "actually occur together; that combination is not made here.",
            "The stiffness of the brace is not checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4401", "mechanical/G-4405", "mechanical/G-2302"),
        formula=_formula,
    )
)
