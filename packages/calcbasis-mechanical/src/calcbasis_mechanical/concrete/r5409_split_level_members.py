"""mechanical/R-5409 — Columns and walls at a split level (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    cube,
    gb55008,
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5409"


def _formula(v, ctx):
    quake = v["seismic"] == "yes"
    size = v["size"]
    if cube(v["concrete"]) < 30.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: members at a split level need C30 or better.", hint="Choose a higher grade."
        )
    result, uses = {}, []
    if v["member"] == "column":
        if quake:
            result["least_size"] = 600.0
            uses.append(600.0 / size)
        given = [v[name] for name in ("gravity_effect", "horizontal_effect", "strength")]
        if any(value is not None for value in given):
            if any(value is None for value in given):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the check in a moderate earthquake needs gravity_effect, horizontal_effect and strength.",
                    hint="Give the three of them, all as moments or all as forces.",
                )
            if not quake:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the earthquake effects need seismic: yes.",
                    hint="Leave them out without earthquake design.",
                )
            total = given[0] + given[1] + 0.4 * v["vertical_effect"]
            result["total_effect"] = total
            uses.append(total / given[2])
    else:
        least, ratio = (250.0, 0.5) if quake else (200.0, 0.3)
        need = ratio / 100.0 * size * 1000.0
        result |= {"least_size": least, "least_ratio": ratio, "least_bars": need}
        uses.append(least / size)
        for name in ("horizontal_bars", "vertical_bars"):
            if v[name] is not None:
                uses.append(need / v[name])
        ctx.warn("cross_wall", "The wall also needs a wall or a pier at a right angle to it, 10.4.6.")
    if uses:
        result["utilization"] = 100.0 * max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("too_weak", "The member does not meet the rules for a split level.")
    if quake:
        ctx.warn("grade_up", "Take the seismic grade one step higher than for the rest of the building.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Columns and walls at a split level (JGJ 3)",
        version="1.0.0",
        summary="Least size and bars of the columns and walls where the floors of a tall building change their level, and the strength of the column in a moderate earthquake, to JGJ 3, 10.4.4 to 10.4.6.",
        keywords=(
            "split level",
            "staggered floors",
            "tall building",
            "column",
            "wall",
            "moderate earthquake",
            "JGJ 3",
            "错层",
            "错层结构",
            "错层处框架柱",
            "错层处剪力墙",
            "中震",
        ),
        inputs=(
            Param("member", "Member at the split level.", kind="choice", choices=("column", "wall")),
            Param("seismic", "yes: designed for earthquakes.", kind="choice", choices=("yes", "no")),
            CONCRETE_GRADE,
            positive("size", "Depth of the column section, or thickness of the wall.", "mm", "h"),
            positive("horizontal_bars", "Horizontal bars of the wall, all layers, per metre.", "mm**2/m", "a_h", False),
            positive("vertical_bars", "Vertical bars of the wall, all layers, per metre.", "mm**2/m", "a_v", False),
            not_negative("gravity_effect", "Column: moment from the gravity loads.", "kN*m", "S_GE", False),
            not_negative(
                "horizontal_effect",
                "Column: characteristic moment from the horizontal moderate earthquake, without the factors for the seismic grade.",
                "kN*m",
                "S_Eh",
                False,
            ),
            Param(
                "vertical_effect",
                "Column: characteristic moment from the vertical moderate earthquake.",
                unit="kN*m",
                symbol="S_Ev",
                default=0.0,
                default_reason="no vertical earthquake",
                hard_min=0.0,
            ),
            positive(
                "strength",
                "Column: moment strength with the characteristic strengths of the materials, for the same axial force.",
                "kN*m",
                "R_k",
                False,
            ),
        ),
        outputs=(
            Output("least_size", "Least depth of the column or thickness of the wall.", "mm", "h_min"),
            Output("least_ratio", "Least ratio of the wall bars in each direction.", "percent", "ρ_min"),
            Output("least_bars", "Least area of the wall bars in each direction.", "mm**2/m", "a_min"),
            Output("total_effect", "Moment in a moderate earthquake.", "kN*m", "S"),
            Output("utilization", "The worst of the checks.", "percent", "η"),
        ),
        formulas=(
            "column, earthquakes: h_min = 600 mm, C30 or better, close links over the whole height",
            "S = S_GE + S_Eh + 0.4·S_Ev ≤ R_k",
            "wall: h_min = 200 mm, or 250 mm for earthquakes",
            "wall: ρ_min = 0.3 %, or 0.5 % for earthquakes; a_min = ρ_min·h",
        ),
        assumptions=("The largest effects are added, although they do not always act at the same time.",),
        limitations=(
            SCOPE_WALL,
            "The page checks the walls that the floors push out of their plane at the step.",
            "Check the bending with axial force and the shear of the members with the usual pages.",
        ),
        sources=(
            jgj3("10.4.4 to 10.4.6 and 3.11.3, Expression (3.11.3-2)", "Size, bars and strength."),
            gb55008("4.4.13", "The rules that replaced a part of JGJ 3."),
        ),
        related=(
            "mechanical/R-4101",
            "mechanical/R-5105",
            "mechanical/R-4303",
        ),
        formula=_formula,
    )
)
