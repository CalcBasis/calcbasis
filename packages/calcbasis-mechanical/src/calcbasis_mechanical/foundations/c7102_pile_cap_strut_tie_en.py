"""mechanical/C-7102 — Pile cap by strut and tie (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import ALPHA_CC, YIELD_STRENGTH, check_range, en1992
from ._codes import SCOPE_EN as SCOPE
from ._gb import positive
from ._pile_cap import cap_layout, truss

CALC_ID = "mechanical/C-7102"


def _formula(v, ctx):
    fck, fyk = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", fck, fyk, CALC_ID)
    count, along, across, column = cap_layout(v, CALC_ID)
    depth = v["effective_depth"]
    arm = 0.9 * depth if v["truss_depth"] is None else v["truss_depth"]
    if arm >= depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the truss is higher than the effective depth.",
            hint="truss_depth ends at the node below the column. About 0.9 of the effective depth.",
        )
    forces = truss(count, along, across, v["load"], arm / 1000.0, column)
    angle = math.radians(forces["angle"])
    if forces["angle"] < 45.0 * (1.0 - 1e-9):
        ctx.warn(
            "flat_struts",
            f"The struts rise at {forces['angle']:.3g} degrees only: make the cap higher, or design it for bending and shear.",
        )
    crushed = (1.0 - fck / 250.0) * v["long_term_factor"] * fck / v["concrete_factor"]
    size = v["pile_size"] * 1000.0
    pile_area = size**2 * (math.pi / 4.0 if v["pile_shape"] == "round" else 1.0)
    column_area = column[0] * column[1] * 1e6
    pile_stress = forces["pile_load"] * 1000.0 / pile_area
    column_stress = v["load"] * 1000.0 / column_area
    slope = math.sin(angle) ** 2
    pile_limit = (0.85 if count == 2 else 0.75) * crushed
    uses = {
        "pile_node_use": 100.0 * pile_stress / slope / pile_limit,
        "column_node_use": 100.0 * column_stress / slope / crushed,
    }
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "node_overloaded",
            f"The concrete at a node uses {top:.4g} % of its strength: use stronger concrete, a higher cap or larger piles.",
        )
    if pile_stress / slope > 0.6 * crushed * (1.0 + 1e-9):
        ctx.warn(
            "strut_may_split",
            "At the pile the strut is pressed by more than 0.6·ν·f_cd. Add steel across the strut (6.5.3), unless the strut can spread in the cap.",
        )
    strength = fyk / v["steel_factor"]
    result = {"tie_steel": forces["tie"] * 1000.0 / strength}
    if count == 4:
        result["tie_steel_across"] = forces["tie_across"] * 1000.0 / strength
        result["tie_force_across"] = forces["tie_across"]
    return {
        **result,
        "utilization": top,
        **uses,
        "tie_force": forces["tie"],
        "strut_force": forces["strut"],
        "strut_angle": forces["angle"],
        "pile_load": forces["pile_load"],
        "pile_strut_stress": pile_stress / slope,
        "column_strut_stress": column_stress / slope,
        "pile_node_strength": pile_limit,
        "column_node_strength": crushed,
        "truss_depth_used": arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap by strut and tie (EN 1992-1-1)",
        version="1.0.0",
        summary="Steel of the ties and stresses at the nodes of a pile cap on two, three or four piles, with a truss of struts and ties to EN 1992-1-1, 6.5 and 9.8.1.",
        keywords=(
            "strut and tie",
            "pile cap",
            "Eurocode 2",
            "node stress",
            "tie reinforcement",
            "compression node",
            "拉压杆",
            "欧标承台",
            "节点应力",
            "桩承台",
            "压杆",
            "拉杆配筋",
            "EN 1992-1-1",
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
            Param(
                "pile_shape",
                "Section of the piles.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter or side of the piles.", "m", "d_p"),
            positive("column_x", "Side of the column along x.", "m", "c_x"),
            positive("column_y", "Side of the column along y. Leave out for a square column.", "m", "c_y", False),
            positive("effective_depth", "Effective depth of the ties.", "mm", "d"),
            positive(
                "truss_depth",
                "Height of the truss, from the ties to the node below the column. Leave out for 0.9 of the effective depth.",
                "mm",
                "z",
                False,
            ),
            positive("concrete_strength", "Characteristic cylinder strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            ALPHA_CC,
            positive(
                "concrete_factor",
                "Partial factor of the concrete.",
                "1",
                "γ_c",
                default=1.5,
                default_reason="recommended value (2.4.2.4)",
            ),
            positive(
                "steel_factor",
                "Partial factor of the steel.",
                "1",
                "γ_s",
                default=1.15,
                default_reason="recommended value (2.4.2.4)",
            ),
        ),
        outputs=(
            Output(
                "tie_steel", "Steel of each tie along x. For three piles of each of the three ties.", "mm**2", "A_x"
            ),
            Output("tie_steel_across", "Steel of each tie along y, for four piles.", "mm**2", "A_y"),
            Output("utilization", "Larger use of the concrete at the nodes.", "percent", "η"),
            Output("pile_node_use", "Use of the concrete at the pile.", "percent", "η_p"),
            Output("column_node_use", "Use of the concrete below the column.", "percent", "η_c"),
            Output("tie_force", "Force in each tie along x.", "kN", "T_x"),
            Output("tie_force_across", "Force in each tie along y.", "kN", "T_y"),
            Output("strut_force", "Force in each strut.", "kN", "S"),
            Output("strut_angle", "Angle of the struts above the ground.", "deg", "θ"),
            Output("pile_load", "Load of each pile.", "kN", "P"),
            Output("pile_strut_stress", "Stress in the strut at the pile.", "MPa", "σ_p"),
            Output("column_strut_stress", "Stress in the struts below the column.", "MPa", "σ_c"),
            Output("pile_node_strength", "Strength of the node at the pile.", "MPa", "σ_Rp"),
            Output("column_node_strength", "Strength of the node below the column.", "MPa", "σ_Rc"),
            Output("truss_depth_used", "Height of the truss that was used.", "mm", "z_1"),
        ),
        formulas=(
            "L_h = √((s_x/2 − c_x/4)² + (s_y/2 − c_y/4)²) for four piles",
            "two piles: L_h = s_x/2 − c_x/4; three piles: L_h = s_x/√3",
            "P = N/n, S = √(P² + H²), H = P·L_h/z_1, θ = arctan(z_1/L_h), z_1 = z or 0.9·d",
            "two piles: T_x = H; three piles: T_x = H/√3",
            "four piles: T_x = P·(s_x/2 − c_x/4)/z_1, T_y = P·(s_y/2 − c_y/4)/z_1",
            "A_x = T_x·γ_s/f_yk, A_y = T_y·γ_s/f_yk",
            "σ_p = P/(A_p·sin²θ) ≤ σ_Rp = k·ν·f_cd, k = 0.85 for two piles, else 0.75",
            "σ_c = N/(c_x·c_y·sin²θ) ≤ σ_Rc = ν·f_cd",
            "ν = 1 − f_ck/250, f_cd = α_cc·f_ck/γ_c",
        ),
        assumptions=(
            "All piles carry the same load.",
            "The stress in the strut is found on the area of the pile, or its part of the column, seen along the strut. The depth of the node adds more area, which is left out on the safe side.",
            "At the pile of a two-pile cap the ties run one way (k_2 = 0.85). In the other caps they run two ways (k_3 = 0.75).",
            "For three piles the struts start at the centre of the column.",
        ),
        limitations=(
            SCOPE,
            "The bars must be anchored from the inner edge of the pile on (6.5.4(7)).",
            "Splitting of the struts across their length needs steel to 6.5.3(3). This is not calculated.",
            "Check punching and shear too where piles stand far from the column.",
            "The least diameter of the bars is 8 mm (9.8.1).",
        ),
        sources=(
            en1992("6.5.2 to 6.5.4, expressions (6.56), (6.57N), (6.60) to (6.62)", "Strength of struts and nodes."),
            en1992("9.8.1", "Steel of pile caps, between the tops of the piles."),
        ),
        related=(
            "mechanical/C-7105",
            "mechanical/C-7101",
            "mechanical/C-4301",
            "mechanical/C-1405",
        ),
        formula=_formula,
    )
)
