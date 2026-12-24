"""mechanical/K-1108 — impact and duty factors and load combinations of the Japanese crane standard."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JAPAN, japan, optional_zero, positive

CALC_ID = "mechanical/K-1108"
DUTY = (1.00, 1.02, 1.05, 1.08, 1.11, 1.14, 1.17, 1.20)
RATIOS = (50.0, 63.0, 80.0)
CYCLES = (6.3e4, 1.2e5, 2.5e5, 5.0e5, 1.0e6, 2.0e6)


def _formula(v, ctx):
    boom = v["crane_type"] == "jib"
    slope, top = (0.3, 1.30) if boom else (0.6, 1.60)
    impact = min(max(1.0 + slope * v["hoist_speed"], 1.10), top)
    row = sum(v["load_ratio"] >= limit for limit in RATIOS)
    column = sum(v["cycles"] >= limit for limit in CYCLES)
    duty = DUTY[min(row + column, len(DUTY) - 1)]
    lifted, dead, heat = v["load_stress"], v["dead_stress"], v["heat_stress"]
    first = duty * (impact * lifted + dead + v["side_stress"]) + heat
    sums = {
        "combination_1": first,
        "combination_2": first + v["wind_stress"],
        "combination_3": lifted + dead + heat + v["earthquake_stress"],
        "combination_4": lifted + dead + heat + v["collision_stress"],
        "combination_5": dead + heat + v["storm_stress"],
    }
    rises = (1.0, 1.15, 1.30, 1.30, 1.30)
    compared = max(s / k for s, k in zip(sums.values(), rises, strict=True))
    out = {"impact_factor": impact, "duty_factor": duty, **sums, "governing_stress": compared}
    if v["allowable_stress"] is not None:
        out["utilization"] = 100.0 * compared / v["allowable_stress"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The stress is above the permissible stress in at least one combination.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane load combinations (Japan)",
        version="1.0.0",
        summary="Impact factor from the hoisting speed, duty factor from load ratio and cycles, and the stress in the five load combinations of the Japanese structural standard for cranes.",
        keywords=(
            "Japanese crane standard load combinations",
            "crane impact factor hoisting speed Japan",
            "crane duty factor load cycles",
            "日本 起重机 冲击系数 作业系数",
            "クレーン構造規格 衝撃係数 作業係数",
            "日本规范 起重机 载荷组合",
        ),
        inputs=(
            Param(
                "crane_type",
                "jib: cranes with a jib. other: bridge cranes, gantry cranes and others.",
                kind="choice",
                choices=("jib", "other"),
                symbol="type",
            ),
            Param("hoist_speed", "Rated hoisting speed.", unit="m/s", symbol="V", hard_min=0.0, hard_max=10.0),
            Param(
                "load_ratio",
                "Usual load over the rated load, as defined in the standard.",
                unit="percent",
                symbol="r",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("cycles", "Number of times the crane is loaded in its life.", None, "N", hard_max=1e8),
            optional_zero(
                "load_stress", "Stress from the hoisted load and the lifting device, at rest.", "MPa", "σ_Q", "none"
            ),
            optional_zero("dead_stress", "Stress from the self weight of the crane.", "MPa", "σ_G", "none"),
            optional_zero("side_stress", "Stress from horizontal inertia and side forces.", "MPa", "σ_H", "none"),
            optional_zero("heat_stress", "Stress from temperature.", "MPa", "σ_T", "none"),
            optional_zero("wind_stress", "Stress from wind at work.", "MPa", "σ_W", "none"),
            optional_zero("earthquake_stress", "Stress from the earthquake force.", "MPa", "σ_E", "none"),
            optional_zero("collision_stress", "Stress from hitting a buffer.", "MPa", "σ_C", "none"),
            optional_zero("storm_stress", "Stress from storm wind on the parked crane.", "MPa", "σ_S", "none"),
            positive("allowable_stress", "Permissible stress without any increase.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("impact_factor", "Impact factor for the hoisted load.", "1", "ψ"),
            Output("duty_factor", "Duty factor.", "1", "M"),
            Output("combination_1", "Work without wind.", "MPa", "σ_1"),
            Output("combination_2", "Work with wind.", "MPa", "σ_2"),
            Output("combination_3", "Earthquake.", "MPa", "σ_3"),
            Output("combination_4", "Collision.", "MPa", "σ_4"),
            Output("combination_5", "Storm on the parked crane.", "MPa", "σ_5"),
            Output(
                "governing_stress",
                "Largest stress after division by the increase of the permissible stress.",
                "MPa",
                "σ_v",
            ),
            Output("utilization", "This stress in percent of the permissible stress.", "percent", "η"),
        ),
        formulas=(
            "ψ = 1 + 0.3·V with 1.10 ≤ ψ ≤ 1.30 (jib); ψ = 1 + 0.6·V with 1.10 ≤ ψ ≤ 1.60 (other)",
            "M = 1.00 to 1.20 from load ratio and number of cycles",
            "σ_1 = M·(ψ·σ_Q + σ_G + σ_H) + σ_T, σ_2 = σ_1 + σ_W",
            "σ_3 = σ_Q + σ_G + σ_T + σ_E, σ_4 = σ_Q + σ_G + σ_T + σ_C, σ_5 = σ_G + σ_T + σ_S",
            "σ_v = max(σ_1, σ_2/1.15, σ_3/1.3, σ_4/1.3, σ_5/1.3), η = σ_v/σ_a",
        ),
        assumptions=(
            "All stresses act at the same point and in the same direction, so they add up.",
            "V is in m/s in the formula for the impact factor.",
            "The duty factor goes up by one step for each class of load ratio or cycles, up to 1.20.",
        ),
        limitations=(
            JAPAN,
            "The second limit of the cycle classes was read as 120 000. Near this number check the class in the original.",
            "The earthquake force is 20 percent of the static vertical loads, as a horizontal force. Work out its stress first.",
            "Stresses with opposite signs relieve each other. Enter 0 for a load that helps.",
        ),
        sources=(
            japan(
                "articles 7, 10 and 11, and annexed table 2",
                "Impact factor, duty factor, five combinations, and the increase of 15 and 30 percent.",
            ),
        ),
        related=("mechanical/K-1504", "mechanical/K-1201", "mechanical/K-2003", "mechanical/K-1409"),
        formula=_formula,
    )
)
