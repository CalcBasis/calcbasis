"""mechanical/P-202 — maximum allowable internal pressure of an existing straight pipe, ASME B31.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from .p201_b313_wall_thickness import (
    ALLOWABLE,
    ALLOWANCES,
    B313_304,
    COEFFICIENT_Y,
    MILL_TOLERANCE,
    OUTSIDE_DIAMETER,
    QUALITY,
    WELD_REDUCTION,
)

CALC_ID = "mechanical/P-202"


def _formula(v, ctx):
    od, s, e, w, y = (
        v["outside_diameter"],
        v["allowable_stress"],
        v["quality_factor"],
        v["weld_strength_reduction"],
        v["coefficient_y"],
    )
    t = v["nominal_thickness"] * (1.0 - v["mill_tolerance"]) - v["allowances"]
    if t <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: after the mill tolerance and allowances no wall is left "
            f"for pressure ({t:.2f} mm). No result is returned.",
            hint="Check the nominal thickness and the allowances.",
        )
    if t >= od / 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the available thickness ({t:.2f} mm) is not less than "
            f"D/6 ({od / 6.0:.2f} mm), outside the thin-wall equation. No result is returned.",
            hint="Use mechanical/P-209 (Lamé thick-cylinder stresses) as a starting point.",
        )
    p = 2.0 * s * e * w * t / (od - 2.0 * t * y)
    if p / (s * e) > 0.385:
        ctx.warn(
            "high_pressure_ratio",
            f"P/(S·E) = {p / (s * e):.3f} is above 0.385; the code asks for special consideration in this range.",
        )
    return {"maximum_allowable_pressure": p, "available_thickness": t}


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 maximum allowable pressure of a pipe",
        version="1.0.0",
        summary=(
            "Maximum allowable internal pressure of an existing straight pipe by the ASME B31.3 wall thickness "
            "equation solved for pressure, P = 2·S·E·W·t/(D − 2·t·Y), where t is the nominal wall less the mill "
            "under-tolerance and the corrosion and other allowances."
        ),
        keywords=(
            "MAWP pipe",
            "maximum allowable working pressure",
            "pipe pressure rating",
            "B31.3 pressure from thickness",
            "管道最大允许工作压力",
            "反算压力",
            "管子承压能力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "nominal_thickness",
                "Nominal wall thickness of the pipe (mechanical/P-101), or a measured thickness with "
                "mill_tolerance set to 0.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            WELD_REDUCTION,
            COEFFICIENT_Y,
            MILL_TOLERANCE,
        ),
        outputs=(
            Output("maximum_allowable_pressure", "Maximum allowable internal gauge pressure.", "MPa", "P"),
            Output("available_thickness", "Wall available for pressure, T·(1 − u) − c.", "mm", "t"),
        ),
        formulas=(
            "t = T·(1 − u) − c",
            "P = 2·S·E·W·t/(D − 2·t·Y)",
        ),
        assumptions=(
            "Internal pressure only, t < D/6.",
            "The straight pipe governs; fittings, flanges, branches and valves have their own ratings.",
        ),
        limitations=(
            "The pressure rating of a line is the lowest of all its components, not of the pipe alone.",
            "Not a fitness-for-service assessment of corroded pipe.",
            "Equation restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_304,),
        related=("mechanical/P-201", "mechanical/P-126", "mechanical/P-208"),
        formula=_formula,
    )
)
