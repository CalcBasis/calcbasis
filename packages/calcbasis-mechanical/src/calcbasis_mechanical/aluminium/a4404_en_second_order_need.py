"""mechanical/A-4404 — need for second-order analysis of aluminium frames (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, PROOF, bad, en1999, need, optional, outside, positive

CALC_ID = "mechanical/A-4404"


def _formula(v, ctx):
    factor = v["critical_load"] / v["design_load"]
    if factor <= 1.0:
        raise outside(
            CALC_ID,
            "the load is not below the critical load, so the frame is not stable.",
            "Make the frame stiffer or add bracing.",
        )
    out = {
        "critical_factor": factor,
        "second_order_needed": 0.0 if factor >= 10.0 * (1.0 - EPS) else 1.0,
        "utilization": 10.0 / factor,
        "sway_amplification": 1.0 / (1.0 - 1.0 / factor),
    }
    if out["second_order_needed"]:
        ctx.warn("second_order", "Second-order effects count: use second-order analysis or enlarge the sway moments.")
    if factor < 3.0:
        ctx.warn(
            "flexible_frame",
            "The frame is very flexible: do not enlarge first-order moments, use second-order analysis.",
        )
    if v["relative_slenderness"] is not None:
        limit = (
            0.5
            * sqrt(
                need(v, "area", "The check of the bow")
                * v["proof_strength"]
                / (need(v, "force", "The check of the bow") * 1.0e3)
            )
            if v["proof_strength"]
            else None
        )
        if limit is None:
            raise bad("The check of the bow needs proof_strength.", "Enter proof_strength.")
        out["slenderness_limit"] = limit
        out["bow_needed"] = 1.0 if out["second_order_needed"] and v["relative_slenderness"] > limit else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Second-order effects in aluminium frames (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Tells by Eurocode 9 if an aluminium frame may be analysed without second-order effects, how "
            "much the sway moments grow, and if single members need an initial bow."
        ),
        keywords=(
            "alpha cr aluminium frame second order",
            "first order analysis allowed aluminum frame",
            "critical load factor 10 EN 1999 5.2.1",
            "铝合金框架 临界荷载系数 αcr",
            "欧标 铝合金框架 一阶分析 是否允许",
        ),
        inputs=(
            positive("critical_load", "Load at which the frame buckles as a whole, elastic.", "kN", "F_cr"),
            positive("design_load", "Design load on the frame in the same pattern.", "kN", "F_Ed"),
            positive(
                "relative_slenderness",
                ("Relative slenderness of a member taken as pinned at both ends, to see if it needs a bow."),
                "1",
                "λ_rel",
                required=False,
            ),
            positive("area", "Area of that member.", "mm**2", "A", required=False),
            positive("force", "Design compression force in that member.", "kN", "N_Ed", required=False),
            optional(PROOF),
        ),
        outputs=(
            Output("critical_factor", "Critical load factor.", "1", "α_cr"),
            Output("second_order_needed", "1 if second-order effects count, otherwise 0.", "1", "s_II"),
            Output("utilization", "Limit over critical load factor.", "1", "10/α_cr"),
            Output("sway_amplification", "Growth of the sway moments.", "1", "k_sw"),
            Output("slenderness_limit", "Slenderness above which the bow enters the frame analysis.", "1", "λ_lim"),
            Output("bow_needed", "1 if the member needs a bow in the frame analysis, otherwise 0.", "1", "s_e"),
        ),
        formulas=(
            "α_cr = F_cr/F_Ed",
            "s_II = 0 if α_cr ≥ 10, otherwise 1",
            "k_sw = 1/(1 − 1/α_cr)",
            "λ_lim = 0.5·√(A·f_o/N_Ed)",
            "s_e = 1 if s_II = 1 and λ_rel > λ_lim",
        ),
        assumptions=("The limit of 10 is the one in the text; a national annex may set another.",),
        limitations=(
            EN_NOTE,
            (
                "The code only asks for suitable factors on the sway moments. k_sw is the common theory for "
                "frames that sway in their first mode."
            ),
            ("The bow is needed only if at least one end of the member has a joint that carries moment."),
        ),
        sources=(en1999("5.2.1, 5.2.2 and 5.3.2(6)", "Effects of deformed geometry."),),
        related=(
            "mechanical/A-4403",
            "mechanical/A-4405",
            "mechanical/A-4401",
        ),
        formula=_formula,
    )
)
