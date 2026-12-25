"""mechanical/C-6309 — Micropile bond length and group capacity (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_micropiles, positive, zero
from ._ground import _between as between

CALC_ID = "mechanical/C-6309"

# Ground and drilling type: nominal bond strength, kPa, Table 5-3.
_BOND = {
    "soft_clay": ((35, 70), (35, 95), (50, 120), (50, 145)),
    "stiff_clay": ((50, 120), (70, 190), (95, 190), (95, 190)),
    "loose_sand": ((70, 145), (70, 190), (95, 190), (95, 240)),
    "dense_sand": ((95, 215), (120, 360), (145, 360), (145, 385)),
    "gravel": ((95, 265), (120, 360), (145, 360), (145, 385)),
    "glacial_till": ((95, 190), (95, 310), (120, 310), (120, 335)),
    "soft_shale": ((205, 550),),
    "hard_shale": ((515, 1380),),
    "limestone": ((1035, 2070),),
    "sandstone": ((520, 1725),),
    "granite": ((1380, 4200),),
}
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    bond, place = v["bond_strength"], v["range_place"]
    if (bond is None) == (v["ground"] is None):
        raise CalcError(
            "missing_input" if bond is None else "invalid_value",
            f"{CALC_ID}: give bond_strength or ground, one of the two.",
            hint="ground takes the bond strength from Table 5-3.",
        )
    if bond is None:
        rows, index = _BOND[v["ground"]], "ABCD".index(v["grouting"])
        if index >= len(rows):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table has only type A for rock.",
                hint="In rock the grout is placed by gravity. Set grouting to A.",
            )
        low, high = rows[index]
        bond = low + place * (high - low)
        if place > 0.5:
            ctx.warn(
                "high_bond", "The manual advises no more than the middle of the range without experience at the site."
            )
    size, safety = v["bond_diameter"] / 1000.0, v["safety_factor"]
    around = math.pi * size * bond / safety
    result = {"bond_strength_used": bond, "load_per_metre": around}
    if v["load"] is None and v["bond_length"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give load, bond_length or both.",
            hint="load gives the needed bond length, bond_length the allowable load.",
        )
    if v["load"] is not None:
        result = {"needed_length": v["load"] / around, **result}
    if v["bond_length"] is not None:
        single = around * v["bond_length"]
        result["allowable_load"] = single
        if v["load"] is not None:
            result["utilization"] = use = 100.0 * v["load"] / single
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    names = ("pile_count", "spacing", "group_width", "group_length", "group_depth")
    given = [n for n in names if v[n] is not None]
    if not given:
        return result
    lost = [n for n in names if v[n] is None] + ([] if v["bond_length"] is not None else ["bond_length"])
    clay = v["group_soil"] == "clay"
    if clay and v["side_strength"] is None:
        lost.append("side_strength")
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the group also needs {', '.join(lost)}.",
            hint="Leave out all inputs of the group for a single micropile.",
        )
    short, long = sorted((v["group_width"], v["group_length"]))
    deep, count = v["group_depth"], v["pile_count"]
    ratio = v["spacing"] / v["bond_diameter"] * 1000.0
    alone = count * single
    if v["direction"] == "compression":
        if clay:
            su = v["side_strength"]
            base = v["base_strength"] if v["base_strength"] is not None else su
            factor = 1.0
            if v["cap_contact"] == "none" and su <= 95.0:
                if ratio < 2.5 * (1.0 - 1e-9):
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: the piles stand closer than 2.5 diameters.",
                        hint="Move them apart. The rule for soft clay starts there.",
                    )
                factor = between(ratio, (2.5, 3.0, 6.0), (0.65, 0.70, 1.0))
            shape = 1.0 + 0.2 * short / long
            bearing = 5.0 * shape * (1.0 + 0.2 * deep / short) if deep / short <= 2.5 else 7.5 * shape
            block = ((2.0 * short + 2.0 * long) * deep * su + short * long * bearing * base) / 2.0
            result |= {"group_factor": factor, "block_load": block}
            group = min(factor * alone, block)
        else:
            if ratio < 3.0 * (1.0 - 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the piles stand closer than 3 diameters.",
                    hint="From 3 diameters on a group in sand carries as much as its single piles.",
                )
            result["group_factor"] = 1.0
            group = alone
    else:
        if clay:
            block = (2.0 * deep * (short + long) * v["side_strength"] + v["block_weight"]) / 2.0
        else:
            if v["unit_weight"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: uplift in sand needs unit_weight.",
                    hint="Take the buoyant unit weight below the water table.",
                )
            low, high = short * long, (short + deep / 2.0) * (long + deep / 2.0)
            block = (low + high + math.sqrt(low * high)) * deep * v["unit_weight"] / 3.0
        result["block_load"] = block
        group = min(alone, block)
    result["group_load"] = group
    if v["group_demand"] is not None:
        result["group_use"] = use = 100.0 * v["group_demand"] / group
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("group_overloaded", f"The load is {use:.4g} % of the allowable load of the group.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Micropile bond length and group capacity (FHWA)",
        version="1.0.0",
        summary="Bond length that a micropile needs for its load, and the capacity of a micropile group in compression and uplift, by the FHWA micropile manual.",
        keywords=(
            "micropile",
            "bond length",
            "grout to ground bond",
            "bond strength",
            "pile group",
            "group uplift",
            "block failure",
            "微型桩",
            "粘结段长度",
            "注浆体与地层粘结强度",
            "群桩效应",
            "群桩抗拔",
            "整体破坏",
        ),
        inputs=(
            positive("bond_diameter", "Diameter of the drill hole in the bond length.", "mm", "D_b"),
            positive("load", "Load on one micropile, unfactored.", "kN", "P", False),
            positive("bond_length", "Bond length that is planned.", "m", "L_b", False),
            Param(
                "ground",
                "Ground around the bond length, for the bond strength of Table 5-3. dense_sand: sand with gravel, medium to very dense. granite: also basalt, fresh to moderately fractured.",
                kind="choice",
                choices=(
                    "soft_clay",
                    "stiff_clay",
                    "loose_sand",
                    "dense_sand",
                    "gravel",
                    "glacial_till",
                    "soft_shale",
                    "hard_shale",
                    "limestone",
                    "sandstone",
                    "granite",
                ),
                required=False,
            ),
            Param(
                "grouting",
                "A: grout by gravity only; B: pressure through the casing; C: one later injection; D: repeated injection through sleeves.",
                kind="choice",
                choices=("A", "B", "C", "D"),
                default="A",
                default_reason="the lowest bond strength",
            ),
            Param(
                "range_place",
                "Place in the range that the table gives: 0 is the low end, 1 the high end.",
                unit="1",
                symbol="p_r",
                default=0.0,
                default_reason="the low end is on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "bond_strength",
                "Nominal bond strength from tests or experience. Use this or ground.",
                "kPa",
                "α_b",
                False,
            ),
            positive(
                "safety_factor",
                "Safety factor on the bond. The manual takes 2.5 in soil that creeps.",
                "1",
                "F_S",
                default=2.0,
                default_reason="FHWA NHI-05-039, 5.9.1",
            ),
            Param(
                "direction",
                "Group: direction of the load.",
                kind="choice",
                choices=("compression", "uplift"),
                default="compression",
                default_reason="the usual case",
            ),
            Param(
                "group_soil",
                "Group: clay or sand.",
                kind="choice",
                choices=("clay", "sand"),
                default="clay",
                default_reason="it asks for more checks",
            ),
            Param(
                "pile_count",
                "Group: number of micropiles.",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=2.0,
            ),
            positive("spacing", "Group: smallest distance between axes.", "m", "s", False),
            positive("group_width", "Group: width over the outer faces of the piles.", "m", "B_g", False),
            positive("group_length", "Group: length over the outer faces of the piles.", "m", "L_g", False),
            positive("group_depth", "Group: depth of the piles in the ground.", "m", "D", False),
            positive(
                "side_strength",
                "Group in clay: mean undrained strength along the sides of the block.",
                "kPa",
                "s_u1",
                False,
            ),
            positive(
                "base_strength",
                "Group in clay: undrained strength below the block. Without it, side_strength.",
                "kPa",
                "s_u2",
                False,
            ),
            Param(
                "cap_contact",
                "Group in clay: does the cap lie firmly on the ground?",
                kind="choice",
                choices=("firm", "none"),
                default="none",
                default_reason="then soft clay reduces the group",
            ),
            positive("unit_weight", "Uplift in sand: effective unit weight of the soil.", "kN/m**3", "γ", False),
            zero(
                "block_weight",
                "Uplift in clay: effective weight of the cap and of the soil block with the piles.",
                "kN",
                "W_g",
                "left out, on the safe side",
            ),
            positive("group_demand", "Load on the group, unfactored.", "kN", "P_G", False),
        ),
        outputs=(
            Output("needed_length", "Bond length that the load needs.", "m", "L_n"),
            Output("allowable_load", "Allowable load of one micropile with bond_length.", "kN", "P_a"),
            Output("utilization", "Load over the allowable load of one micropile.", "percent", "η"),
            Output("bond_strength_used", "Nominal bond strength that was used.", "kPa", "α_1"),
            Output("load_per_metre", "Allowable load for each metre of bond length.", "kN/m", "p_a"),
            Output("group_load", "Allowable load of the group.", "kN", "Q_G"),
            Output("group_use", "Load over the allowable load of the group.", "percent", "η_G"),
            Output("group_factor", "Efficiency of the group.", "1", "η_g"),
            Output("block_load", "Allowable load of the soil block with the piles.", "kN", "Q_b"),
        ),
        formulas=(
            "L_n = P·F_S/(α_1·π·D_b)",
            "P_a = α_1·π·D_b·L_b/F_S",
            "compression: Q_G = min(η_g·n·P_a, Q_b)",
            "Q_b = (2·(B_g + L_g)·D·s_u1 + B_g·L_g·N_c·s_u2)/2",
            "N_c = 5·(1 + 0.2·B_g/L_g)·(1 + 0.2·D/B_g); D/B_g above 2.5: 7.5·(1 + 0.2·B_g/L_g)",
            "uplift, clay: Q_b = (2·D·(B_g + L_g)·s_u1 + W_g)/2",
            "uplift, sand: Q_b = (A_1 + A_2 + √(A_1·A_2))·D·γ/3",
            "A_1 = B_g·L_g, A_2 = (B_g + D/2)·(L_g + D/2)",
        ),
        assumptions=(
            "The bond stress is even along the bond length. The tip gives nothing.",
            "η_g is 1 when the cap lies firmly on the ground or the clay is stronger than 95 kPa; else 0.65, 0.70 and 1.0 at 2.5, 3 and 6 diameters, with straight lines between them.",
            "The safety factor is 2 for a block in clay and 1 for the weight of a block of sand, as in the manual.",
        ),
        limitations=(
            SCOPE,
            "Test loads on site must prove the bond.",
            "A weak layer below the group needs its own check (5.9.3 of the manual, equation 5-15).",
            "The bond strength of rock holds for fresh to moderately fractured rock without soft seams.",
        ),
        sources=(
            fhwa_micropiles(
                "5.9.1 to 5.9.4, Table 5-3, equations 5-9 to 5-17", "Bond strength, bond length and group capacity."
            ),
        ),
        related=(
            "mechanical/C-6308",
            "mechanical/C-6207",
            "mechanical/C-6208",
            "mechanical/C-7204",
        ),
        formula=_formula,
    )
)
