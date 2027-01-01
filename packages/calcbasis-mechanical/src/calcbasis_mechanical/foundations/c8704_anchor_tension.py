"""mechanical/C-8704 — Post-installed anchors in tension (JGJ 145)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._anchors import (
    ANCHOR,
    ANCHORS,
    CRACKED,
    MEMBER,
    PARTIAL,
    SCOPE,
    SEISMIC,
    cone,
    count,
    narrow_depth,
    usable_strength,
)
from ._gb import jgj145, positive, zero

CALC_ID = "mechanical/C-8704"
# bond strength of ordinary bonded anchors without a test, cracked and uncracked (Table 6.2.5)
_BOND = {"outdoor": (1.3, 4.0), "indoor": (2.0, 6.0)}


def _formula(v, ctx):
    kind, depth, thick = v["anchor_type"], v["embedment"], v["member_thickness"]
    factor = PARTIAL[v["member"]]
    seismic, cracked = v["seismic"] == "yes", v["concrete_state"] == "cracked"
    quake = ANCHORS[kind][0] if seismic else 1.0
    n1 = count(v["count_1"], "count_1", v["spacing_1"], CALC_ID)
    n2 = count(v["count_2"], "count_2", v["spacing_2"], CALC_ID)
    number = n1 * n2
    shift = [v["eccentricity_1"], v["eccentricity_2"]]
    tension = v["group_tension"]
    highest = v["highest_tension"]
    if highest is None:
        if max(shift) > 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: with an eccentric load give the tension of the most loaded anchor.",
                hint="C-4508 or a rigid plate calculation gives highest_tension.",
            )
        highest = tension if number == 1 else 1.1 * tension / number
    if highest < tension / number * (1.0 - 1e-9) or highest > tension * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: highest_tension lies outside the range from the mean to the whole load.",
            hint="group_tension is the load on all anchors, highest_tension the load on one.",
        )
    least = max(2.0 * depth, 100.0)
    if thick < least * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete must be at least {least:g} mm thick.",
            hint="The standard asks for twice the embedment and 100 mm (6.1.10, 6.2.13).",
        )
    strength = usable_strength(v["cube_strength"], CALC_ID)
    sides = [(v["edge_1"], v["spacing_1"], n1, v["edge_1_far"]), (v["edge_2"], v["spacing_2"], n2, v["edge_2_far"])]
    edges = [e for low, _, _, high in sides for e in (low, high) if e is not None]
    base = 7.0 if cracked else 9.8

    def spalling(h):
        return min(1.0, 0.5 + h / 200.0) if v["dense_bars"] == "yes" else 1.0

    steel = quake * v["bolt_yield"] * v["bolt_area"] / factor["steel"] / 1000.0
    short = narrow_depth(depth, 3.0 * depth, sides)
    share, less = cone(3.0 * short, sides, shift)
    cone_k = base * math.sqrt(strength) * short**1.5 * share * less * spalling(short) / 1000.0
    result = {"steel_resistance": steel, "steel_utilization": 100.0 * highest / steel, "cone_characteristic": cone_k}
    result["cone_resistance"] = quake * cone_k / factor["cone"]
    result["cone_utilization"] = 100.0 * tension / result["cone_resistance"]
    critical = ANCHORS[kind][2] * depth
    bonded = kind.startswith("bonded")
    roomy = (not edges or min(edges) >= 1.5 * critical) and thick >= (2.0 * least if bonded else 2.0 * depth)
    if v["splitting"] == "check" and not roomy:
        gain = min((thick / least) ** (2.0 / 3.0), (2.0 * depth / least) ** (2.0 / 3.0) if bonded else 1.5)
        share, less = cone(2.0 * critical, sides, shift)
        split = gain * base * math.sqrt(strength) * depth**1.5 * share * less * spalling(depth) / 1000.0
        result["split_resistance"] = quake * split / factor["split"]
        result["split_utilization"] = 100.0 * tension / result["split_resistance"]
    if kind == "bonded":
        d = v["bolt_diameter"]
        if d is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a bonded anchor needs bolt_diameter.",
                hint="Give the diameter of the threaded rod.",
            )
        given = (v["bond_strength"], v["bond_strength_uncracked"])
        if (given[0] is None) != (given[1] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give both bond_strength and bond_strength_uncracked.",
                hint="The approval lists them for cracked and uncracked concrete. Without an approval leave both out.",
            )
        if given[0] is None:
            if v["cube_strength"] < 25.0 or depth > 20.0 * d * (1.0 + 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the bond strengths of the standard need C25 and an embedment of at most 20 diameters.",
                    hint="Give the bond strengths from the approval of the anchor.",
                )
            less = (0.4 if v["sustained_tension"] > 0.0 else 1.0) * (0.8 if seismic else 1.0)
            low, high = _BOND[v["environment"]]
            bond = less * (low if cracked else high)
        else:
            bond, high = given if cracked else (given[1], given[1])
        reach = min(20.0 * d * math.sqrt(high / 7.5), 3.0 * depth)
        short = narrow_depth(depth, reach, sides)
        reach *= short / depth
        share, less = cone(reach, sides, shift)
        one = math.pi * d * depth * bond / 1000.0
        k = 2.3 if cracked else 3.2
        root = math.sqrt(number)
        start = max(root - (root - 1.0) * (d * bond / (k * math.sqrt(depth * strength))) ** 1.5, 1.0)
        gaps = [s for _, s, _, _ in sides if s is not None]
        apart = min(sum(gaps) / len(gaps) / reach, 1.0) if gaps else 1.0
        group = max(start - math.sqrt(apart) * (start - 1.0), 1.0)
        bond_k = math.pi * d * short * bond / 1000.0 * share * less * group * spalling(short)
        result["bond_used"] = bond
        result["bond_characteristic"] = bond_k
        result["bond_resistance"] = quake * bond_k / factor["bond"]
        result["bond_utilization"] = 100.0 * tension / result["bond_resistance"]
        result["sustained_utilization"] = 100.0 * v["sustained_tension"] / (0.55 * one / factor["bond"])
    result["utilization"] = max(x for name, x in result.items() if name.endswith("_utilization"))
    if result["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "anchor_overloaded",
            f"The worst check is used to {result['utilization']:.4g} %. Use more, deeper or larger anchors, or keep further from the edge.",
        )
    d = v["bolt_diameter"] or 0.0
    closest = max(10.0 * d, 2.0 * depth) if kind == "expansion" else max(6.0 * d, depth)
    apart = max(6.0 * d, depth)
    if (edges and min(edges) < closest) or any(s is not None and s < apart for _, s, _, _ in sides):
        ctx.warn(
            "layout_too_tight",
            f"Without an approval the anchors need {closest:g} mm to the edge and {apart:g} mm between them (6.1.10, 6.2.13, Table 7.1.2).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Post-installed anchors in tension (JGJ 145)",
        version="1.0.0",
        summary="Design resistance of undercut, expansion and bonded anchors in tension for steel failure, concrete cone, splitting and bond, for one anchor or a rectangular group, to JGJ 145-2013, 6.1 and 6.2.",
        keywords=(
            "膨胀螺栓",
            "膨胀螺栓拉力",
            "expansion bolt",
            "post-installed anchor",
            "anchor in tension",
            "concrete cone",
            "expansion anchor",
            "undercut anchor",
            "chemical anchor",
            "adhesive anchor",
            "splitting failure",
            "anchor group",
            "后锚固",
            "锚栓受拉",
            "混凝土锥体破坏",
            "劈裂破坏",
            "化学锚栓",
            "膨胀型锚栓",
            "扩底锚栓",
            "群锚",
            "JGJ 145",
        ),
        inputs=(
            ANCHOR,
            MEMBER,
            positive(
                "group_tension", "Design tension on all anchors together, with the importance factor.", "kN", "N_g"
            ),
            positive(
                "highest_tension",
                "Design tension on the most loaded anchor. Without it 1.1 times the mean is used, as 5.2.1 asks.",
                "kN",
                "N_h",
                False,
            ),
            Param(
                "count_1",
                "Anchors in direction 1.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one",
            ),
            Param(
                "count_2",
                "Anchors in direction 2.",
                unit="1",
                symbol="n_2",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one",
            ),
            positive("spacing_1", "Spacing in direction 1.", "mm", "s_1", False),
            positive("spacing_2", "Spacing in direction 2.", "mm", "s_2", False),
            positive(
                "edge_1",
                "Distance from the outer anchors to the edge in direction 1. Leave an edge out when it is far away.",
                "mm",
                "c_1",
                False,
            ),
            positive("edge_1_far", "Distance to the opposite edge in direction 1.", "mm", "c_1f", False),
            positive("edge_2", "Distance to the edge in direction 2.", "mm", "c_2", False),
            positive("edge_2_far", "Distance to the opposite edge in direction 2.", "mm", "c_2f", False),
            zero(
                "eccentricity_1",
                "Distance in direction 1 from the resultant tension to the centre of the tensioned anchors.",
                "mm",
                "e_1",
                "load through the centre",
            ),
            zero("eccentricity_2", "The same in direction 2.", "mm", "e_2", "load through the centre"),
            positive("embedment", "Effective embedment.", "mm", "h_ef"),
            positive("member_thickness", "Thickness of the concrete member.", "mm", "h"),
            positive(
                "cube_strength",
                "Characteristic cube strength of the concrete, the number after C in the grade.",
                "MPa",
                "f_cu",
            ),
            CRACKED,
            SEISMIC,
            positive("bolt_yield", "Characteristic yield strength of the bolt, 640 MPa for grade 8.8.", "MPa", "f_yk"),
            positive("bolt_area", "Stressed area of one bolt.", "mm**2", "A_s"),
            positive(
                "bolt_diameter",
                "Diameter of the bolt or rod. Needed for bonded anchors.",
                "mm",
                "d",
                False,
                metric_thread=True,
            ),
            Param(
                "dense_bars",
                "Closely spaced bars around the anchor: less than 150 mm apart, or less than 100 mm for bars up to 10 mm. They weaken a shallow cone.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the lower resistance",
            ),
            Param(
                "splitting",
                "Check of splitting. not_needed: reinforcement keeps the cracks to 0.3 mm and the anchor is made for cracked concrete (6.1.11).",
                kind="choice",
                choices=("check", "not_needed"),
                default="check",
                default_reason="the check is made",
            ),
            Param(
                "environment",
                "Place of a bonded anchor without its own bond strengths.",
                kind="choice",
                choices=("outdoor", "indoor"),
                default="outdoor",
                default_reason="the lower bond strength",
            ),
            positive(
                "bond_strength",
                "Characteristic bond strength in cracked concrete from the approval, with its reductions for sustained load and earthquake.",
                "MPa",
                "τ_cr",
                False,
            ),
            positive("bond_strength_uncracked", "The same in uncracked concrete.", "MPa", "τ_ucr", False),
            zero(
                "sustained_tension",
                "Permanent part of the design tension on the most loaded bonded anchor.",
                "kN",
                "N_l",
                "no permanent tension",
            ),
        ),
        outputs=(
            Output("utilization", "Worst of all checks.", "percent", "η"),
            Output("steel_resistance", "Design resistance of one bolt.", "kN", "N_Rds"),
            Output("steel_utilization", "Most loaded bolt over this resistance.", "percent", "η_s"),
            Output(
                "cone_characteristic",
                "Characteristic resistance of the concrete cone of the group, for C-8705.",
                "kN",
                "N_Rkc",
            ),
            Output("cone_resistance", "Design resistance of the concrete cone.", "kN", "N_Rdc"),
            Output("cone_utilization", "Group tension over this resistance.", "percent", "η_c"),
            Output("split_resistance", "Design resistance against splitting.", "kN", "N_Rdsp"),
            Output("split_utilization", "Group tension over this resistance.", "percent", "η_sp"),
            Output("bond_used", "Bond strength behind the results.", "MPa", "τ_Rk"),
            Output(
                "bond_characteristic", "Characteristic resistance of bond and cone together, for C-8705.", "kN", "N_Rkp"
            ),
            Output("bond_resistance", "Design resistance of bond and cone together.", "kN", "N_Rdp"),
            Output("bond_utilization", "Group tension over this resistance.", "percent", "η_p"),
            Output(
                "sustained_utilization", "Permanent tension over what the bond may carry for years.", "percent", "η_l"
            ),
        ),
        formulas=(
            "N_Rds = k·f_yk·A_s/γ_Rs ≥ N_h, N_h = 1.1·N_g/n when not given",
            "N_Rkc = k_c·√f_cu·h_ef^1.5·(A_cN/A0_cN)·ψ_s·ψ_re·ψ_ec, A0_cN = (3·h_ef)²",
            "k_c = 7.0 cracked, 9.8 uncracked; f_cu times 0.95 from 45 to 60 MPa",
            "ψ_s = 0.7 + 0.3·c/(1.5·h_ef) ≤ 1, ψ_re = 0.5 + h_ef/200 ≤ 1, ψ_ec = 1/(1 + 2·e/(3·h_ef))",
            "N_Rdc = k·N_Rkc/γ_Rc ≥ N_g",
            "splitting: N_Rkc with 2·c_crsp for 3·h_ef, times (h/h_min)^(2/3)",
            "N_Rkp = π·d·h_ef·τ_Rk·(A_pN/A0_pN)·ψ_s·ψ_g·ψ_ec·ψ_re, s_crNp = 20·d·√(τ_ucr/7.5) ≤ 3·h_ef",
            "N_l ≤ 0.55·π·d·h_ef·τ_Rk/γ_Rp",
        ),
        assumptions=(
            "The plate is stiff and the anchors form a rectangle.",
            "Without closer data the smallest thickness of the concrete is twice the embedment and at least 100 mm.",
            "With three or four near edges the depth is reduced as in 6.1.9.",
            "For a bonded anchor the spacing of the bond check uses the uncracked bond strength.",
            "The factor k for earthquake and the lower bond strength of Table 6.2.5 are both applied.",
        ),
        limitations=(
            SCOPE,
            "The standard covers reinforced concrete of C20 to C60 and design lives as in its Table 4.2.1. It has no rules for masonry or light concrete.",
            "Shear and tension with shear are in C-8705. A bolt cast in before the pour is not a post-installed anchor.",
            "The anchors must be suited for cracked concrete when that state is chosen, and for earthquake when that load case is chosen.",
            "The strength of the plate and of the member itself is not checked.",
        ),
        sources=(
            jgj145(
                "4.3, 5.2, 6.1.1 to 6.1.12, 6.2.1 to 6.2.15, 7.1",
                "Partial factors, distribution of the load, steel, cone, splitting and bond.",
            ),
        ),
        related=(
            "mechanical/C-8705",
            "mechanical/C-8706",
            "mechanical/C-4508",
            "mechanical/C-8606",
        ),
        formula=_formula,
    )
)
