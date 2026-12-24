"""mechanical/C-6002 — Check of pile loads against the capacity (GB 55003, JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj94, jgj406, positive, zero
from ._piles import SCOPE

CALC_ID = "mechanical/C-6002"


def _formula(v, ctx):
    capacity, mean = v["pile_capacity"], v["mean_load"]
    top = v["max_load"] if v.get("max_load") is not None else mean
    if top < mean * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the largest load is smaller than the mean load.",
            hint="Take both values from the same combination.",
        )
    quake = v["combination"] == "earthquake"
    k_mean, k_top = (1.25, 1.5) if quake else (1.0, 1.2)
    use_mean, use_top = 100.0 * mean / (k_mean * capacity), 100.0 * top / (k_top * capacity)
    uses = [use_mean, use_top]
    result = {}
    side, side_capacity = v["horizontal_load"], v.get("horizontal_capacity")
    if side > 0.0 and side_capacity is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: horizontal_capacity is needed to check the horizontal load.",
            hint="Take it from a load test or from a calculation of the pile under horizontal load.",
        )
    if side_capacity is not None:
        k_side = 1.25 if quake and v["horizontal_rule"] == "pipe_pile" else 1.0
        use_side = 100.0 * side / (k_side * side_capacity)
        uses.append(use_side)
        result["horizontal_utilization"] = use_side
    use = max(uses)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "overloaded", f"The governing check reaches {use:.4g} %. Add piles, move them apart or make them longer."
        )
    return {
        "utilization": use,
        "mean_utilization": use_mean,
        "max_utilization": use_top,
        "mean_limit": k_mean * capacity,
        "max_limit": k_top * capacity,
        "needed_capacity": max(mean / k_mean, top / k_top),
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Check of pile loads against the capacity (GB 55003, JGJ 94)",
        version="1.0.0",
        summary="Checks the mean and the largest load on the piles of a group against the characteristic capacity, with or without an earthquake, and the horizontal load on a pile.",
        keywords=(
            "pile capacity check",
            "pile group",
            "eccentric load",
            "1.2R",
            "seismic pile check",
            "桩基竖向承载力",
            "承载力特征值",
            "轴心竖向力",
            "偏心竖向力",
            "地震组合",
            "水平承载力",
            "单桩受力",
            "GB 55003",
            "JGJ 94",
        ),
        inputs=(
            positive("pile_capacity", "Characteristic capacity of one pile, half of the ultimate one.", "kN", "R"),
            positive("mean_load", "Mean load on the piles.", "kN", "N_k"),
            positive(
                "max_load", "Largest load on a pile. Leave it out when the load is central.", "kN", "N_kmax", False
            ),
            Param(
                "combination",
                "Combination of the loads: basic, or with an earthquake. Both use characteristic values.",
                kind="choice",
                choices=("basic", "earthquake"),
                default="basic",
                default_reason="loads without an earthquake",
            ),
            zero("horizontal_load", "Horizontal load on a pile.", "kN", "H_ik", "no horizontal load"),
            positive(
                "horizontal_capacity", "Characteristic horizontal capacity of a pile in the group.", "kN", "R_h", False
            ),
            Param(
                "horizontal_rule",
                "Rule for the horizontal load in an earthquake: general, or pipe_pile for the higher limit of JGJ/T 406.",
                kind="choice",
                choices=("general", "pipe_pile"),
                default="general",
                default_reason="GB 55003-2021, 5.2.3, gives no increase",
            ),
        ),
        outputs=(
            Output("utilization", "Governing load over its limit.", "percent", "η"),
            Output("mean_utilization", "Mean load over its limit.", "percent", "η_m"),
            Output("max_utilization", "Largest load over its limit.", "percent", "η_x"),
            Output("mean_limit", "Limit for the mean load.", "kN", "R_m"),
            Output("max_limit", "Limit for the largest load.", "kN", "R_x"),
            Output(
                "needed_capacity", "Characteristic capacity that a pile needs for these vertical loads.", "kN", "R_n"
            ),
            Output("horizontal_utilization", "Horizontal load over its limit.", "percent", "η_h"),
        ),
        formulas=(
            "N_k ≤ R_m, N_kmax ≤ R_x, H_ik ≤ R_h",
            "basic: R_m = R, R_x = 1.2·R",
            "earthquake: R_m = 1.25·R, R_x = 1.5·R",
            "pipe piles in an earthquake: H_ik ≤ 1.25·R_h",
            "R_n = max(N_k/(R_m/R), N_kmax/(R_x/R))",
            "η = max(N_k/R_m, N_kmax/R_x, H_ik/R_h)",
        ),
        assumptions=(
            "All loads are characteristic values, and the capacity is the ultimate capacity over a safety factor of 2.",
            "The loads come from a group with a rigid cap.",
        ),
        limitations=(
            SCOPE,
            "Piles that are pulled need the uplift check instead.",
            "The strength of the pile itself and the settlement are separate checks.",
            "Whether the earthquake check can be left out (JGJ 94-2008, 5.1.2) is not decided here.",
        ),
        sources=(
            gb55003("5.2.1 to 5.2.3", "Limits for the mean, the largest and the horizontal load."),
            jgj94("5.2.1", "The same limits, now replaced by GB 55003."),
            gb50007("8.5.5", "Limits without an earthquake."),
            jgj406("5.2.2", "Horizontal limit of 1.25·R_h for pipe piles in an earthquake."),
        ),
        related=(
            "mechanical/C-6001",
            "mechanical/C-6101",
            "mechanical/C-6007",
            "mechanical/C-6111",
        ),
        formula=_formula,
    )
)
