"""mechanical/C-8705 — Post-installed anchors in shear, and with tension (JGJ 145)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._anchors import ANCHOR, ANCHORS, CRACKED, MEMBER, PARTIAL, SCOPE, SEISMIC, count, usable_strength
from ._gb import jgj145, positive, zero

CALC_ID = "mechanical/C-8705"
_BARS = {"none": 1.0, "bars": 1.2, "bars_and_stirrups": 1.4}


def _formula(v, ctx):
    kind, d, depth = v["anchor_type"], v["bolt_diameter"], v["embedment"]
    factor = PARTIAL[v["member"]]
    quake = ANCHORS[kind][1] if v["seismic"] == "yes" else 1.0
    number, shear = round(v["count"]), v["group_shear"]
    highest = v["highest_shear"]
    if highest is None:
        if v["eccentricity"] > 0.0 and number > 1:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: with an eccentric load give the shear of the most loaded anchor.",
                hint="highest_shear is the load on one anchor.",
            )
        highest = shear / number
    if highest < shear / number * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: highest_shear is below the mean shear.",
            hint="group_shear is the load on all anchors.",
        )
    strength = usable_strength(v["cube_strength"], CALC_ID)
    pull = v["steel_tension_use"] / 100.0
    if pull >= 1.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: tension alone uses up the bolt.", hint="Fix the tension first with C-8704."
        )
    steel_k = 0.5 * v["bolt_yield"] * v["bolt_area"] / 1000.0
    if number > 1 and v["bolt_elongation"] == "up_to_8":
        steel_k *= 0.8
    result = {}
    if v["lever_arm"] is not None:
        modulus = math.pi * math.sqrt(4.0 * v["bolt_area"] / math.pi) ** 3 / 32.0
        arm = v["lever_arm"] + (0.0 if v["clamped"] == "yes" else 0.5 * d)
        bending = 1.2 * modulus * v["bolt_yield"] * (1.0 - pull)
        result["lever_resistance"] = quake * v["restraint"] * bending / arm / 1000.0 / factor["steel"]
        steel_k = min(steel_k, v["restraint"] * bending / arm / 1000.0)
    steel = quake * steel_k / factor["steel"]
    result["steel_resistance"] = steel
    result["steel_utilization"] = 100.0 * highest / steel
    pry = (1.0 if depth < 60.0 else 2.0) * v["tension_characteristic"]
    result["pryout_resistance"] = quake * pry / factor["pryout"]
    result["pryout_utilization"] = 100.0 * shear / result["pryout_resistance"]
    c1, front = v["edge"], count(v["front_count"], "front_count", v["front_spacing"], CALC_ID)
    if front > number:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the row at the edge has more anchors than the group.",
            hint="count is the number of all anchors.",
        )
    if c1 is None and (v["side_edge_1"] is not None or v["side_edge_2"] is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a side edge needs edge as well.",
            hint="edge is the distance to the edge towards which the shear acts.",
        )
    if c1 is not None and c1 <= max(10.0 * depth, 60.0 * d):
        thick, gap = v["member_thickness"], v["front_spacing"] or 0.0
        if thick is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: near an edge give member_thickness.",
                hint="It limits the depth of the breakout.",
            )
        beside = [v["side_edge_1"], v["side_edge_2"]]
        if thick < 1.5 * c1 and all(c is not None and c <= 1.5 * c1 for c in beside):
            c1 = min(c1, max(max(beside) / 1.5, thick / 1.5, min(gap, 3.0 * c1) / 3.0))
        wide = sum(1.5 * c1 if c is None else min(c, 1.5 * c1) for c in beside) + (front - 1) * min(gap, 3.0 * c1)
        length = depth if kind.startswith("bonded") else min(depth, 8.0 * d)
        one = (1.35 if v["concrete_state"] == "cracked" else 1.9) * d ** (0.1 * math.sqrt(length / c1))
        one *= length ** (0.1 * (d / c1) ** 0.2) * math.sqrt(strength) * c1**1.5 / 1000.0
        near = [c for c in beside if c is not None]
        side = min(1.0, 0.7 + 0.3 * min(near) / (1.5 * c1)) if near else 1.0
        angle = math.radians(v["shear_angle"])
        turn = 1.0 / math.hypot(math.cos(angle), math.sin(angle) / 2.5)
        bars = _BARS[v["edge_bars"]] if v["concrete_state"] == "cracked" else 1.0
        edge_k = one * wide * min(thick, 1.5 * c1) / (4.5 * c1**2) * side * max(math.sqrt(1.5 * c1 / thick), 1.0)
        edge_k *= turn * bars / (1.0 + 2.0 * v["eccentricity"] / (3.0 * c1))
        result["edge_resistance"] = quake * edge_k / factor["edge"]
        result["edge_utilization"] = 100.0 * shear / result["edge_resistance"]
    concrete = max(result["pryout_utilization"], result.get("edge_utilization", 0.0))
    result["combined_steel"] = 100.0 * (pull**2 + (highest / steel) ** 2)
    result["combined_concrete"] = 100.0 * ((v["concrete_tension_use"] / 100.0) ** 1.5 + (concrete / 100.0) ** 1.5)
    result["utilization"] = max(result["steel_utilization"], concrete)
    if max(result["utilization"], result["combined_steel"], result["combined_concrete"]) > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "anchor_overloaded",
            "At least one check is above 100 %. Use more or larger anchors, keep further from the edge, or add bars at the edge.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Post-installed anchors in shear, and with tension (JGJ 145)",
        version="1.0.0",
        summary="Design resistance of anchors in shear for steel failure with or without a lever arm, breakout of a concrete edge and pry-out, and the combined check with tension, to JGJ 145-2013, 6.1 and 6.2.",
        keywords=(
            "anchor in shear",
            "concrete edge breakout",
            "pry-out",
            "lever arm",
            "combined tension and shear",
            "anchor group shear",
            "stand-off",
            "锚栓受剪",
            "混凝土边缘破坏",
            "混凝土剪撬破坏",
            "拉剪复合",
            "杠杆臂",
            "后锚固",
            "群锚",
            "JGJ 145",
        ),
        inputs=(
            ANCHOR,
            MEMBER,
            positive(
                "group_shear",
                "Design shear on all anchors, with the importance factor. The row next to the edge is checked for all of it.",
                "kN",
                "V_g",
            ),
            Param(
                "count",
                "Number of all anchors.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one",
            ),
            positive(
                "highest_shear",
                "Design shear on the most loaded anchor. Without it the mean is used.",
                "kN",
                "V_h",
                False,
            ),
            positive("bolt_diameter", "Outer diameter of the anchor.", "mm", "d_nom"),
            positive("embedment", "Effective embedment.", "mm", "h_ef"),
            positive("bolt_yield", "Characteristic yield strength of the bolt, 640 MPa for grade 8.8.", "MPa", "f_yk"),
            positive("bolt_area", "Stressed area of one bolt.", "mm**2", "A_s"),
            Param(
                "bolt_elongation",
                "Elongation of the bolt steel at failure. Up to 8 % the anchors of a group share the shear less evenly.",
                kind="choice",
                choices=("up_to_8", "above_8"),
                default="up_to_8",
                default_reason="the lower resistance",
            ),
            positive(
                "cube_strength",
                "Characteristic cube strength of the concrete, the number after C in the grade.",
                "MPa",
                "f_cu",
            ),
            CRACKED,
            SEISMIC,
            positive(
                "tension_characteristic",
                "Characteristic resistance of the group in tension from C-8704: the concrete cone, or for bonded anchors the smaller of cone and bond.",
                "kN",
                "N_Rkc",
            ),
            positive(
                "edge",
                "Distance from the front row to the edge towards which the shear acts. Leave out when there is no edge.",
                "mm",
                "c_1",
                False,
            ),
            positive("side_edge_1", "Distance to the edge on one side.", "mm", "c_2a", False),
            positive("side_edge_2", "Distance to the edge on the other side.", "mm", "c_2b", False),
            positive("member_thickness", "Thickness of the concrete.", "mm", "h", False),
            Param(
                "front_count",
                "Anchors in the row next to the edge.",
                unit="1",
                symbol="n_f",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one",
            ),
            positive("front_spacing", "Spacing in this row.", "mm", "s_2", False),
            Param(
                "shear_angle",
                "Angle between the shear and the line square to the edge.",
                unit="deg",
                symbol="α_V",
                default=0.0,
                default_reason="straight towards the edge, the lowest resistance",
                hard_min=0.0,
                hard_max=90.0,
            ),
            zero(
                "eccentricity",
                "Distance from the shear to the centre of the anchors.",
                "mm",
                "e_V",
                "load through the centre",
            ),
            Param(
                "edge_bars",
                "Steel at the edge in cracked concrete. bars: at least 12 mm straight along the edge. bars_and_stirrups: also stirrups at 100 mm or less.",
                kind="choice",
                choices=("none", "bars", "bars_and_stirrups"),
                default="none",
                default_reason="the lowest resistance",
            ),
            positive(
                "lever_arm",
                "Height of the plate above the concrete to the centre of the plate. Leave out when the plate lies on the concrete or on strong grout thinner than half a diameter.",
                "mm",
                "l",
                False,
            ),
            Param(
                "clamped",
                "A nut and washer clamp the bolt to the concrete surface.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the longer lever arm",
            ),
            Param(
                "restraint",
                "Restraint of the plate: 1 when it can turn, 2 when it cannot.",
                unit="1",
                symbol="α_M",
                default=1.0,
                default_reason="a plate that can turn, on the safe side",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "steel_tension_use",
                "Use of the bolt in tension, from C-8704.",
                unit="percent",
                symbol="η_Ns",
                default=0.0,
                default_reason="no tension",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "concrete_tension_use",
                "Largest use of the concrete in tension, from C-8704.",
                unit="percent",
                symbol="η_Nc",
                default=0.0,
                default_reason="no tension",
                hard_min=0.0,
                hard_max=1000.0,
            ),
        ),
        outputs=(
            Output("utilization", "Worst check for shear alone.", "percent", "η"),
            Output("steel_resistance", "Design resistance of one bolt.", "kN", "V_Rds"),
            Output("steel_utilization", "Most loaded bolt over this resistance.", "percent", "η_s"),
            Output("lever_resistance", "Design resistance of one bolt in bending.", "kN", "V_Rdm"),
            Output("edge_resistance", "Design resistance of the concrete edge.", "kN", "V_Rdc"),
            Output("edge_utilization", "Group shear over this resistance.", "percent", "η_c"),
            Output("pryout_resistance", "Design resistance against pry-out.", "kN", "V_Rdcp"),
            Output("pryout_utilization", "Group shear over this resistance.", "percent", "η_cp"),
            Output("combined_steel", "Tension with shear for the bolt, up to 100 %.", "percent", "η_ks"),
            Output("combined_concrete", "Tension with shear for the concrete, up to 100 %.", "percent", "η_kc"),
        ),
        formulas=(
            "V_Rks = 0.5·f_yk·A_s, times 0.8 in a group with brittle steel",
            "V_Rkm = α_M·1.2·W_el·f_yk·(1 − N_sd/N_Rds)/l_0, l_0 = l, or l + 0.5·d_nom not clamped",
            "V_Rkc = V_0·(A_cV/A0_cV)·ψ_s·ψ_h·ψ_α·ψ_re·ψ_ec, A0_cV = 4.5·c_1²",
            "V_0 = k_v·d_nom^α·l_f^β·√f_cu·c_1^1.5, k_v = 1.35 cracked, 1.9 uncracked",
            "α = 0.1·√(l_f/c_1), β = 0.1·(d_nom/c_1)^0.2, l_f = h_ef ≤ 8·d_nom",
            "ψ_h = √(1.5·c_1/h) ≥ 1, ψ_α = 1/√(cos²α_V + (sinα_V/2.5)²), ψ_ec = 1/(1 + 2·e_V/(3·c_1))",
            "V_Rkcp = k·N_Rkc, k = 1 below 60 mm, otherwise 2",
            "(N/N_Rds)² + (V/V_Rds)² ≤ 1, (N/N_Rdc)^1.5 + (V/V_Rdc)^1.5 ≤ 1",
        ),
        assumptions=(
            "The row next to the edge carries all of the shear, which is on the safe side for more rows.",
            "The limit 8·d_nom for l_f holds for mechanical anchors only.",
            "The elastic modulus W_el belongs to a round bar with the stressed area.",
            "In a narrow and thin member c_1 is reduced as in 6.1.25.",
        ),
        limitations=(
            SCOPE,
            "The standard covers reinforced concrete of C20 to C60 and design lives as in its Table 4.2.1. It has no rules for masonry or light concrete.",
            "In a corner run the calculation once for each edge.",
            "Slotted holes, or a gap larger than Table 7.1.6 allows, change which anchors carry shear.",
            "A mortar bed thicker than half a diameter or weaker than 30 MPa needs lever_arm.",
        ),
        sources=(
            jgj145(
                "4.3, 5.3, 6.1.13 to 6.1.29, 6.2.16 to 6.2.23",
                "Partial factors, shear in steel, edge breakout, pry-out, combined check.",
            ),
        ),
        related=(
            "mechanical/C-8704",
            "mechanical/C-8706",
            "mechanical/C-4508",
        ),
        formula=_formula,
    )
)
