"""mechanical/A-2004 — tension members (IS 8147:1976)."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, WELDED, compare, is8147

CALC_ID = "mechanical/A-2004"
LEGS = {
    ("single", "heat_treated"): 0.6,
    ("single", "non_heat_treated"): 0.4,
    ("double", "heat_treated"): 0.2,
    ("double", "non_heat_treated"): 0.0,
}


def _formula(v, ctx):
    if v["holes"] is not None:
        size, t = need(v, "hole_diameter", "The deduction for holes"), need(v, "thickness", "The deduction for holes")
        straight = v["holes"] * size * t
        zigzag = 0.0
        if v["zigzag_holes"] is not None:
            zigzag = v["zigzag_holes"] * size * t
            for row in v["spaces"] or ():
                zigzag -= row["count"] * row["pitch"] ** 2 * t / (4.0 * row["gauge"])
        holes = max(straight, zigzag)
    else:
        holes = straight = zigzag = 0.0
    haz = 0.0
    if v["haz_area"] is not None:
        weak = need(v, "welded_stress", "The deduction for welding")
        if weak > v["permissible_stress"] * (1.0 + EPS):
            raise bad(
                "The permissible stress near the weld is above that of the parent metal.", "Check the two stresses."
            )
        haz = v["haz_area"] * (v["permissible_stress"] - weak) / v["permissible_stress"]
    leg = 0.0
    if v["shape"] != "concentric" and v["bay"] == "single_or_end":
        leg = LEGS[v["shape"], v["alloy"]] * need(v, "outstanding_area", "A tie connected by one leg")
    net = v["area"] - holes - haz - leg
    if net <= 0.0:
        raise bad("The deductions use up the whole section.", "Check the areas and holes.")
    load = net * v["permissible_stress"] / 1.0e3
    out = {
        "permissible_load": load,
        "net_area": net,
        "hole_deduction": holes,
        "weld_deduction": haz,
        "leg_deduction": leg,
    }
    out |= {"straight_line": straight, "zigzag_line": max(0.0, zigzag)}
    compare(ctx, out, v["force"], load, "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium ties, net area and permissible load (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible load of an aluminium tension member with holes, softened metal beside welds and an "
            "angle, tee or channel connected by one leg, by IS 8147."
        ),
        keywords=(
            "IS 8147 tension member net area",
            "aluminium angle tie outstanding leg deduction",
            "aluminium zigzag holes s2t/4g",
            "铝合金 印标 受拉构件 外伸肢",
            "铝合金 IS 8147 单角钢 拉杆",
        ),
        inputs=(
            positive("area", "Gross area of the section.", "mm**2", "A"),
            positive(
                "permissible_stress", "Permissible axial tensile stress of the alloy, table 4 or A-1113.", "MPa", "p_t"
            ),
            choice(
                "shape",
                (
                    "concentric for a load through the centroid, single for one angle, tee or channel on one side "
                    "of the gusset, double for a pair on both sides."
                ),
                "concentric",
                "single",
                "double",
                default="concentric",
                default_reason="No deduction for eccentricity.",
            ),
            choice(
                "alloy",
                ("Alloy group for the deduction: heat_treated for 64430 and 63400, non_heat_treated for 54300."),
                "heat_treated",
                "non_heat_treated",
                default="heat_treated",
                default_reason="It has the larger deduction.",
            ),
            choice(
                "bay",
                (
                    "single_or_end for a tie with one bay or the end bay of a longer one, intermediate for the "
                    "inner bays."
                ),
                "single_or_end",
                "intermediate",
                default="single_or_end",
                default_reason="Only inner bays need no deduction.",
            ),
            positive(
                "outstanding_area",
                ("Area of the outstanding leg (both legs of a pair) clear of the connected leg, without the fillet."),
                "mm**2",
                "A_o",
                required=False,
            ),
            load("holes", "Number of holes in a straight line across the member.", "1", "n_1", required=False),
            positive("hole_diameter", "Diameter of the holes.", "mm", "d", required=False),
            positive("thickness", "Thickness of the metal with the holes.", "mm", "t", required=False),
            load(
                "zigzag_holes",
                "Number of holes on the zigzag line with the largest deduction.",
                "1",
                "n_2",
                required=False,
            ),
            Param(
                "spaces",
                "Slanting steps of the zigzag line.",
                kind="table",
                symbol="i",
                required=False,
                max_rows=20,
                fields=(
                    positive("pitch", "Distance along the member.", "mm", "s"),
                    positive("gauge", "Distance across the member.", "mm", "g"),
                    positive("count", "Number of such steps.", "1", "m"),
                ),
            ),
            load("haz_area", "Softened area beside welds in the section (A-1207).", "mm**2", "A_h", required=False),
            replace(WELDED, required=False),
            load("force", "Tensile force.", "kN", "P", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P_t"),
            Output("net_area", "Area that counts.", "mm**2", "A_n"),
            Output("hole_deduction", "Deduction for holes.", "mm**2", "A_d"),
            Output("weld_deduction", "Deduction for softened metal.", "mm**2", "A_w"),
            Output("leg_deduction", "Deduction for the outstanding leg.", "mm**2", "A_l"),
            Output("straight_line", "Holes on the straight line.", "mm**2", "A_1"),
            Output("zigzag_line", "Holes on the zigzag line less the allowance.", "mm**2", "A_2"),
            Output("utilization", "Force over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "A_1 = n_1·d·t",
            "A_2 = n_2·d·t − Σ(m·s²·t/(4·g))",
            "A_d = max(A_1, A_2)",
            "A_w = A_h·(p_t − p_wt)/p_t",
            "A_l = k·A_o: single k = 0.6 (64430, 63400) or 0.4 (54300); double k = 0.2 or 0",
            "A_n = A − A_d − A_w − A_l",
            "P_t = p_t·A_n, U = P/P_t",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "With the deduction for the outstanding leg the tie counts as loaded in its axis.",
        ),
        limitations=(
            IS_NOTE,
            "Check every likely line of holes; the largest deduction governs.",
            "Slenderness limits: see A-1010.",
        ),
        sources=(is8147("8.1 and table 5", "Design of tension members; example in appendix G."),),
        related=(
            "mechanical/A-2001",
            "mechanical/A-2003",
            "mechanical/A-1207",
            "mechanical/A-1010",
        ),
        formula=_formula,
    )
)
