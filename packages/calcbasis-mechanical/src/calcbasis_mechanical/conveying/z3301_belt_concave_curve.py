"""mechanical/Z-3301 — least radius of a concave vertical curve of a belt conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BELT_KIND,
    BELT_WIDTH,
    LOWEST_TENSION,
    MODULUS,
    RATED_TENSION,
    TROUGH_ANGLE,
    TROUGH_STRAIN,
    G,
    belt_code,
    modulus_of,
    scope_error,
)

CALC_ID = "mechanical/Z-3301"


def _formula(v, ctx):
    width, high = v["belt_width"] / 1000.0, v["curve_tension"]
    low = high if v["low_tension"] is None else v["low_tension"]
    if low > high:
        raise CalcError("invalid_value", f"{CALC_ID}: low_tension is above curve_tension.", hint="Swap them.")
    if high >= v["rated_tension"]:
        raise scope_error(CALC_ID, "the tension at the curve reaches the rated tension.", "Use a stronger belt.")
    if low <= LOWEST_TENSION:
        raise scope_error(CALC_ID, "the code wants more than 4.5 kN/m at the curve.", "Raise the take-up weight.")
    stretch = width * modulus_of(CALC_ID, v, ctx) * math.sin(math.radians(v["trough_angle"]))
    weight = (v["belt_mass"] + v["line_load"]) * G * math.cos(math.radians(v["steepest_slope"]))
    lift = 1000.0 * high * width / weight
    edge = stretch / (4.5 * (low - LOWEST_TENSION))
    centre = stretch / (9.0 * (v["rated_tension"] - high))
    radius = max(lift, edge, centre, 45.0)
    out = {"needed_radius": radius, "lift_radius": lift, "edge_radius": edge, "centre_radius": centre}
    if v["slope_change"] is not None:
        half = math.radians(v["slope_change"]) / 2.0
        out["curve_length"] = 2.0 * radius * half
        out["tangent_length"] = radius * math.tan(half)
        out["offset"] = radius * (1.0 / math.cos(half) - 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least radius of a concave vertical curve of a belt conveyor",
        version="1.0.0",
        summary="Radius at which the belt does not lift off the idlers, empty or loaded, the edges keep their tension and the middle is not overstressed, with the length and offset of the curve.",
        keywords=(
            "concave curve radius",
            "belt lift off",
            "vertical curve",
            "conveyor curve",
            "edge buckling",
            "凹弧段半径",
            "飘带",
            "竖曲线",
            "带边起皱",
            "凹形曲线",
        ),
        inputs=(
            BELT_WIDTH,
            TROUGH_ANGLE,
            RATED_TENSION,
            BELT_KIND,
            MODULUS,
            Param(
                "curve_tension",
                "Belt tension at the curve per width, highest case, for example loaded up to the start of the curve or in start.",
                unit="kN/m",
                symbol="T_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "low_tension",
                "Lowest tension at the curve per width, for the edges.",
                unit="kN/m",
                symbol="T_cl",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_mass",
                "Mass of the belt per metre.",
                unit="kg/m",
                symbol="m_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load",
                "Material per metre on the curve in the same case; 0 for an empty curve.",
                unit="kg/m",
                symbol="m_G",
                required=False,
                default=0.0,
                default_reason="empty curve, the worst case",
                hard_min=0.0,
            ),
            Param(
                "steepest_slope",
                "Steepest slope in the curve.",
                unit="deg",
                symbol="δ_2",
                required=False,
                default=0.0,
                default_reason="cosine not counted, as in the code",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "slope_change",
                "Change of the slope over the curve, for its length.",
                unit="deg",
                symbol="Δδ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
        ),
        outputs=(
            Output("needed_radius", "Largest of the radii below and 45 m.", "m", "R_c"),
            Output("lift_radius", "Radius against lifting off.", "m", "R_l"),
            Output("edge_radius", "Radius for enough tension at the edges.", "m", "R_e"),
            Output("centre_radius", "Radius against overstress in the middle.", "m", "R_m"),
            Output("curve_length", "Length of the arc.", "m", "L_c"),
            Output("tangent_length", "From the start of the arc to the point where the two lines meet.", "m", "Z"),
            Output("offset", "Distance of the arc from this point.", "m", "y_c"),
        ),
        formulas=(
            "R_l = 1000·T_c·B/((m_B + m_G)·g·cos δ_2)",
            "R_e = B·E·sin λ/(4.5·(T_cl − 4.5 kN/m))",
            "R_m = B·E·sin λ/(9·(T_m − T_c))",
            "R_c = max(R_l, R_e, R_m, 45 m)",
            "L_c = R_c·Δδ, Z = R_c·tan(Δδ/2), y_c = R_c·(1/cos(Δδ/2) − 1)",
        ),
        assumptions=(
            "Three equal rollers.",
            "The belt lies as a circular arc; its own weight holds it down.",
        ),
        limitations=(
            "Check the start as well: the empty belt on the curve with the load just before it lifts most easily.",
            "Hold-down pulleys can stand in for the radius only for the empty belt.",
        ),
        sources=(
            belt_code(
                "Clause 8.9.3 and annex G, equations 40 to 46",
                "Read for the three conditions, the least radius of 45 m and the typical modulus of the belts.",
            ),
            TROUGH_STRAIN,
        ),
        related=(
            "mechanical/Z-3303",
            "mechanical/Z-3305",
            "mechanical/Z-3001",
            "mechanical/Z-3102",
        ),
        formula=_formula,
    )
)
