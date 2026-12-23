"""mechanical/A-6104 — rivet joints (EN 1999-1-1)."""

from __future__ import annotations

from math import ceil, pi

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_2, bad, choice, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-6104"


def _formula(v, ctx):
    size, hole, sunk = v["diameter"], v["hole_diameter"], v["head"] == "countersunk"
    if hole < size * (1.0 - EPS):
        raise bad("The hole is smaller than the rivet.", "Check hole_diameter.")
    if v["material"] == "aluminium" and sunk:
        raise outside(CALC_ID, "the rule for countersunk rivets covers steel only.", "Choose steel, or solid heads.")
    over = 1.0e3 * v["gamma_m2"]
    shear = v["shear_planes"] * 0.6 * v["rivet_strength"] * pi * hole**2 / 4.0 / over * (0.7 if sunk else 1.0)
    along = [v["end_distance"] / (3.0 * hole), v["rivet_strength"] / v["plate_strength"], 1.0]
    if v["pitch"] is not None:
        along.append(v["pitch"] / (3.0 * hole) - 0.25)
    across = [2.8 * v["edge_distance"] / hole - 1.7, 2.5]
    if v["row_spacing"] is not None:
        across.append(1.4 * v["row_spacing"] / hole - 1.7)
    alpha, beside = min(along), min(across)
    if alpha <= 0.0 or beside <= 0.0:
        raise bad("The holes are too close to an edge or to each other.", "Check the distances with A-6103.")
    thick = v["bearing_thickness"] - (v["countersink_depth"] / 2.0 if sunk else 0.0)
    if thick <= 0.0:
        raise bad("The countersink takes the whole plate.", "Check countersink_depth.")
    bearing = beside * alpha * v["plate_strength"] * size * thick / over
    one = min(shear, bearing)
    count = max(1.0, ceil(v["force"] / one - EPS))
    if v["joint"] == "single_lap":
        count = max(2.0, count)
    longest = (4.5 if v["riveting"] == "hammer" else 6.5) * size
    out = {"rivets_needed": count, "resistance": one, "shear_resistance": shear, "bearing_resistance": bearing}
    out |= {"grip_limit": longest, "grip_ratio": v["grip_length"] / size}
    if v["grip_length"] > longest * (1.0 + EPS):
        ctx.warn("grip_too_long", f"The grip is longer than the usual limit of {longest:.1f} mm.")
    if v["rivets"] is not None:
        if v["rivets"] < 2 and v["joint"] == "single_lap":
            ctx.warn("single_rivet", "Eurocode 9 does not allow one rivet alone in a single lap joint.")
        out["utilization"] = v["force"] / (v["rivets"] * one)
        passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Riveted aluminium joints: number and grip of rivets (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Number of solid or countersunk rivets an aluminium joint needs for a shear force by Eurocode "
            "9, with shear, bearing and the longest grip."
        ),
        keywords=(
            "number of rivets aluminium joint Eurocode 9",
            "solid rivet grip length limit",
            "countersunk rivet aluminum plate shear bearing",
            "欧标铝合金 铆钉数量 铆接",
            "EN 1999 沉头铆钉 夹紧长度",
        ),
        inputs=(
            load("force", "Design shear force of the joint.", "kN", "F_Ed"),
            choice("material", "Material of the rivets.", "aluminium", "steel"),
            positive("diameter", "Diameter of the rivet.", "mm", "d"),
            positive("hole_diameter", "Diameter of the hole, which the rivet fills.", "mm", "d_0"),
            positive("rivet_strength", "Tensile strength of the rivet material.", "MPa", "f_ur"),
            choice(
                "head",
                "solid for heads on both sides, countersunk for a head set into the plate.",
                "solid",
                "countersunk",
                default="solid",
                default_reason="Usual case.",
            ),
            positive(
                "shear_planes",
                "Number of shear planes.",
                "1",
                "n_v",
                whole=True,
                default=1,
                default_reason="Lap joint.",
            ),
            choice(
                "joint",
                "single_lap if two plates simply overlap, otherwise other.",
                "single_lap",
                "other",
                default="single_lap",
                default_reason="It has the stricter rule.",
            ),
            positive(
                "bearing_thickness",
                "Smaller sum of the thicknesses that press on the rivet in one direction.",
                "mm",
                "t",
            ),
            load(
                "countersink_depth",
                "Depth of the countersink in that thickness.",
                "mm",
                "d_c",
                default=0.0,
                default_reason="No countersink.",
            ),
            positive("grip_length", "Thickness of all parts together.", "mm", "l_g"),
            choice(
                "riveting",
                "Way of closing the rivets.",
                "hammer",
                "press",
                default="hammer",
                default_reason="It has the shorter limit.",
            ),
            positive("plate_strength", "Tensile strength of the aluminium parts.", "MPa", "f_u"),
            positive("end_distance", "Distance from the hole centre to the end, along the force.", "mm", "e_1"),
            positive("edge_distance", "Distance from the hole centre to the edge, across the force.", "mm", "e_2"),
            positive("pitch", "Spacing along the force, if there are more rivets.", "mm", "p_1", required=False),
            positive("row_spacing", "Spacing across the force, if there are more rows.", "mm", "p_2", required=False),
            positive("rivets", "Number of rivets, for the check.", "1", "n", whole=True, required=False),
            GAMMA_2,
        ),
        outputs=(
            Output("rivets_needed", "Rivets needed.", "1", "n_req"),
            Output("resistance", "Resistance of one rivet.", "kN", "F_Rd"),
            Output("shear_resistance", "Shear resistance of one rivet.", "kN", "F_v,Rd"),
            Output("bearing_resistance", "Bearing resistance of one rivet.", "kN", "F_b,Rd"),
            Output("grip_limit", "Longest usual grip.", "mm", "l_max"),
            Output("grip_ratio", "Grip over rivet diameter.", "1", "l_g/d"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "F_v,Rd = n_v·0.6·f_ur·(π·d_0²/4)/γ_M2; countersunk: ×0.7",
            "F_b,Rd = k_1·α_b·f_u·d·(t − d_c/2)/γ_M2",
            "α_b = min(e_1/(3·d_0), p_1/(3·d_0) − 1/4, f_ur/f_u, 1)",
            "k_1 = min(2.8·e_2/d_0 − 1.7, 1.4·p_2/d_0 − 1.7, 2.5)",
            "F_Rd = min(F_v,Rd, F_b,Rd)",
            "n_req = F_Ed/F_Rd rounded up; single lap: at least 2",
            "l_g ≤ 4.5·d (hammer), 6.5·d (press)",
            "U = F_Ed/(n·F_Rd)",
        ),
        assumptions=(
            "All rivets carry the same force.",
            "The least favourable distances count for all rivets.",
        ),
        limitations=(
            EN_NOTE,
            "Tension in rivets is for exceptional cases only: see A-6101.",
            "For blind rivets and hollow rivets see A-9103 to A-9105.",
            ("Joints longer than 15·d need the reduction of A-6107. Check the net section and block tearing as well."),
        ),
        sources=(en1999("8.5.5 to 8.5.7 and table 8.5", "Resistance of rivets, countersunk rivets, grip length."),),
        related=(
            "mechanical/A-6101",
            "mechanical/A-6103",
            "mechanical/A-6107",
        ),
        formula=_formula,
    )
)
