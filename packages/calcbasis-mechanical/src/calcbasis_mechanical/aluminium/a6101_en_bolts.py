"""mechanical/A-6101 — bolts and rivets in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_2, bad, choice, en1999, load, need, outside, passes, positive

CALC_ID = "mechanical/A-6101"
# Table 8.5: factor in shear through the thread, factor in tension
FASTENERS = {
    "steel_4.6_5.6_8.8": (0.6, 0.9),
    "steel_4.8_5.8_6.8_10.9": (0.5, 0.9),
    "stainless_steel": (0.5, 0.9),
    "aluminium_bolt": (0.5, 0.5),
    "aluminium_rivet": (0.6, 0.6),
}
HOLES = {"normal": (1.0, 1.0), "oversize": (0.7, 0.8), "short_slot": (0.7, 0.8), "long_slot": (0.7, 0.65)}


def _formula(v, ctx):
    kind, size, hole = v["fastener"], v["diameter"], v["hole_diameter"]
    if hole < size * (1.0 - EPS):
        raise bad("The hole is smaller than the bolt.", "Check hole_diameter.")
    rivet, sunk = kind == "aluminium_rivet", v["head"] == "countersunk"
    if v["hole"].endswith("slot") and kind.startswith("aluminium"):
        raise outside(CALC_ID, "aluminium bolts and rivets may not be used in slotted holes.", "Use steel bolts.")
    if kind.startswith("aluminium") and sunk:
        raise outside(CALC_ID, "countersunk heads are covered for steel only.", "Choose a steel bolt or head normal.")
    in_thread, in_tension = FASTENERS[kind]
    over = v["fastener_strength"] / v["gamma_m2"] / 1.0e3
    if rivet:
        full = stress = pi * hole**2 / 4.0
        factor = in_thread
    else:
        full = pi * size**2 / 4.0
        stress = need(v, "stress_area", "A bolt")
        if stress > full * (1.0 + EPS):
            raise bad("The stress area is above the area of the shank.", "Check stress_area and diameter.")
        threaded = v["shear_plane"] == "thread"
        factor, full = (in_thread, stress) if threaded else (0.6, full)
    cut = 0.85 if v["threads"] == "cut" and not rivet else 1.0
    by_shear, by_bearing = HOLES[v["hole"]]
    shear = v["shear_planes"] * by_shear * factor * full * over * (0.7 if sunk else 1.0)
    if not rivet and v["shear_plane"] == "thread":
        shear *= cut
    strength = v["plate_strength"]
    end = v["end_distance"] / (3.0 * hole)
    along = [end, v["fastener_strength"] / strength, 1.0]
    if v["pitch"] is not None:
        along.append(v["pitch"] / (3.0 * hole) - 0.25)
    across = [2.8 * v["edge_distance"] / hole - 1.7, 2.5]
    if v["row_spacing"] is not None:
        across.append(1.4 * v["row_spacing"] / hole - 1.7)
    alpha, beside = min(along), min(across)
    if v["hole"].endswith("slot"):
        alpha = min(alpha, 0.66)
    if alpha <= 0.0 or beside <= 0.0:
        raise bad("The holes are too close to an edge or to each other.", "Check the distances with A-6103.")
    thickness = v["bearing_thickness"] - v["countersink_depth"] / 2.0
    if thickness <= 0.0:
        raise bad("The countersink takes the whole plate.", "Check countersink_depth.")
    bearing = by_bearing * beside * alpha * strength * size * thickness / v["gamma_m2"] / 1.0e3
    pull = (0.63 if sunk else in_tension) * stress * over * cut
    out = {"shear_resistance": shear, "bearing_resistance": bearing, "tension_resistance": pull}
    in_shear, in_pull = v["shear"], v["tension"]
    uses = [in_shear / shear, in_shear / bearing, in_pull / pull, in_shear / shear + in_pull / (1.4 * pull)]
    if v["head_diameter"] is not None and v["head_plate_thickness"] is not None:
        punch = 0.6 * pi * v["head_diameter"] * v["head_plate_thickness"] * strength / v["gamma_m2"] / 1.0e3
        out["punching_resistance"] = punch
        uses.append(in_pull / punch)
    elif in_pull > 0.0:
        ctx.warn("punching_not_checked", "Enter head_diameter and head_plate_thickness to check punching.")
    use = max(uses)
    passes(ctx, use, "The fastener")
    return {
        "utilization": use,
        **out,
        "interaction": uses[3],
        "bearing_factor_along": alpha,
        "bearing_factor_across": beside,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolts and rivets in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of one steel, stainless steel or aluminium bolt or aluminium rivet in an aluminium joint by "
            "Eurocode 9: shear, bearing, tension, punching, and shear with tension."
        ),
        keywords=(
            "bolt in aluminium Eurocode 9 table 8.5",
            "bearing resistance aluminum plate k1 alpha b",
            "stainless bolt aluminium shear tension",
            "欧标铝合金 螺栓 受剪 承压",
            "EN 1999 铝板 螺栓连接 铆钉",
        ),
        inputs=(
            load("shear", "Design shear force of one fastener.", "kN", "F_v"),
            load(
                "tension",
                "Design tension of one fastener, with prying.",
                "kN",
                "F_t",
                default=0.0,
                default_reason="Shear only.",
            ),
            choice("fastener", "Kind of fastener and property class.", *FASTENERS),
            positive("diameter", "Diameter of the bolt or rivet.", "mm", "d", metric_thread=True),
            positive("hole_diameter", "Hole diameter; for slotted holes d + 1 mm.", "mm", "d_0"),
            positive("stress_area", "Tensile stress area of the bolt.", "mm**2", "A_s", required=False),
            positive("fastener_strength", "Tensile strength of the fastener.", "MPa", "f_ub"),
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
                "shear_plane",
                "Where the shear plane cuts the bolt.",
                "thread",
                "shank",
                default="thread",
                default_reason="On the safe side.",
            ),
            choice(
                "threads",
                "Rolled or cut threads.",
                "rolled",
                "cut",
                default="rolled",
                default_reason="Usual for bolts made to a product standard.",
            ),
            choice(
                "head",
                "Normal or countersunk head.",
                "normal",
                "countersunk",
                default="normal",
                default_reason="Usual case.",
            ),
            choice(
                "hole",
                "Kind of hole; slots must lie across the force.",
                *HOLES,
                default="normal",
                default_reason="Usual clearance.",
            ),
            positive(
                "bearing_thickness",
                "Smaller sum of the thicknesses that press on the fastener in one direction.",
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
            positive("plate_strength", "Tensile strength of the aluminium parts.", "MPa", "f_u"),
            positive("end_distance", "Distance from the hole centre to the end, along the force.", "mm", "e_1"),
            positive("edge_distance", "Distance from the hole centre to the edge, across the force.", "mm", "e_2"),
            positive("pitch", "Spacing along the force, if there are more bolts.", "mm", "p_1", required=False),
            positive("row_spacing", "Spacing across the force, if there are more rows.", "mm", "p_2", required=False),
            positive(
                "head_diameter",
                "Mean of the sizes across points and flats of the head or nut.",
                "mm",
                "d_m",
                required=False,
            ),
            positive(
                "head_plate_thickness", "Thickness of the plate under the head or nut.", "mm", "t_p", required=False
            ),
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("shear_resistance", "Shear resistance.", "kN", "F_v,Rd"),
            Output("bearing_resistance", "Bearing resistance.", "kN", "F_b,Rd"),
            Output("tension_resistance", "Tension resistance.", "kN", "F_t,Rd"),
            Output("punching_resistance", "Resistance of the plate to punching.", "kN", "B_p,Rd"),
            Output("interaction", "Shear and tension together.", "1", "U_vt"),
            Output("bearing_factor_along", "Bearing factor along the force.", "1", "α_b", intermediate=True),
            Output("bearing_factor_across", "Bearing factor across the force.", "1", "k_1", intermediate=True),
        ),
        formulas=(
            "F_v,Rd = n_v·α_v·f_ub·A_i/γ_M2; A_i = A_s (thread), π·d²/4 (shank), π·d_0²/4 (rivet)",
            "α_v = 0.6 (4.6, 5.6, 8.8, any shank, rivet), otherwise 0.5",
            "F_b,Rd = k_1·α_b·f_u·d·(t − d_c/2)/γ_M2",
            "α_b = min(e_1/(3·d_0), p_1/(3·d_0) − 1/4, f_ub/f_u, 1), ≤ 0.66 for slots",
            "k_1 = min(2.8·e_2/d_0 − 1.7, 1.4·p_2/d_0 − 1.7, 2.5)",
            "F_t,Rd = k_2·f_ub·A_i/γ_M2; k_2 = 0.9, 0.63 (countersunk), 0.5 (aluminium), 0.6 (rivet)",
            "B_p,Rd = 0.6·π·d_m·t_p·f_u/γ_M2, U_vt = F_v/F_v,Rd + F_t/(1.4·F_t,Rd) ≤ 1",
            "shear ×0.7 (countersunk; wide holes), bearing ×0.8 (oversize, short slot), ×0.65 (long)",
            "cut threads: ×0.85 on tension and on shear in the thread",
        ),
        assumptions=(
            "The least favourable bolt of the group is checked: end and edge bolt, with the inner values if you give "
            "the spacings.",
        ),
        limitations=(
            EN_NOTE,
            "Also check the net section, block tearing (A-6106) and the spacings (A-6103).",
            "Single rivets and single countersunk bolts are not allowed in single lap joints.",
            "For slotted holes enter d + 1 mm as the hole, and measure e_1, e_2 to the edge of the slot plus d/2.",
            "Friction joints, pins and blind rivets are not covered.",
        ),
        sources=(en1999("8.5.5 to 8.5.7 and table 8.5", "Resistance of bolts and rivets."),),
        related=("mechanical/A-6103", "mechanical/A-6106", "mechanical/A-1004"),
        formula=_formula,
    )
)
