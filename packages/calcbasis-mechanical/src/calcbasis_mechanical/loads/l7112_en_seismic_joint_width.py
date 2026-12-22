"""mechanical/L-7112 — seismic joint between buildings, EN 1998-1 4.4.2.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7112"


def _formula(v, ctx):
    q1 = v["displacement_behaviour_factor"]
    first = q1 * v["elastic_displacement"]
    out = {"own_displacement": first}
    if v["situation"] == "same_property":
        if v["neighbour_displacement"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: situation same_property needs neighbour_displacement.",
                hint="Largest horizontal displacement d_s = q_d d_e of the other unit at the same level.",
            )
        gap = math.hypot(first, v["neighbour_displacement"])
    else:
        gap = first
    if v["floors_aligned"] == "yes":
        gap *= 0.7
    out["minimum_distance"] = gap
    if v["provided_distance"] is not None:
        out["utilization"] = gap / v["provided_distance"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("joint_too_narrow", "The distance provided is smaller than the minimum of 4.4.2.7.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic joint width between buildings (EN 1998-1)",
        version="1.0.0",
        summary="Minimum distance against earthquake pounding by EN 1998-1 4.4.2.7: the SRSS of the displacements of two units of one property, or the building's own displacement to the property line, with the factor 0.7 for aligned floors.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "seismic joint",
            "pounding",
            "building separation",
            "seismic gap",
            "欧标抗震缝",
            "欧标防震缝宽度",
            "建筑碰撞间距",
        ),
        inputs=(
            Param(
                "elastic_displacement",
                "Largest horizontal displacement of the building at the level, from the linear analysis with the design spectrum.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
            ),
            Param(
                "displacement_behaviour_factor",
                "Displacement behaviour factor, equal to q unless otherwise specified. Use 1 if the displacement is already d_s.",
                symbol="q_d",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "situation",
                "same_property: units of one property; property_line: distance to the property line.",
                kind="choice",
                choices=("same_property", "property_line"),
            ),
            Param(
                "neighbour_displacement",
                "Displacement d_s of the other unit at the same level, for same_property.",
                unit="mm",
                symbol="d_s2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "floors_aligned",
                "Whether the floors of both units are at the same elevations.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Without the reduction, on the safe side.",
            ),
            Param(
                "provided_distance",
                "Distance provided.",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("minimum_distance", "Minimum distance.", "mm", "w_min"),
            Output("own_displacement", "Design displacement of the building.", "mm", "d_s"),
            Output("utilization", "Minimum distance over the distance provided.", "1", "w_min/w"),
        ),
        formulas=(
            "d_s = q_d d_e",
            "w_min = √(d_s² + d_s2²) (one property), d_s (to the property line)",
            "w_min multiplied by 0.7 when the floors are aligned",
        ),
        assumptions=("The displacements include torsion.",),
        limitations=("Check the level where the units can touch, usually the top of the lower one.",),
        sources=(
            en1998_1(
                "4.4.2.7(2) and (3); 4.3.4(1), expression (4.23)", "SRSS of the displacements; reduction factor 0.7."
            ),
        ),
        related=(
            "mechanical/L-7111",
            "mechanical/L-7105",
            "mechanical/L-8114",
        ),
        formula=_formula,
    )
)
