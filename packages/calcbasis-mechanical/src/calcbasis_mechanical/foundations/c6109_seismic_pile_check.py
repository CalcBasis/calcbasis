"""mechanical/C-6109 — Seismic check of piles without liquefaction (GB 50011)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, gb55003, jgj94, positive

CALC_ID = "mechanical/C-6109"
SCOPE = "Follows GB 50011-2010 (2016) with GB 55003-2021. Regional codes may set other values."


def _formula(v, ctx):
    result = {"seismic_capacity": 1.25 * v["pile_capacity"], "edge_capacity": 1.5 * v["pile_capacity"]}
    uses = {}
    if v["mean_load"] is not None:
        uses["mean_use"] = v["mean_load"] / result["seismic_capacity"]
    if v["largest_load"] is not None:
        uses["edge_use"] = v["largest_load"] / result["edge_capacity"]
    shear = v["base_shear"]
    if shear is not None:
        lost = [n for n in ("pile_count", "lateral_resistance") if v[n] is None]
        if v["shear_share"] == "with_basement":
            lost += [n for n in ("building_height", "basement_depth") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check of the base shear also needs {', '.join(lost)}.",
                hint="Give them, or leave base_shear out.",
            )
        share = 1.0
        if v["shear_share"] == "with_basement":
            result["formula_share"] = share = 0.2 * math.sqrt(v["building_height"]) / v["basement_depth"] ** 0.25
            share = min(max(share, 0.3), 0.9)
            if v["building_height"] > 45.0 * (1.0 + 1e-9):
                ctx.warn(
                    "tall_building",
                    "The formula comes from buildings up to 45 m high. The piles take 0.9 of the shear here.",
                )
                share = 0.9
        each = share * shear / v["pile_count"]
        lateral = 1.25 * v["lateral_resistance"]
        result |= {"pile_share": share, "pile_shear": each, "lateral_capacity": lateral}
        uses["lateral_use"] = each / lateral
    if uses:
        result |= {name: 100.0 * use for name, use in uses.items()}
        result["utilization"] = use = 100.0 * max(uses.values())
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic check of piles without liquefaction (GB 50011)",
        version="1.0.0",
        summary="Vertical and lateral seismic capacity of piles below a low cap, and the part of the earthquake shear that the piles take beside the soil in front of a basement, to GB 50011-2010, 4.4.2.",
        keywords=(
            "seismic pile check",
            "earthquake pile",
            "base shear on piles",
            "basement passive soil",
            "lateral load share",
            "桩基抗震验算",
            "抗震承载力提高",
            "单桩抗震承载力",
            "地震剪力分担",
            "地下室外墙土抗力",
            "低承台桩基",
            "GB 50011",
        ),
        inputs=(
            positive("pile_capacity", "Characteristic capacity of a pile without an earthquake.", "kN", "R_a"),
            positive("mean_load", "Mean load on a pile in the seismic combination.", "kN", "N_Ek", False),
            positive("largest_load", "Load on the most loaded pile in the seismic combination.", "kN", "N_Emax", False),
            positive(
                "base_shear", "Earthquake shear at the base of the structure, characteristic value.", "kN", "V_0", False
            ),
            Param("pile_count", "Number of piles.", unit="1", symbol="n", whole=True, required=False, hard_min=1.0),
            positive(
                "lateral_resistance",
                "Characteristic lateral resistance of a pile without an earthquake (C-6601, C-6603), not yet raised by 1.25.",
                "kN",
                "R_h",
                False,
            ),
            Param(
                "shear_share",
                "piles_only: the piles take the whole shear. with_basement: the soil in front of and beside a basement helps, for well compacted fill.",
                kind="choice",
                choices=("piles_only", "with_basement"),
                default="piles_only",
                default_reason="on the safe side",
            ),
            positive("building_height", "Height of the building above the ground.", "m", "H", False),
            positive("basement_depth", "Depth of the basement in the ground.", "m", "d_f", False),
        ),
        outputs=(
            Output("seismic_capacity", "Seismic capacity for the mean load.", "kN", "R_aE"),
            Output("edge_capacity", "Limit for the most loaded pile.", "kN", "R_max"),
            Output("utilization", "Largest of the uses.", "percent", "η"),
            Output("mean_use", "Mean load over its limit.", "percent", "η_1"),
            Output("edge_use", "Largest load over its limit.", "percent", "η_2"),
            Output("lateral_use", "Shear of a pile over its lateral capacity.", "percent", "η_3"),
            Output("pile_share", "Part of the shear that the piles take.", "1", "λ_p"),
            Output("formula_share", "This part by the formula, before the limits.", "1", "λ_f"),
            Output("pile_shear", "Shear of one pile.", "kN", "V_1"),
            Output("lateral_capacity", "Seismic lateral capacity of a pile.", "kN", "R_hE"),
        ),
        formulas=(
            "R_aE = 1.25·R_a, R_max = 1.5·R_a",
            "R_hE = 1.25·R_h",
            "λ_f = 0.2·√H/d_f^0.25, H and d_f in m",
            "with_basement: λ_p = λ_f within 0.3 to 0.9",
            "piles_only: λ_p = 1",
            "V_1 = λ_p·V_0/n",
            "η_1 = N_Ek/R_aE, η_2 = N_Emax/R_max, η_3 = V_1/R_hE",
            "η = max(η_1, η_2, η_3)",
        ),
        assumptions=(
            "All piles take the same shear.",
            "The formula for the share of the piles is quoted in the commentary of the code from a Japanese rule of 1984. It rests on towers of 14 m by 14 m with 3 to 10 floors and 1 to 4 basements in soil with blow counts of 10 to 20.",
        ),
        limitations=(
            SCOPE,
            "Friction between the soil and the base of the cap does not count in an earthquake (4.4.2).",
            "The fill around the cap or basement must be compacted as GB 50007 asks. Otherwise use piles_only.",
            "For soil that liquefies see mechanical/C-6108; then the soil in front should not count at a shallow cap.",
            "4.4.1 frees some low buildings on good ground from this check.",
        ),
        sources=(
            gb50011("4.4.2 and commentary", "Gain of 25 %, and the share of the piles in the shear."),
            jgj94("5.2.1", "Limits for the mean and the largest load."),
            gb55003("5.2.1 to 5.2.3", "The same limits, mandatory."),
        ),
        related=(
            "mechanical/C-6002",
            "mechanical/C-6108",
            "mechanical/C-6603",
            "mechanical/C-6601",
        ),
        formula=_formula,
    )
)
