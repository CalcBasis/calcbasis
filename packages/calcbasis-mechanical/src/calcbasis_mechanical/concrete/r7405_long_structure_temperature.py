"""mechanical/R-7405 — Temperature and shrinkage of a long structure (JGJ 369)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    gb50010,
    modulus_of_concrete,
    statics,
)
from ._prestress import (
    jgj369,
    signed,
)

CALC_ID = "mechanical/R-7405"


def _formula(v, ctx):
    place = v["place"]
    if place == "underground":
        if v["mean_air"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a structure deep in the ground needs mean_air.",
                hint="Mean temperature of the air over many years.",
            )
        warm = cold = v["mean_air"]
    else:
        if v["warmest"] is None or v["coldest"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give warmest and coldest.",
                hint="outdoor: basic air temperatures of the place. indoor: your own mean temperatures of the structure.",
            )
        warm, cold = v["warmest"], v["coldest"]
    early, late = v["closing_min"], v["closing_max"]
    if cold > warm or early > late:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a lowest temperature is above the highest one.",
            hint="Check the order of the temperatures.",
        )
    alpha = v["expansion"]
    rise, fall = warm - early, late - cold
    shrink = v["shrinkage"] / alpha
    total = fall + shrink
    modulus = modulus_of_concrete(v["concrete"])
    pull_strength = CONCRETE[v["concrete"]][2]
    strain = alpha * max(total, 0.0)
    pull = modulus * strain * v["restraint"] * v["creep_factor"]
    push = modulus * alpha * max(rise, 0.0) * v["restraint"] * v["creep_factor"]
    net = pull - v["prestress"]
    if net > pull_strength * (1.0 + 1e-9):
        ctx.warn(
            "cracks",
            "The pull that is left is above the characteristic tensile strength, so the concrete will crack. Use more prestress, less restraint or a later closing strip.",
        )
    if fall < 0.0:
        ctx.warn("closed_in_the_cold", "The structure is closed colder than it ever gets, so the season gives no drop.")
    result = {
        "total_drop": total,
        "season_drop": fall,
        "season_rise": rise,
        "shrinkage_drop": shrink,
        "tension": pull,
        "compression": push,
        "net_tension": net,
        "needed_prestress": max(pull - pull_strength, 0.0),
        "prestress_without_tension": pull,
        "free_strain": strain,
    }
    if v["length"] is not None:
        result["free_shortening"] = 1000.0 * v["length"] * strain
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Temperature and shrinkage of a long structure (JGJ 369)",
        version="1.0.0",
        summary="Equal temperature drop of a long concrete structure from the seasons and from shrinkage, the pull it causes when the structure is held, and the prestress against it, to JGJ 369, 7.3.",
        keywords=(
            "long structure",
            "temperature action",
            "shrinkage",
            "equivalent temperature drop",
            "restraint",
            "creep factor",
            "expansion joint",
            "超长结构",
            "温度作用",
            "收缩当量温差",
            "综合等效温差",
            "预应力",
            "后浇带",
            "JGJ 369",
        ),
        inputs=(
            Param(
                "place",
                "outdoor: open to the air. indoor: with your own mean temperatures of the structure. underground: more than 10 m below the ground.",
                kind="choice",
                choices=("outdoor", "indoor", "underground"),
            ),
            Param(
                "warmest",
                "Highest mean temperature of the structure. outdoor: highest basic air temperature.",
                unit="degC",
                symbol="T_max",
                required=False,
            ),
            Param(
                "coldest",
                "Lowest mean temperature of the structure. outdoor: lowest basic air temperature.",
                unit="degC",
                symbol="T_min",
                required=False,
            ),
            Param(
                "mean_air",
                "underground: mean air temperature over many years.",
                unit="degC",
                symbol="T_avg",
                required=False,
            ),
            signed("closing_min", "Lowest temperature at which the structure may be closed.", "degC", "T_0min"),
            signed("closing_max", "Highest temperature at which the structure may be closed.", "degC", "T_0max"),
            not_negative(
                "shrinkage",
                "Shrinkage strain of the concrete that is still to come after closing, from tests or a formula (mechanical/R-1102).",
                "1",
                "ε_sh",
            ),
            CONCRETE_GRADE,
            Param(
                "restraint",
                "How much the structure is held: 0 is free, 1 is fully held. From a model of the structure.",
                unit="1",
                symbol="R",
                default=1.0,
                default_reason="fully held, the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "creep_factor",
                "Factor on the elastic stress for creep, from experience. The standard gives no value.",
                unit="1",
                symbol="k_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            zero("prestress", "Mean compression from prestress after all losses.", "MPa", "σ_pc", "no prestress"),
            Param(
                "expansion",
                "Thermal expansion of the concrete.",
                unit="1/K",
                symbol="α_c",
                default=1e-05,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("length", "Length of the structure, for its free shortening.", "m", "L", False),
        ),
        outputs=(
            Output("total_drop", "Equal temperature drop from season and shrinkage.", "delta_degC", "ΔT_st"),
            Output("season_drop", "Largest drop from the season.", "delta_degC", "ΔT_c"),
            Output("season_rise", "Largest rise from the season.", "delta_degC", "ΔT_h"),
            Output("shrinkage_drop", "Temperature drop that equals the shrinkage.", "delta_degC", "ΔT_s"),
            Output("tension", "Pull in the concrete from the drop.", "MPa", "σ_t"),
            Output("compression", "Push in the concrete from the rise.", "MPa", "σ_c"),
            Output("net_tension", "Pull less prestress, below zero for a push.", "MPa", "σ_n"),
            Output(
                "needed_prestress",
                "Prestress that keeps the pull at the characteristic tensile strength.",
                "MPa",
                "σ_p1",
            ),
            Output("prestress_without_tension", "Prestress that takes away all of the pull.", "MPa", "σ_p2"),
            Output("free_strain", "Shortening of a free structure for each metre.", "1", "ε_f"),
            Output("free_shortening", "Shortening of the whole length if it is free.", "mm", "Δ_L"),
        ),
        formulas=(
            "ΔT_h = T_max − T_0min, ΔT_c = T_0max − T_min",
            "More than 10 m below the ground: T_max = T_min = T_avg",
            "ΔT_s = ε_sh/α_c, ΔT_st = ΔT_c + ΔT_s",
            "σ_t = E_c·α_c·ΔT_st·R·k_c, σ_c = E_c·α_c·ΔT_h·R·k_c",
            "σ_n = σ_t − σ_pc",
            "σ_p1 = σ_t − f_tk ≥ 0, σ_p2 = σ_t",
            "ε_f = α_c·ΔT_st, Δ_L = ε_f·L",
        ),
        assumptions=(
            "The stress is the same over the section. The standard leaves the stress to an elastic model of the structure; here one factor R stands for it.",
            "Drops count as positive values here. The standard gives them a minus sign.",
        ),
        limitations=(
            "Follows JGJ 369-2016. No newer edition was found in December 2026; check before use.",
            "The factor for creep is from experience. The standard says so and gives no number.",
            "Outdoor structures also need the heat of the sun, which depends on direction and colour of the surface (7.3.4).",
            "The prestress must reach the place of the largest pull. Columns and walls take a part of it away.",
            "The distance of expansion joints is in mechanical/C-5409.",
        ),
        sources=(
            jgj369("7.3.2 to 7.3.7", "Temperature drop and creep."),
            gb50010("4.1.5 and 4.1.8", "Modulus and thermal expansion."),
            statics,
        ),
        related=(
            "mechanical/R-1102",
            "mechanical/R-7007",
            "mechanical/R-1106",
        ),
        formula=_formula,
    )
)
