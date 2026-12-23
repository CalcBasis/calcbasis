"""mechanical/C-3005 — Recompression of the ground after a pit rebound (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj6, not_negative, positive, zero

CALC_ID = "mechanical/C-3005"


FACTORS = {"clay": 1.19, "sand": 1.10}


def _formula(v, ctx):
    factor = v["increase_factor"]
    if v["soil"] == "tested" and factor is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: soil is tested, so increase_factor is needed.",
            hint="Take it from the consolidation test with unloading and reloading, or choose clay or sand.",
        )
    if v["soil"] != "tested":
        if factor is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: increase_factor belongs to soil = tested.",
                hint="Set soil to tested, or leave the factor out.",
            )
        factor = FACTORS[v["soil"]]
    removed, load = v["removed_pressure"], v["load_pressure"]
    reload = min(load, removed)
    extra = load - reload
    if extra > 0.0 and v["further_settlement"] <= 0.0:
        ctx.warn(
            "further_settlement_missing",
            f"The building puts {extra:.4g} kPa more on the ground than the soil that was dug out. Add the settlement from this part (C-3001) as further_settlement.",
        )
    if extra <= 0.0 and v["further_settlement"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the building is not heavier than the soil that was dug out, so there is no further settlement.",
            hint="Set further_settlement to 0, or check the two pressures.",
        )
    back = factor * v["rebound"] * reload / removed
    return {
        "recompression": back,
        "total_settlement": back + v["further_settlement"],
        "used_factor": factor,
        "reloaded_pressure": reload,
        "extra_pressure": extra,
        "reloaded_share": 100.0 * reload / removed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Recompression of the ground after a pit rebound (GB 50007)",
        version="1.0.0",
        summary="Settlement that comes back when a building loads the ground again up to the weight of the soil dug out, by GB 50007-2011, 5.3.11, with the extra settlement beyond it.",
        keywords=(
            "基坑回弹后再加载",
            "回弹后还会沉多少",
            "recompression",
            "rebound recompression",
            "reloading",
            "deep basement settlement",
            "compensated foundation",
            "raft settlement",
            "回弹再压缩",
            "再压缩变形",
            "补偿基础",
            "箱形基础沉降",
            "筏形基础沉降",
            "GB 50007",
            "JGJ 6",
        ),
        inputs=(
            not_negative("rebound", "Largest rebound of the pit, for example from mechanical/C-3004.", "mm", "s_c"),
            positive(
                "removed_pressure",
                "Weight of the soil above the bottom of the pit, per area, less the buoyancy.",
                "kPa",
                "p_c",
            ),
            positive("load_pressure", "Pressure of the building at the base, less the buoyancy.", "kPa", "p"),
            Param(
                "soil",
                "Soil below the pit: clay or sand for the mean factors of the commentary, tested for a factor from a test.",
                kind="choice",
                choices=("clay", "sand", "tested"),
            ),
            positive("increase_factor", "Recompression over rebound, from a test.", "1", "ψ_t", False),
            zero(
                "further_settlement",
                "Settlement from the pressure above the weight of the soil dug out, from C-3001.",
                "mm",
                "s_2",
                "only the recompression then counts",
            ),
        ),
        outputs=(
            Output("recompression", "Settlement from the reloading.", "mm", "s_r"),
            Output("total_settlement", "Recompression and further settlement.", "mm", "s"),
            Output("used_factor", "Factor that is used.", "1", "ψ"),
            Output("reloaded_pressure", "Part of the pressure that only brings back the old load.", "kPa", "p_r"),
            Output("extra_pressure", "Pressure above the weight of the soil dug out.", "kPa", "p_0"),
            Output("reloaded_share", "Reloaded part over the weight dug out.", "percent", "R"),
        ),
        formulas=(
            "p_r = min(p, p_c), p_0 = p − p_r",
            "s_r = ψ·s_c·p_r/p_c",
            "ψ = 1.19 for clay, 1.10 for sand, or ψ_t from a test",
            "s = s_r + s_2",
            "R = p_r/p_c",
        ),
        assumptions=(
            "The recompression grows in a straight line with the pressure, as the clause says.",
            "At the full old load the soil is compressed a little more than it rose.",
        ),
        limitations=(
            SCOPE,
            "1.19 and 1.10 are mean values from laboratory tests in the commentary; the standard asks for a test.",
            "The clause was read in a web copy. A two-part line with a critical ratio from the test is also in use for this step; compare with your own copy of the standard.",
            "With a pressure far below the weight dug out, the first part of the reloading is often larger than the straight line says.",
        ),
        sources=(
            gb50007("5.3.11 and its commentary", "Recompression in proportion to the pressure; factors 1.19 and 1.10."),
            jgj6("5.4.2", "Settlement of a raft as the sum of recompression and further settlement."),
        ),
        related=(
            "mechanical/C-3004",
            "mechanical/C-3001",
            "mechanical/C-3008",
        ),
        formula=_formula,
    )
)
