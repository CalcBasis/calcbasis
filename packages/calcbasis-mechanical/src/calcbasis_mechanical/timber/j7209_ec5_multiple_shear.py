"""mechanical/J-7209 — dowels through several steel plates in timber (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, EFFECTIVE_NUMBER, FASTENER_D, GAMMA_JOINT, K_MOD, YIELD_MOMENT, en1995, missing, wrong

CALC_ID = "mechanical/J-7209"


def _formula(v, ctx):
    strength, diameter, moment = v["embedment"], v["diameter"], v["yield_moment"]
    inner_planes = 2 * (int(v["plates"]) - 1)
    if inner_planes and v["inner_timber"] is None:
        raise missing(CALC_ID, "two or more plates need inner_timber.", "Give the timber between two plates.")
    if not inner_planes and v["inner_timber"] is not None:
        raise wrong(CALC_ID, "one plate has no timber between plates.", "Leave inner_timber out.")
    crush = strength * v["outer_timber"] * diameter
    turn = crush * (math.sqrt(2.0 + 4.0 * moment / (strength * diameter * v["outer_timber"] ** 2)) - 1.0)
    hinges = 2.3 * math.sqrt(moment * strength * diameter)
    outer, outer_mode = min((crush, 6), (turn, 7), (hinges, 8))
    inner, inner_mode, middle = 0.0, 0, 0.0
    if inner_planes:
        middle = 0.5 * strength * v["inner_timber"] * diameter
        inner, inner_mode = min((middle, 9), (hinges, 11))
    total = 2.0 * outer + inner_planes * inner
    # 8.1.3(2): crushing alone in every plane, or a bending dowel in every plane
    fitting = min(
        2.0 * crush + inner_planes * middle,
        2.0 * min(turn, hinges) + (inner_planes * hinges if inner_planes else 0.0),
    )
    if fitting > total * (1.0 + 1e-9):
        ctx.warn(
            "mixed_modes",
            "The smallest modes of the outer and inner planes do not fit together (8.1.3(2)). The lower sum is used, "
            "which is on the safe side of the smallest sum that fits.",
        )
    design = v["modification_factor"] * total * v["effective_number"] / v["material_factor"] / 1000.0
    if v["force"] > design * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "outer_capacity": outer / 1000.0,
        "outer_mode": outer_mode,
        "inner_capacity": inner / 1000.0,
        "inner_mode": inner_mode,
        "dowel_capacity": total / 1000.0,
        "compatible_capacity": fitting / 1000.0,
        "design_capacity": design,
        "utilization": v["force"] / design,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dowels through several steel plates in timber (Eurocode 5)",
        version="1.0.0",
        summary="Shear capacity of dowels that pass through two or more steel plates slotted into a timber member, plane by plane, with the rule on failure modes that fit together.",
        keywords=(
            "multiple shear planes",
            "slotted-in steel plates",
            "dowel",
            "failure mode",
            "多剪面",
            "内插钢板",
            "销连接",
            "钢填板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "plates", "Number of steel plates in the timber.", symbol="n_p", hard_min=1.0, whole=True, hard_max=6.0
            ),
            Param(
                "outer_timber",
                "Thickness of the timber outside the first and the last plate.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_timber",
                "Thickness of the timber between two plates.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "embedment",
                "Characteristic embedment strength in the direction of the force, from mechanical/J-7206.",
                unit="MPa",
                symbol="f_h,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            FASTENER_D,
            YIELD_MOMENT,
            K_MOD,
            GAMMA_JOINT,
            EFFECTIVE_NUMBER,
            Param(
                "force",
                "Design force on the joint.",
                unit="kN",
                symbol="F_d",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("outer_capacity", "Characteristic capacity of an outer shear plane.", "kN", "F_1"),
            Output("outer_mode", "Its mode: 6 crushing (f), 7 one hinge (g), 8 two hinges (h).", "1", "m_1"),
            Output("inner_capacity", "Characteristic capacity of an inner shear plane, 0 with one plate.", "kN", "F_2"),
            Output("inner_mode", "Its mode: 9 crushing (l), 11 hinges (m), 0 with one plate.", "1", "m_2"),
            Output("dowel_capacity", "Characteristic capacity of one dowel over all planes.", "kN", "F_R"),
            Output("compatible_capacity", "Smallest sum of modes that the code lets stand together.", "kN", "F_C"),
            Output("design_capacity", "Design capacity of the joint.", "kN", "F_Rd"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
        ),
        formulas=(
            "F_1 = min(f_h,k·t_1·d, f_h,k·t_1·d·(√(2 + 4·M_y/(f_h,k·d·t_1²)) - 1), 2.3·√(M_y·f_h,k·d))",
            "F_2 = min(0.5·f_h,k·t_2·d, 2.3·√(M_y·f_h,k·d))",
            "F_R = 2·F_1 + 2·(n_p - 1)·F_2",
            "F_Rd = k_mod·n_ef·F_R/γ_M",
        ),
        assumptions=(
            "Tight dowels through thick plates in timber of one kind. The outer planes work like a plate in the middle of a joint, the inner ones like plates on both sides of the timber.",
            "Timber pieces between the plates are equally thick.",
        ),
        limitations=(
            EC5_SCOPE,
            "The rope effect of bolts is left out.",
            "The plates need checks of tension, block shear and bearing on the dowels. The timber needs those of the net section, block shear (mechanical/J-7211) and splitting (mechanical/J-7210).",
            "Take the dowels in a row with their effective number from mechanical/J-7207.",
        ),
        sources=(en1995("8.1.3, 8.2.3", "Equations 8.11 (f) to (h), 8.12 and 8.13 (l) and (m)."),),
        related=(
            "mechanical/J-7202",
            "mechanical/J-7206",
            "mechanical/J-7207",
            "mechanical/J-7211",
        ),
        formula=_formula,
    )
)
