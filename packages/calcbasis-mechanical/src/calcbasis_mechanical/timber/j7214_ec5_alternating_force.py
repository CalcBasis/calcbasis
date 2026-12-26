"""mechanical/J-7214 — timber joint under a force that changes sign (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995

CALC_ID = "mechanical/J-7214"


def _formula(v, ctx):
    pull, push = v["tension"], v["compression"]
    forces = pull + 0.5 * push, push + 0.5 * pull
    out = {"design_tension": forces[0], "design_compression": forces[1]}
    if max(pull, push) > 0.0:
        out["increase"] = max(forces) / max(pull, push)
    if min(pull, push) == 0.0:
        # The rule is for forces that change sign.
        out = {"design_tension": pull, "design_compression": push, "increase": 1.0}
        ctx.warn("no_reversal", "The force does not change sign, so nothing is added.")
    uses = [
        force / capacity
        for force, capacity in zip(
            (out["design_tension"], out["design_compression"]),
            (v["tension_capacity"], v["compression_capacity"]),
            strict=True,
        )
        if capacity is not None
    ]
    if uses:
        out["utilization"] = max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("overloaded", "The joint is not strong enough for the alternating force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber joint under a force that changes sign (Eurocode 5)",
        version="1.0.0",
        summary="Design forces of a timber joint whose force alternates between tension and compression under long-term or medium-term loads.",
        keywords=(
            "alternating force",
            "load reversal",
            "joint",
            "交变荷载",
            "拉压交替",
            "连接设计力",
            "EN 1995-1-1",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("tension", "Largest design tensile force.", unit="kN", symbol="F_t,Ed", hard_min=0.0),
            Param(
                "compression",
                "Largest design compressive force, as a positive number.",
                unit="kN",
                symbol="F_c,Ed",
                hard_min=0.0,
            ),
            Param(
                "tension_capacity",
                "Design capacity of the joint in tension.",
                unit="kN",
                symbol="F_t,Rd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_capacity",
                "Design capacity of the joint in compression.",
                unit="kN",
                symbol="F_c,Rd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_tension", "Tensile force to design the joint for.", "kN", "F_t"),
            Output("design_compression", "Compressive force to design the joint for.", "kN", "F_c"),
            Output("increase", "Larger design force over the larger acting force.", "1", "k_r"),
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
        ),
        formulas=(
            "F_t = F_t,Ed + 0.5·F_c,Ed",
            "F_c = F_c,Ed + 0.5·F_t,Ed",
            "u = max(F_t/F_t,Rd, F_c/F_c,Rd)",
        ),
        assumptions=("Both forces come from long-term or medium-term actions.",),
        limitations=(
            EC5_SCOPE,
            "Wind and other short loads do not need the increase.",
            "Frequent changes, as on bridges, need a fatigue check (mechanical/J-8405).",
        ),
        sources=(en1995("8.1.5", "Alternating connection forces."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7208",
            "mechanical/J-8405",
        ),
        formula=_formula,
    )
)
