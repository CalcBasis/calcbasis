"""mechanical/F-9105 — gripping force of a pneumatic gripper."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-9105"
GRAVITY = 9.80665

SMC_GRIPPER = Source(
    title="Air gripper MHC2 series: model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Selection of the gripping force",
    url="https://ca01.smcworld.com/catalog/BEST-5-4-en/pdf/4-p0659-0685-mhc_en.pdf",
    note="Read for F = m·g·a/(2·μ), the margin a = 4 for the shocks of normal transport and the rule of 10 to 20 times "
    "the weight at friction coefficients of 0.2 and 0.1.",
)
FIRGELLI_GRIPPER = Source(
    title="Pneumatic gripper force calculator",
    publisher="Firgelli Automations",
    license_status="method_cited",
    url="https://www.firgelliauto.com/blogs/engineering-calculators/pneumatic-gripper-force-calculator",
    note="Read for the force per jaw with a load factor for the acceleration and its two worked examples.",
)


def _formula(v, ctx):
    slip = v["mass"] * (GRAVITY + v["acceleration"])
    needed = slip * v["safety_factor"] / (v["finger_count"] * v["friction_coefficient"])
    out = {
        "force_per_finger": needed,
        "force_over_weight": needed / (v["mass"] * GRAVITY),
        "slip_force": slip,
    }
    if v["gripper_force"] is not None:
        out["actual_safety"] = v["safety_factor"] * v["gripper_force"] / needed
        if out["actual_safety"] < v["safety_factor"] * (1.0 - 1e-9):
            ctx.warn(
                "gripper_too_weak",
                f"The gripper holds with a safety of {out['actual_safety']:.2f}, below the {v['safety_factor']:g} "
                "wanted.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic gripper force for a friction grip",
        version="1.0.0",
        summary=(
            "Force each finger of a parallel gripper needs to hold a part by friction, with its weight, the "
            "acceleration of the move and a safety factor, and the safety a given gripper really has."
        ),
        keywords=(
            "gripper",
            "gripping force",
            "air gripper",
            "parallel gripper",
            "friction grip",
            "finger force",
            "robot gripper",
            "气爪",
            "夹爪",
            "夹持力",
            "手指气缸",
            "抓取力",
        ),
        inputs=(
            positive("mass", "Mass of the part.", "kg", "m"),
            positive(
                "friction_coefficient",
                "Friction coefficient between finger and part, often 0.1 to 0.2 for bare metal.",
                "1",
                "μ",
                soft_max=1.0,
                range_reason="only soft rubber pads come near 1",
            ),
            Param(
                "acceleration",
                "Largest acceleration upwards or in the direction in which the part would slip.",
                unit="m/s**2",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="covered by the safety factor in normal transport (SMC)",
                hard_min=0.0,
            ),
            Param(
                "safety_factor",
                "Safety factor against slipping.",
                symbol="S",
                required=False,
                default=4.0,
                default_reason="SMC, for the shocks of normal transport",
                hard_min=1.0,
            ),
            Param(
                "finger_count",
                "Number of fingers that share the friction.",
                symbol="n",
                required=False,
                default=2.0,
                default_reason="parallel gripper with two fingers",
                hard_min=2.0,
                whole=True,
            ),
            positive(
                "gripper_force",
                "Force of one finger of the gripper from its data sheet, at your pressure and gripping point.",
                "N",
                "F_g",
                required=False,
            ),
        ),
        outputs=(
            Output("force_per_finger", "Force needed at each finger.", "N", "F"),
            Output("force_over_weight", "That force over the weight of the part.", "1", "k_w"),
            Output("actual_safety", "Safety of the given gripper.", "1", "S_a"),
            Output("slip_force", "Force that pulls the part out of the grip.", "N", "F_s"),
        ),
        formulas=(
            "F_s = m·(g + a)",
            "F = F_s·S/(n·μ)",
            "k_w = F/(m·g)",
            "S_a = S·F_g/F",
        ),
        assumptions=(
            "The part hangs between vertical fingers and is held by friction only; all fingers press equally.",
            "g is 9.80665 m/s².",
        ),
        limitations=(
            "Fingers that reach under or around the part need much less force.",
            "A long finger lowers the force and loads the guide; use the curves of the gripper.",
            "The part must bear the force; the calculation does not check it.",
        ),
        sources=(MECHANICS, SMC_GRIPPER, FIRGELLI_GRIPPER),
        related=("mechanical/F-9502", "mechanical/F-9101"),
        formula=_formula,
    )
)
