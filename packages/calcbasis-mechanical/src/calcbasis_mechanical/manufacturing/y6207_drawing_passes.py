"""mechanical/Y-6207 — greatest reduction per die and number of draws."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IITG, SLAB, cot, many, scope_error

CALC_ID = "mechanical/Y-6207"


def _formula(v, ctx):
    entry, final = v["entry_diameter"], v["final_diameter"]
    if final >= entry:
        raise scope_error(CALC_ID, "the wire does not get thinner.", "Check the diameters.")
    drag = 1.0 + v["friction"] * cot(math.radians(v["die_angle"]))
    limit = v["stress_share"] * (1.0 + v["hardening_exponent"]) / drag
    step = limit
    if v["planned_reduction"] is not None:
        step = -math.log1p(-v["planned_reduction"] / 100.0)
        if step > limit * (1.0 + 1e-9):
            ctx.warn("step_too_large", "The planned reduction is above the limit for one die.")
    total = 2.0 * math.log(entry / final)
    count = many(CALC_ID, total / step, "dies")
    if count > 1 and v["hardening_exponent"] > 0.0:
        ctx.warn("hard_after_first", "Hardening only helps in the first die: use n = 0 for the later ones.")
    each = total / count
    return {
        "limit_reduction": -100.0 * math.expm1(-limit),
        "total_reduction": -100.0 * math.expm1(-total),
        "total_strain": total,
        "draws": count,
        "step_reduction": -100.0 * math.expm1(-each),
        "first_die": entry * math.exp(-0.5 * each),
        "before_last_die": final * math.exp(0.5 * each),
        "speed_ratio": math.exp(each),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Greatest reduction per die and number of draws",
        version="1.0.0",
        summary="Reduction at which the draw stress reaches a chosen share of the strength of the wire, the number of dies for a total reduction and the diameters of equal steps.",
        keywords=(
            "maximum reduction",
            "die schedule",
            "number of passes",
            "wire drawing dies",
            "极限减面率",
            "配模",
            "拉拔道次",
            "拉丝模",
        ),
        inputs=(
            Param(
                "entry_diameter",
                "Diameter before the first die.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_diameter",
                "Diameter after the last die.",
                unit="mm",
                symbol="D_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("die_angle", "Half angle of the dies.", unit="deg", symbol="α", hard_max=45.0, hard_min=1.0),
            Param("friction", "Friction in the dies; 0 for the ideal limit.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "stress_share",
                "Largest draw stress over the strength of the drawn wire.",
                symbol="s",
                required=False,
                default=0.6,
                default_reason="reserve against breaks",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                required=False,
                default=0.0,
                default_reason="wire already hard",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "planned_reduction",
                "Reduction of the section planned per die; leave out to use the limit.",
                unit="percent",
                symbol="r_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=95.0,
            ),
        ),
        outputs=(
            Output("limit_reduction", "Greatest reduction per die.", "percent", "r_max"),
            Output("total_reduction", "Reduction over all dies.", "percent", "r_t"),
            Output("total_strain", "True strain over all dies.", "1", "ε_t"),
            Output("draws", "Number of dies.", "1", "n_d"),
            Output("step_reduction", "Reduction of each die with equal steps.", "percent", "r_s"),
            Output("first_die", "Diameter of the first die.", "mm", "D_1"),
            Output("before_last_die", "Diameter before the last die.", "mm", "D_v"),
            Output("speed_ratio", "Speed of the wire after a die over that before it.", "1", "q"),
        ),
        formulas=(
            "ε_max = s·(1 + n)/(1 + μ/tan α), r_max = 1 − exp(−ε_max)",
            "ε_t = 2·ln(D_0/D_n), n_d = ⌈ε_t/ε_p⌉",
            "r_s = 1 − exp(−ε_t/n_d), D_i = D_0·(D_n/D_0)^(i/n_d)",
            "q = exp(ε_t/n_d)",
        ),
        assumptions=(
            "Redundant work is neglected, which is close for small die angles.",
            "All dies have the same angle and friction.",
        ),
        limitations=(
            "With full use of the strength, no friction and no hardening the limit is 63.2 %. In practice 15 to 35 % per die is usual.",
            "Without annealing the wire becomes brittle after a total reduction that depends on the metal.",
        ),
        sources=(
            IITG,
            SLAB,
        ),
        related=(
            "mechanical/Y-6206",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
