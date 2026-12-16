"""mechanical/P-210 — ASME B31.3 Chapter IX (high pressure) straight pipe wall thickness."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import MILL_TOLERANCE, OUTSIDE_DIAMETER, PRESSURE

CALC_ID = "mechanical/P-210"

B313_K304 = Source(
    title="ASME B31.3, Process Piping, Chapter IX High Pressure Piping, para. K304.1.2, straight pipe under "
    "internal pressure (eqs. 34a to 35d)",
    license_status="method_cited",
    note="The code text was not read. The outside-diameter equation t = (D − 2·c_o)/2·[1 − exp(−P/S)] is as quoted "
    "in two public engineering forum threads (eng-tips.com, 2013 and 2017), one of which attributes it to C. "
    "Becht's book on the code. That austenitic stainless steels and certain nickel alloys use the same equation "
    "with 1.155·P/S in the exponent (eq. 34c) is from a Becht Engineering article and its discussion (2015), "
    "written by a member of the code committee. The inside-diameter form and the pressure form are the same "
    "equation solved for the other variable (own algebra). Check the edition in force before relying on this.",
    url="https://becht.com/becht-blog/entry/when-should-the-high-pressure-rules-in-chapter-ix-of-asme-b31-3-be-used/",
)
LIMIT_LOAD = Source(
    title="Fully plastic (limit) pressure of a thick-walled cylinder, P = σ_y·ln(D_o/D_i) for the Tresca "
    "criterion; standard plasticity result",
    license_status="own_derivation",
    note="Shows where the logarithmic form comes from: the Chapter IX equation is the limit pressure with the "
    "allowable stress in place of yield. The factor 1.155 = 2/√3 is the ratio of the von Mises to the Tresca "
    "limit pressure, used here as extra margin.",
)

EXPONENT_FACTOR = {"general": 1.0, "austenitic_or_nickel": 1.155}


def design_thickness(pressure, stress, outside_diameter, external_allowance, factor):
    return (outside_diameter - 2.0 * external_allowance) / 2.0 * (1.0 - math.exp(-factor * pressure / stress))


def allowable_pressure(stress, outside_diameter, external_allowance, internal_allowance, wall, factor):
    outer = outside_diameter - 2.0 * external_allowance
    inner = outside_diameter - 2.0 * (wall - internal_allowance)
    return stress / factor * math.log(outer / inner)


def _formula(v, ctx):
    p, s, d = v["design_pressure"], v["allowable_stress"], v["outside_diameter"]
    co, ci = v["external_allowance"], v["internal_allowance"]
    factor = EXPONENT_FACTOR[v["material_class"]]
    if d - 2.0 * co <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the external allowance uses up the whole diameter. No "
            "result is returned.",
            hint="Check the units of external_allowance.",
        )
    t = design_thickness(p, s, d, co, factor)
    tm = t + ci + co
    out = {
        "pressure_design_thickness": t,
        "minimum_required_thickness": tm,
        "pressure_to_stress_ratio": p / s,
    }
    if tm >= d / 2.0:
        ctx.warn(
            "no_bore_left",
            "The required thickness with allowances reaches the pipe axis; no pipe of this outside diameter can "
            "carry the pressure with this allowable stress.",
        )
    wall = v["wall_thickness"]
    if wall is not None:
        if wall >= d / 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the wall thickness is half the outside diameter or "
                "more. No result is returned.",
                hint="Give the nominal wall thickness of the pipe.",
            )
        minimum_wall = wall * (1.0 - v["mill_tolerance"])
        out["minimum_wall_thickness"] = minimum_wall
        net = minimum_wall - ci - co
        if net <= 0.0:
            out["allowable_pressure"] = 0.0
            ctx.warn("insufficient_wall", "The allowances use up the whole minimum wall; nothing is left for pressure.")
        else:
            pa = allowable_pressure(s, d, co, ci, minimum_wall, factor)
            out["allowable_pressure"] = pa
            out["pressure_ratio"] = p / pa
            if tm > minimum_wall:
                ctx.warn(
                    "insufficient_wall",
                    f"The minimum wall after mill tolerance ({minimum_wall:.2f} mm) is below the required "
                    f"thickness ({tm:.2f} mm).",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="High pressure pipe wall thickness (ASME B31.3 Chapter IX)",
        version="1.0.0",
        summary=(
            "Required wall thickness of straight pipe under internal pressure by the high pressure rules of ASME "
            "B31.3 Chapter IX, t = (D − 2·c_o)/2·[1 − exp(−F·P/S)], and, for a given wall, the allowable "
            "pressure. F is 1 in general and 1.155 for austenitic stainless steels and certain nickel alloys."
        ),
        keywords=(
            "high pressure piping wall thickness",
            "B31.3 Chapter IX",
            "K304.1.2",
            "thick wall pipe design pressure",
            "high pressure tubing wall",
            "autoclave tubing pressure rating",
            "高压流体工况",
            "超高压管壁厚",
            "厚壁管设计压力",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            Param(
                "allowable_stress",
                "Allowable stress S at the design temperature from the Chapter IX table (Table K-1), which is "
                "based on two thirds of yield. Not the base code value. No default.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_class",
                "general, or austenitic_or_nickel for austenitic stainless steels and the nickel alloys with "
                "similar stress-strain behaviour, which take the factor 1.155.",
                kind="choice",
                choices=tuple(EXPONENT_FACTOR),
            ),
            Param(
                "external_allowance",
                "External allowances c_o: corrosion, erosion and external thread or groove depth. Give 0 if "
                "there are none; there is no default.",
                unit="mm",
                symbol="c_o",
                hard_min=0.0,
            ),
            Param(
                "internal_allowance",
                "Internal allowances c_i: corrosion, erosion and internal thread or groove depth. Give 0 if "
                "there are none; there is no default.",
                unit="mm",
                symbol="c_i",
                hard_min=0.0,
            ),
            Param(
                "wall_thickness",
                "Nominal wall thickness of a chosen pipe, to get its allowable pressure. Optional.",
                unit="mm",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MILL_TOLERANCE,
        ),
        outputs=(
            Output("pressure_design_thickness", "Thickness needed for pressure alone.", "mm", "t"),
            Output("minimum_required_thickness", "Thickness including allowances, t + c_i + c_o.", "mm", "t_m"),
            Output("allowable_pressure", "Allowable pressure of the given wall after mill tolerance.", "MPa", "P_a"),
            Output("pressure_ratio", "Design pressure over allowable pressure.", "1"),
            Output("minimum_wall_thickness", "Nominal wall less mill tolerance.", "mm", "T_min", intermediate=True),
            Output("pressure_to_stress_ratio", "P/S.", "1", intermediate=True),
        ),
        formulas=(
            "t = (D − 2·c_o)/2·[1 − exp(−F·P/S)]",
            "t_m = t + c_i + c_o",
            "P_a = (S/F)·ln[(D − 2·c_o)/(D − 2·(T_min − c_i))]",
            "T_min = T·(1 − u)",
        ),
        assumptions=(
            "Straight seamless pipe under internal pressure; Chapter IX has no weld joint factor below 1.",
            "F = 1 for most materials and 1.155 for austenitic stainless steels and certain nickel alloys.",
            "The same equation solved for pressure gives the allowable pressure of a given wall.",
        ),
        limitations=(
            "The equation is taken from secondary sources, not from the code text; confirm it against the "
            "edition that governs the job.",
            "Chapter IX also requires fatigue analysis and has its own rules for materials, fabrication and "
            "examination; this is the wall thickness check only.",
            "Not for external pressure, bends or components. For piping under the base code use mechanical/P-201.",
        ),
        sources=(B313_K304, LIMIT_LOAD),
        related=("mechanical/P-201", "mechanical/P-202", "mechanical/P-209"),
        formula=_formula,
    )
)
