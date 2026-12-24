"""mechanical/R-5501 — Wall with little or no steel, and least steel of walls (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-5501"


def _formula(v, ctx):
    f, thick, length = v["concrete_strength"], v["thickness"], v["length"]
    check_range("en1992", f, None, CALC_ID)
    clear = v["clear_height"] * 1e3
    held, apart = v["held_edges"], v["restraint_distance"]
    if held in ("three", "four"):
        if apart is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a wall held on {held} edges needs restraint_distance.",
                hint="Four edges: distance of the two cross walls. Three edges: from the cross wall to the free edge.",
            )
        apart = apart * 1e3
    if held == "two":
        beta = 1.0
    elif held == "cantilever":
        beta = 2.0
    elif held == "three":
        beta = 1.0 / (1.0 + (clear / (3.0 * apart)) ** 2)
    else:
        beta = 1.0 / (1.0 + (clear / apart) ** 2) if apart >= clear else apart / (2.0 * clear)
    if v["rigid_ends"] == "yes":
        if held == "cantilever":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a wall that is free at the top has no rigid end there.",
                hint="Set rigid_ends to no.",
            )
        beta *= 0.85
    free = beta * clear
    if free / thick > 25.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too slender. The effective height may be at most 25 times the thickness.",
            hint="Make the wall thicker, or design it as a reinforced wall with second-order effects.",
        )
    if held == "cantilever":
        ctx.warn(
            "not_braced",
            "The formula is for braced walls. A wall that is free at the top is braced only if something else keeps it from swaying.",
        )
    extra = free / 400.0 if v["extra_eccentricity"] is None else v["extra_eccentricity"]
    total = v["eccentricity"] + extra
    inside = 1.0 - 2.0 * total / thick
    share = min(1.14 * inside - 0.02 * free / thick, inside)
    if share <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load lies too far off the middle of the wall.",
            hint="A plain wall cannot carry it. Reinforce the wall or move the load.",
        )
    design = v["plain_factor"] * f / v["concrete_factor"]
    strength = share * length * thick * design
    gross = thick * 1000.0
    upright = 0.002 * gross if v["vertical_steel"] is None else v["vertical_steel"]
    result = {
        "capacity": strength / 1e3,
        "eccentricity_factor": share,
        "effective_height": free / 1e3,
        "height_factor": beta,
        "slenderness": free / thick * math.sqrt(12.0),
        "total_eccentricity": total,
        "design_strength": design,
        "least_vertical": 0.002 * gross,
        "largest_vertical": 0.04 * gross,
        "least_horizontal": max(0.25 * upright, 0.001 * gross),
        "vertical_spacing": min(3.0 * thick, 400.0),
        "horizontal_spacing": 400.0,
    }
    if v["axial_force"] is not None:
        result["utilization"] = 100.0 * v["axial_force"] * 1e3 / strength
        if v["axial_force"] * 1e3 > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The axial force is above the strength of the wall.")
    if v["vertical_steel"] is not None:
        if upright < 0.002 * gross * (1.0 - 1e-9):
            ctx.warn(
                "little_steel",
                "The upright bars are below the least steel of a reinforced wall, so treat the wall as plain concrete.",
            )
        elif upright > 0.04 * gross * (1.0 + 1e-9):
            ctx.warn("much_steel", "The upright bars are above the largest steel. Only laps may have twice as much.")
        elif upright > 0.02 * gross * (1.0 + 1e-9):
            ctx.warn("links_needed", "Above 2 % of upright bars the wall needs links as a column.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall with little or no steel, and least steel of walls (EN 1992-1-1)",
        version="1.0.0",
        summary="Axial strength of a braced plain or lightly reinforced concrete wall by the simplified method of EN 1992-1-1, 12.6.5, and the limits for the steel of reinforced walls by 9.6.",
        keywords=(
            "plain concrete wall",
            "lightly reinforced wall",
            "effective height of wall",
            "wall reinforcement",
            "minimum steel",
            "EN 1992",
            "Eurocode 2",
            "素混凝土墙",
            "墙计算高度",
            "墙体最小配筋",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "h_w"),
            positive("length", "Length of the wall that carries the force.", "mm", "b_w"),
            positive("clear_height", "Clear height of the wall.", "m", "l_w"),
            Param(
                "held_edges",
                "Edges that are held against moving sideways. two: top and bottom. three: also one upright edge. four: also both upright edges. cantilever: the bottom alone.",
                kind="choice",
                choices=("two", "three", "four", "cantilever"),
                default="two",
                default_reason="the safe choice in a braced building",
            ),
            positive(
                "restraint_distance",
                "Four edges: distance between the cross walls. Three edges: from the cross wall to the free edge.",
                "m",
                "b",
                False,
            ),
            Param(
                "rigid_ends",
                "yes: top and bottom are cast with the slabs and reinforced, so that the slabs take the end moments in full.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the safe choice",
            ),
            zero(
                "eccentricity",
                "Eccentricity of the load from the design, with the moments from the floors and the wind.",
                "mm",
                "e_0",
                "a load in the middle of the wall",
            ),
            not_negative(
                "extra_eccentricity",
                "Extra eccentricity for a wall that is not quite straight. Left out: effective height over 400 (5.2 (9)).",
                "mm",
                "e_i",
                False,
            ),
            CYLINDER,
            Param(
                "plain_factor",
                "Factor α_cc,pl for concrete without steel. The National Annex may set another value.",
                unit="1",
                symbol="α_pl",
                default=0.8,
                default_reason="the value that EN 1992-1-1 recommends (12.3.1)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            SAFETY,
            not_negative("axial_force", "Design axial force on this length.", "kN", "N_Ed", False),
            not_negative(
                "vertical_steel",
                "Upright bars of both faces for each metre of wall, if there are any.",
                "mm**2/m",
                "a_v",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Axial strength.", "kN", "N_Rd"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("eccentricity_factor", "Factor for eccentricity and slenderness.", "1", "Φ"),
            Output("effective_height", "Effective height.", "m", "l_0"),
            Output("height_factor", "Effective height over clear height.", "1", "β"),
            Output("slenderness", "Slenderness. At most 86.", "1", "λ"),
            Output("total_eccentricity", "Eccentricity with the extra part.", "mm", "e_tot"),
            Output("design_strength", "Design strength of plain concrete.", "MPa", "f_pl"),
            Output(
                "least_vertical", "Least upright steel of a reinforced wall, half of it on each face.", "mm**2/m", "a_1"
            ),
            Output("largest_vertical", "Largest upright steel outside laps.", "mm**2/m", "a_2"),
            Output("least_horizontal", "Least horizontal steel of a reinforced wall.", "mm**2/m", "a_3"),
            Output("vertical_spacing", "Largest spacing of the upright bars.", "mm", "s_v"),
            Output("horizontal_spacing", "Largest spacing of the horizontal bars.", "mm", "s_h"),
        ),
        formulas=(
            "N_Rd = b_w·h_w·f_pl·Φ, f_pl = α_pl·f_ck/γ_c, η = N_Ed/N_Rd",
            "Φ = 1.14·(1 − 2·e_tot/h_w) − 0.02·l_0/h_w, not above 1 − 2·e_tot/h_w",
            "e_tot = e_0 + e_i, e_i = l_0/400",
            "l_0 = β·l_w, l_0/h_w ≤ 25, λ = l_0·√12/h_w",
            "two edges: β = 1; cantilever: β = 2",
            "three edges: β = 1/[1 + (l_w/(3·b))²]",
            "four edges: β = 1/[1 + (l_w/b)²] for b ≥ l_w, b/(2·l_w) for b < l_w",
            "rigid ends: 0.85·β",
            "a_1 = 0.002·A_c, a_2 = 0.04·A_c, a_3 = max(0.25·a_v, 0.001·A_c), A_c = h_w·1 m",
            "s_v = min(3·h_w, 400 mm), s_h = 400 mm",
        ),
        assumptions=(
            "The building is braced: other walls or cores carry the sideways loads.",
            "The strength does not count any steel.",
        ),
        limitations=(
            SCOPE_EN,
            "The table for three and four edges holds only for walls whose openings are at most a third of the height and a tenth of the area. Else take two edges.",
            "Cross walls must be at least half as thick, as high, and at least a fifth of the height long (12.6.5.1 (3)).",
            "Walls cast on site are at least 120 mm thick (12.9.1).",
            "For slender or heavily reinforced walls use the rules of columns.",
        ),
        sources=(
            en1992("12.6.5.1, 12.6.5.2, Table 12.1", "Effective height and axial strength of plain walls."),
            en1992("9.6.2, 9.6.3, 9.6.4", "Steel of reinforced walls."),
            en1992("5.2 (9), 12.3.1", "Extra eccentricity, and strength of plain concrete."),
        ),
        related=(
            "mechanical/R-5502",
            "mechanical/R-5506",
        ),
        formula=_formula,
    )
)
