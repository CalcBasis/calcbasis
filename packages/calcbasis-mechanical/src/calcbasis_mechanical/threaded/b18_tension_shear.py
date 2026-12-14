"""mechanical/B-18 — a bolt loaded in tension and shear at the same time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MACHINE_DESIGN_TEXTS

EN_1993_1_8 = Source(
    title="EN 1993-1-8, Eurocode 3: Design of steel structures — Part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    note="Interaction criterion for combined shear and tension. Method cited; standard text not reproduced.",
)


def _formula(v, ctx):
    tension = v["tension_force"] / v["tension_capacity"]
    shear = v["shear_force"] / v["shear_capacity"]
    if v["method"] == "elliptical":
        interaction = tension**2 + shear**2
        utilization = math.sqrt(interaction)
    else:
        interaction = shear + tension / 1.4
        utilization = max(interaction, tension)
    if utilization > 1.0:
        ctx.warn(
            "interaction_exceeded",
            f"The combined utilization is {utilization:.2f}: the bolt does not carry this tension and shear "
            "together with the capacities given.",
        )
    return {
        "tension_ratio": tension,
        "shear_ratio": shear,
        "interaction": interaction,
        "utilization": utilization,
    }


register(
    Calculation(
        id="mechanical/B-18",
        name="Bolt under combined tension and shear",
        version="1.0.0",
        summary=(
            "Interaction check for one bolt that carries tension and shear together, from the two forces and "
            "the two capacities. Two criteria: the elliptical one of machine design and of several steel codes, "
            "(tension ratio)² + (shear ratio)² ≤ 1, and the linear one of EN 1993-1-8, shear ratio + tension "
            "ratio / 1.4 ≤ 1. Give both capacities on the same basis (both allowable, or both design "
            "resistances). Find the forces on the most loaded bolt first."
        ),
        keywords=(
            "combined tension and shear",
            "interaction",
            "bolt interaction",
            "tension shear",
            "ellipse",
            "拉剪联合",
            "拉剪复合",
            "相关公式",
        ),  # fmt: skip
        inputs=(
            Param("tension_force", "Tension in the bolt.", unit="N", symbol="F_t", hard_min=0.0),
            Param("shear_force", "Shear force on the bolt.", unit="N", symbol="F_v", hard_min=0.0),
            Param(
                "tension_capacity",
                "Tension capacity of the bolt alone (allowable force or design resistance).",
                unit="N",
                symbol="F_t,cap",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_capacity",
                "Shear capacity of the bolt alone, on the same basis as tension_capacity.",
                unit="N",
                symbol="F_v,cap",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "method",
                "elliptical: (F_t / F_t,cap)² + (F_v / F_v,cap)² ≤ 1. en_1993_1_8: F_v / F_v,cap + "
                "F_t / (1.4 · F_t,cap) ≤ 1 and F_t ≤ F_t,cap, with design resistances as capacities. No default: "
                "the criterion belongs to the design code in use.",
                kind="choice",
                choices=("elliptical", "en_1993_1_8"),
            ),
        ),
        outputs=(
            Output(
                "utilization",
                "Combined utilization; 1 is the limit. Loads may grow by 1 / utilization "
                "(elliptical) before the limit is reached.",
                "1",
            ),
            Output("interaction", "Left-hand side of the interaction formula.", "1"),
            Output("tension_ratio", "F_t / F_t,cap.", "1"),
            Output("shear_ratio", "F_v / F_v,cap.", "1"),
        ),  # fmt: skip
        formulas=(
            "elliptical: I = (F_t / F_t,cap)² + (F_v / F_v,cap)²,   utilization = √I",
            "en_1993_1_8: I = F_v / F_v,cap + F_t / (1.4 · F_t,cap),   utilization = max(I, F_t / F_t,cap)",
        ),
        assumptions=(
            "Both forces act on the same section of the bolt at the same time.",
            "The capacities already contain the safety or partial factors of the design basis.",
        ),
        limitations=(
            "The capacities are inputs; this is not a complete code check.",
            "Preloaded slip-resistant joints, prying forces and fatigue are not covered.",
        ),
        sources=(MACHINE_DESIGN_TEXTS, EN_1993_1_8),
        related=("mechanical/B-05", "mechanical/B-12"),
        formula=_formula,
    )
)
