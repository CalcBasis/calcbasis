"""mechanical/P-711 — pressure thrust at a bend, tee or dead end and the bearing area of a thrust block."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-711"
FITTINGS = ("bend", "tee_or_dead_end")

STATICS = Source(
    title="Static pressure thrust on an unrestrained fitting, and a bearing-type thrust block sized on the "
    "allowable horizontal bearing pressure of the soil",
    license_status="own_derivation",
    note="A bend that turns the pipe through θ is pushed outward along the bisector by 2·p·A·sin(θ/2); the branch "
    "of a tee, a dead end, a blank or a closed valve carries p·A. The block needs a bearing area of SF·T/q_a "
    "against undisturbed soil. The same expressions are used in AWWA M11 (thrust restraint chapter) and in the "
    "DIPRA thrust restraint guide; neither was consulted, and their tables of soil bearing strength are not "
    "reproduced here.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    if v["fitting"] == "bend":
        angle = v["bend_angle"]
        if angle is None:
            raise CalcError(
                "missing_input",
                "bend_angle is required for a bend.",
                hint="Give the angle the pipe turns through, for example 90 deg for an elbow.",
            )
        thrust = 2.0 * v["pressure"] * area * math.sin(math.radians(angle) / 2.0)
    else:
        if v["bend_angle"] is not None:
            ctx.warn("bend_angle_ignored", "bend_angle is not used for a tee or dead end; the thrust is p·A.")
        thrust = v["pressure"] * area
    bearing = v["safety_factor"] * thrust / v["allowable_bearing_pressure"]
    out = {"thrust_force": thrust, "bearing_area": bearing, "pressure_area": area}
    height = v["block_height"]
    if height is not None:
        out["block_width"] = bearing / height
        cover = v["cover_to_block_top"]
        if cover is not None and height > 0.5 * (cover + height):
            ctx.warn(
                "block_tall_for_depth",
                f"The block height ({height:g} m) is more than half the depth to its base "
                f"({cover + height:g} m). A common rule keeps it below half that depth so that the soil in front "
                "of the block can develop its bearing resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure thrust and thrust block bearing area",
        version="1.0.0",
        summary=(
            "Thrust from internal pressure on a buried bend (2·p·A·sin(θ/2)) or on a tee branch, dead end or "
            "closed valve (p·A), and the bearing area a concrete thrust block needs against the soil, "
            "A_b = SF·T/q_a. For unrestrained (gasketed) joints."
        ),
        keywords=(
            "thrust block sizing",
            "pipe bend thrust force",
            "thrust restraint",
            "dead end thrust",
            "bearing area thrust block",
            "止推墩",
            "弯头推力",
            "管道镇墩计算",
        ),
        inputs=(
            Param(
                "fitting",
                "'bend' for an elbow or deflection, 'tee_or_dead_end' for the branch of a tee, a dead end, a "
                "blank or a closed valve.",
                kind="choice",
                choices=FITTINGS,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the pipe at the joint. With gasketed joints the pressure acts on the area "
                "inside the joint seal, which is the pipe outside diameter.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Highest internal gauge pressure the fitting sees: usually the field test pressure, or working "
                "pressure plus surge if that is higher.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Angle the pipe turns through at a bend (90° for a quarter bend). Required for 'bend'.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "allowable_bearing_pressure",
                "Allowable horizontal bearing pressure of the undisturbed soil behind the block. Take it from "
                "the geotechnical report; it ranges from near zero for muck to several hundred kPa for dense "
                "gravel or shale. No default.",
                unit="kPa",
                symbol="q_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=20.0,
                soft_max=500.0,
                range_reason="below about 20 kPa the soil cannot be relied on for a bearing block and restrained "
                "joints or piles are used; above about 500 kPa the value is rock, not soil.",
            ),
            Param(
                "safety_factor",
                "Factor applied to the thrust when sizing the bearing area.",
                symbol="SF",
                default=1.5,
                default_reason="1.5 is the factor usually used for thrust block bearing area; the owner's "
                "specification governs",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "block_height",
                "Height of the bearing face of the block. Optional: when given, the width of the face is returned.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cover_to_block_top",
                "Depth from the ground surface to the top of the block. Optional: used only to check the block "
                "height against half the depth to its base.",
                unit="m",
                symbol="H_t",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("thrust_force", "Resultant pressure thrust on the fitting.", "kN", "T"),
            Output("bearing_area", "Required bearing area of the block against the soil.", "m**2", "A_b"),
            Output("block_width", "Width of the bearing face for the given height.", "m", "b"),
            Output("pressure_area", "Area the pressure acts on.", "m**2", "A", intermediate=True),
        ),
        formulas=(
            "A = π·D²/4",
            "T = 2·p·A·sin(θ/2)   (bend)",
            "T = p·A   (tee branch, dead end, closed valve)",
            "A_b = SF·T/q_a",
            "b = A_b/h",
        ),
        assumptions=(
            "The joints carry no axial force (push-on or mechanical gasketed joints), so the whole thrust goes "
            "into the block.",
            "The thrust is horizontal and the block bears on undisturbed soil at right angles to the thrust.",
            "The bearing pressure is uniform over the face of the block.",
        ),
        limitations=(
            "The momentum term ρ·A·v² is left out; at waterworks velocities it is a few percent of the pressure "
            "thrust at most.",
            "Reducers (thrust p·(A₁ − A₂)), wyes and vertical bends are not covered. A downward-pointing "
            "vertical bend needs a gravity block or restrained joints, not a bearing block.",
            "Does not design the concrete, or restrained joint lengths as an alternative to blocks.",
            "Welded, flanged or fused pipe carries the thrust in the pipe wall and needs no block; see "
            "mechanical/P-603 for the end thrust.",
        ),
        sources=(STATICS,),
        related=("mechanical/P-603", "mechanical/P-227", "mechanical/P-502"),
        formula=_formula,
    )
)
