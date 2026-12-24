"""mechanical/C-7105 — Pile cap as a truss: ties and struts for 2, 3 or 4 piles."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import en1992
from ._gb import SCOPE_FREE as SCOPE
from ._gb import positive
from ._pile_cap import cap_layout, truss

CALC_ID = "mechanical/C-7105"


def _formula(v, ctx):
    count, along, across, column = cap_layout(v, CALC_ID)
    if count == 3 and column[0] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the size of the column does not count for three piles.",
            hint="Leave column_x out. The struts then start at the centre of the column.",
        )
    forces = truss(count, along, across, v["load"], v["truss_depth"] / 1000.0, column)
    if forces["angle"] < 45.0 * (1.0 - 1e-9):
        ctx.warn(
            "flat_struts",
            f"The struts rise at {forces['angle']:.3g} degrees only. The cap then acts more like a slab: make it higher, or check bending and shear (C-7001, C-7006).",
        )
    result = {
        "tie_force": forces["tie"],
        "strut_force": forces["strut"],
        "strut_angle": forces["angle"],
        "pile_load": forces["pile_load"],
        "push": forces["push"],
        "reach": forces["reach"],
    }
    if count == 4:
        result["tie_force_across"] = forces["tie_across"]
    if v["tie_strength"] is not None:
        result["tie_steel"] = forces["tie"] * 1000.0 / v["tie_strength"]
        if count == 4:
            result["tie_steel_across"] = forces["tie_across"] * 1000.0 / v["tie_strength"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap as a truss: ties and struts for 2, 3 or 4 piles",
        version="1.0.0",
        summary="Forces in the ties and struts of a pile cap on two, three or four piles, when the load of the column goes straight to the piles through sloping struts.",
        keywords=(
            "strut and tie",
            "truss model",
            "pile cap",
            "tie force",
            "strut force",
            "two-pile cap",
            "three-pile cap",
            "four-pile cap",
            "拉压杆模型",
            "桩承台",
            "撑杆系杆",
            "空间桁架",
            "两桩承台",
            "三桩承台",
            "四桩承台",
            "拉杆力",
        ),
        inputs=(
            positive("load", "Design load of the column. It stands in the middle of the piles.", "kN", "N"),
            Param(
                "pile_count",
                "Number of piles: two in a row, three at equal distances, or four in a rectangle.",
                kind="choice",
                choices=("two", "three", "four"),
            ),
            positive("spacing", "Distance between the centres of the piles. For four piles, along x.", "m", "s_x"),
            positive(
                "spacing_across",
                "Distance between the piles along y, for four piles. Leave out when it is the same.",
                "m",
                "s_y",
                False,
            ),
            positive(
                "truss_depth",
                "Height of the truss, from the ties to the node below the column. About 0.9 of the effective depth.",
                "mm",
                "z",
            ),
            positive(
                "column_x",
                "Side of the column along x. The struts then start at its quarter points. Leave out to start them at the centre, on the safe side.",
                "m",
                "c_x",
                False,
            ),
            positive("column_y", "Side of the column along y. Leave out for a square column.", "m", "c_y", False),
            positive("tie_strength", "Design strength of the ties, to find their steel.", "MPa", "f_yd", False),
        ),
        outputs=(
            Output("tie_force", "Force in each tie along x. For three piles in each of the three ties.", "kN", "T_x"),
            Output("tie_force_across", "Force in each tie along y, for four piles.", "kN", "T_y"),
            Output("tie_steel", "Steel of each tie along x.", "mm**2", "A_x"),
            Output("tie_steel_across", "Steel of each tie along y.", "mm**2", "A_y"),
            Output("strut_force", "Force in each strut.", "kN", "S"),
            Output("strut_angle", "Angle of the struts above the ground.", "deg", "θ"),
            Output("pile_load", "Load of each pile.", "kN", "P"),
            Output("push", "Force that pushes each pile head outward.", "kN", "H"),
            Output("reach", "Distance from the foot to the top of the strut, seen from above.", "m", "L_h"),
        ),
        formulas=(
            "L_h = √((s_x/2 − c_x/4)² + (s_y/2 − c_y/4)²) for four piles",
            "two piles: L_h = s_x/2 − c_x/4; three piles: L_h = s_x/√3",
            "P = N/n, S = √(P² + H²), H = P·L_h/z, θ = arctan(z/L_h)",
            "two piles: T_x = H",
            "three piles: T_x = H/√3",
            "four piles: T_x = P·(s_x/2 − c_x/4)/z, T_y = P·(s_y/2 − c_y/4)/z",
            "A_x = T_x/f_yd, A_y = T_y/f_yd",
        ),
        assumptions=(
            "All piles carry the same load. For four piles there are two ties along x and two along y, from pile to pile.",
            "The ties lie above the piles, between their centres.",
        ),
        limitations=(
            SCOPE,
            "The forces come from the balance at the pile heads and below the column alone.",
            "The concrete of the struts and nodes is not checked here. See C-7102 for EN 1992-1-1.",
            "The ties need their full strength at the piles, so anchor the bars beyond them.",
            "A moment in the column makes the pile loads different. This simple truss does not cover that.",
        ),
        sources=(
            en1992("6.5.1, 9.8.1", "Allows trusses for pile caps, with the steel between the tops of the piles."),
        ),
        related=(
            "mechanical/C-7102",
            "mechanical/C-7008",
            "mechanical/C-7002",
            "mechanical/C-7001",
        ),
        formula=_formula,
    )
)
