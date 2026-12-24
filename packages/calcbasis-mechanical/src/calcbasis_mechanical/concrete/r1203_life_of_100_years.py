"""mechanical/R-1203 — Concrete for a design life of 100 years (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    cube,
    gb50010,
    gb55008,
)

CALC_ID = "mechanical/R-1203"


def _formula(v, ctx):
    grade = cube(v["concrete"])
    least = 40.0 if v["member"] == "prestressed" else 30.0
    base = 15.0 if v["surface"] == "slab_wall" else 20.0
    if grade <= 25.0:
        base += 5.0
    cover = 1.4 * base
    if v["bar_diameter"] is not None:
        cover = max(cover, v["bar_diameter"])
    result = {
        "least_grade": least,
        "least_cover": cover,
        "largest_chloride": 0.06,
        "grade_utilization": 100.0 * least / grade,
    }
    if grade < least:
        ctx.warn("grade_too_low", "The concrete grade is too low for 100 years.")
    if v["cover"] is not None:
        result["cover_utilization"] = 100.0 * cover / v["cover"]
        if v["cover"] < cover * (1.0 - 1e-9):
            ctx.warn(
                "cover_too_small",
                "The cover is too small for 100 years. The code allows less only with a lasting protection of the surface.",
            )
    if v["chloride"] is not None:
        result["chloride_utilization"] = 100.0 * v["chloride"] / 0.06
        if v["chloride"] > 0.06 * (1.0 + 1e-9):
            ctx.warn("too_much_chloride", "The concrete holds too much chloride.")
    if v["aggregate_reacts"] == "yes":
        result["largest_alkali"] = 3.0
        if v["alkali"] is not None:
            result["alkali_utilization"] = 100.0 * v["alkali"] / 3.0
            if v["alkali"] > 3.0 * (1.0 + 1e-9):
                ctx.warn("too_much_alkali", "The concrete holds too much alkali for this aggregate.")
        else:
            ctx.warn(
                "alkali_unknown",
                "The aggregate reacts with alkali. Enter the alkali content of the concrete to check it.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete for a design life of 100 years (GB/T 50010)",
        version="1.0.0",
        summary="Checks grade, cover, chloride and alkali of concrete in environment class 1 for a design life of 100 years, to GB/T 50010, 3.5.5 and 8.2.1.",
        keywords=(
            "durability",
            "design life",
            "100 years",
            "cover",
            "chloride content",
            "alkali content",
            "GB 50010",
            "耐久性",
            "100年使用年限",
            "保护层厚度",
            "氯离子含量",
            "碱含量",
            "一类环境",
        ),
        inputs=(
            Param(
                "member", "reinforced or prestressed concrete.", kind="choice", choices=("reinforced", "prestressed")
            ),
            Param(
                "surface",
                "slab_wall: slabs, walls and shells. beam_column: beams, columns and bars.",
                kind="choice",
                choices=("slab_wall", "beam_column"),
            ),
            CONCRETE_GRADE,
            positive("cover", "Cover of the outermost bars, stirrups included.", "mm", "c", False),
            positive(
                "bar_diameter",
                "Diameter of the main bars, if the cover of these bars is the same or smaller.",
                "mm",
                "d",
                False,
            ),
            not_negative("chloride", "Chloride in the concrete over the mass of the binder.", "percent", "w_Cl", False),
            Param(
                "aggregate_reacts",
                "Does the aggregate react with alkali?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the code asks for aggregate that does not react where possible",
            ),
            not_negative("alkali", "Alkali in one cubic metre of concrete.", "kg/m**3", "w_a", False),
        ),
        outputs=(
            Output("least_grade", "Lowest cube strength grade.", "1", "C_min"),
            Output("least_cover", "Smallest cover of the outermost bars.", "mm", "c_min"),
            Output("largest_chloride", "Largest chloride content.", "percent", "w_Clmax"),
            Output("largest_alkali", "Largest alkali content, for aggregate that reacts.", "kg/m**3", "w_amax"),
            Output("grade_utilization", "Lowest grade over the grade.", "percent", "η_C"),
            Output("cover_utilization", "Smallest cover over the cover.", "percent", "η_c"),
            Output("chloride_utilization", "Chloride over its limit.", "percent", "η_Cl"),
            Output("alkali_utilization", "Alkali over its limit.", "percent", "η_a"),
        ),
        formulas=(
            "C_min = 30 for reinforced and 40 for prestressed concrete",
            "c_min = 1.4·c_50, not below the bar diameter d",
            "c_50 = 15 mm for slabs and walls, 20 mm for beams and columns, 5 mm more up to C25",
            "w_Clmax = 0.06 %, w_amax = 3.0 kg/m³",
        ),
        assumptions=("Environment class 1: dry rooms, or members that are always under water that does not attack.",),
        limitations=(
            SCOPE,
            "For class 2 and 3 the code asks for special measures for 100 years and gives no numbers (3.5.6).",
            "The mandatory code GB 55008-2021 also asks for higher grades than for 50 years, but gives no numbers for this.",
            "The building also needs regular checks and repair during its life.",
        ),
        sources=(
            gb50010("3.5.5", "Grade, chloride and alkali for 100 years."),
            gb50010("8.2.1", "Cover for 50 years and the factor 1.4."),
            gb55008("2.0.2", "Higher grades for a life above 50 years."),
        ),
        related=(
            "mechanical/R-1301",
            "mechanical/C-1401",
        ),
        formula=_formula,
    )
)
