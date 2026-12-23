"""mechanical/D-1203 — boiling point of a solution from two known points (Dühring's rule)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EARLE, IF97, NPTEL_EVAPORATOR_DESIGN, boiling_temperature, one_of, positive

CALC_ID = "mechanical/D-1203"


def _formula(v, ctx):
    a, b = v["water_boiling_point_1"], v["water_boiling_point_2"]
    ta, tb = v["solution_boiling_point_1"], v["solution_boiling_point_2"]
    if abs(a - b) < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two known points must lie at least 1 °C apart.",
            hint="Take two pressures that enclose the pressure you need.",
        )
    slope = (tb - ta) / (b - a)
    if slope <= 0.0 or ta < a or tb < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a solution boils above water at the same pressure, and hotter at a higher pressure.",
            hint="Check whether the temperatures of water and solution were swapped.",
        )
    if one_of(CALC_ID, v, ("water_boiling_point", "absolute_pressure")) == "absolute_pressure":
        water = boiling_temperature(CALC_ID, v["absolute_pressure"])
    else:
        water = v["water_boiling_point"]
    solution = ta + slope * (water - a)
    if not min(a, b) - 0.25 * abs(a - b) <= water <= max(a, b) + 0.25 * abs(a - b):
        ctx.warn("extrapolated", "The point lies well outside the two known ones; the line is less certain there.")
    if solution < water:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the line falls below the boiling point of water. No result is returned.",
            hint="The point is too far from the two known ones.",
        )
    return {
        "solution_boiling_point": solution,
        "boiling_point_rise": solution - water,
        "water_temperature": water,
        "slope": slope,
        "intercept": ta - slope * a,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boiling point of a solution by Dühring's rule",
        version="1.0.0",
        summary=(
            "Boiling point of a solution at any pressure from two known points: the boiling point of the solution "
            "is a straight line over that of water at the same pressure. Gives the boiling point rise for an "
            "evaporator."
        ),
        keywords=(
            "Duhring rule",
            "Dühring plot",
            "boiling point elevation",
            "boiling point rise",
            "solution boiling point at vacuum",
            "NaOH boiling point",
            "evaporator boiling point",
            "杜林规则",
            "杜林线",
            "沸点升高",
            "溶液沸点",
            "真空下沸点",
        ),
        inputs=(
            Param(
                "water_boiling_point_1",
                "Boiling point of water at the first known pressure.",
                unit="degC",
                symbol="t_w1",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "solution_boiling_point_1",
                "Boiling point of the solution at the same pressure.",
                unit="degC",
                symbol="t_s1",
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "water_boiling_point_2",
                "Boiling point of water at the second known pressure.",
                unit="degC",
                symbol="t_w2",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "solution_boiling_point_2",
                "Boiling point of the solution at the second pressure.",
                unit="degC",
                symbol="t_s2",
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "water_boiling_point",
                "Boiling point of water at the pressure wanted. Give this or the pressure.",
                unit="degC",
                symbol="t_wg",
                required=False,
                hard_min=0.0,
                hard_max=340.0,
            ),
            positive("absolute_pressure", "Absolute pressure over the solution.", "kPa", "p", required=False),
        ),
        outputs=(
            Output("solution_boiling_point", "Boiling point of the solution.", "degC", "t_s"),
            Output("boiling_point_rise", "Boiling point of the solution above that of water.", "delta_degC", "Δt_b"),
            Output("water_temperature", "Boiling point of water at this pressure.", "degC", "t_w"),
            Output("slope", "Slope of the line.", "1", "m_d"),
            Output("intercept", "Solution temperature where the line meets water at 0 °C.", "degC", "t_0"),
        ),
        formulas=(
            "m_d = (t_s2 − t_s1)/(t_w2 − t_w1)",
            "t_0 = t_s1 − m_d·t_w1",
            "t_s = t_0 + m_d·t_w, t_w: boiling point of water at p",
            "Δt_b = t_s − t_w",
        ),
        assumptions=(("The solution keeps its concentration; each concentration has its own line."),),
        limitations=(("The rule is an observation, not a law. Take points close to the pressure you need."),),
        sources=(
            EARLE,
            NPTEL_EVAPORATOR_DESIGN,
            IF97,
        ),
        related=(
            "mechanical/D-1204",
            "mechanical/D-1205",
            "mechanical/D-2001",
        ),
        formula=_formula,
    )
)
