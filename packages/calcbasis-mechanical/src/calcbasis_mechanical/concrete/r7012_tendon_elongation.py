"""mechanical/R-7012 — Elongation of a tendon during stressing (GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._prestress import (
    CONTROL,
    DUCT,
    MODULUS,
    duct_friction,
    gb50010,
    gb50666,
    need_together,
)

CALC_ID = "mechanical/R-7012"


def _formula(v, ctx):
    wobble, friction = duct_friction(v, CALC_ID)
    if v["mouth_loss_share"] > 6.0 * (1.0 + 1e-9):
        ctx.warn("mouth_loss_high", "Good anchors lose at most 6 % in their mouth (GB 50666, notes on D.0.1).")
    stress = v["control_stress"] * (1.0 - v["mouth_loss_share"] / 100.0)
    result = {"entry_stress": stress}
    whole = 0.0
    for number in (1, 2, 3):
        length, angle = v[f"length_{number}"], v[f"angle_{number}"]
        if length is None or length == 0.0:
            if angle:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: part {number} has an angle but no length.",
                    hint=f"Enter length_{number}.",
                )
            continue
        if number == 3 and not v["length_2"]:
            raise CalcError(
                "missing_input", f"{CALC_ID}: part 3 needs part 2.", hint="Fill the parts in order from the jack."
            )
        far = stress * math.exp(-(wobble * length + friction * math.radians(angle)))
        part = (stress + far) / 2.0 * length * 1e3 / v["tendon_modulus"]
        result[f"elongation_{number}"] = part
        whole += part
        stress = far
    result.update({"elongation": whole, "end_stress": stress})
    if need_together(
        CALC_ID,
        "Both come from the stressing record.",
        measured_elongation=v["measured_elongation"],
        first_force_share=v["first_force_share"],
    ):
        share = v["first_force_share"] / 100.0
        if share >= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the first force must be below the final force.",
                hint="It is often 10 to 20 % of the final force.",
            )
        seen = v["measured_elongation"]
        guessed = share / (1.0 - share) * seen
        real = seen + guessed - v["deduction"]
        gap = 100.0 * (real - whole) / whole
        result.update({"first_elongation": guessed, "real_elongation": real, "deviation": gap})
        if abs(gap) > 6.0 * (1.0 + 1e-9):
            ctx.warn(
                "deviation_too_large",
                "The measured value is more than 6 % off. Stop, find the reason and correct it before you go on.",
            )
    result["lowest_elongation"] = 0.94 * whole
    result["highest_elongation"] = 1.06 * whole
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Elongation of a tendon during stressing (GB 50666)",
        version="1.0.0",
        summary="Computed elongation of a post-tensioned tendon in up to three parts to GB 50666, Annex D, and the check of the measured value within 6 %.",
        keywords=(
            "tendon elongation",
            "stressing record",
            "jacking",
            "post-tensioning",
            "GB 50666",
            "张拉伸长值",
            "理论伸长值",
            "实测伸长值",
            "预应力张拉",
            "附录D",
        ),
        inputs=(
            CONTROL,
            zero(
                "mouth_loss_share",
                "Part of the stress lost in the mouth of the anchor.",
                "percent",
                "p_m",
                "no friction in the anchor",
            ),
            positive(
                "length_1", "Length of the first part, next to the jack. The length along the beam will do.", "m", "l_1"
            ),
            zero("angle_1", "Angle by which the tendon turns in the first part.", "deg", "θ_1", "straight"),
            not_negative("length_2", "Length of the second part.", "m", "l_2", False),
            zero("angle_2", "Angle in the second part.", "deg", "θ_2", "straight"),
            not_negative("length_3", "Length of the third part.", "m", "l_3", False),
            zero("angle_3", "Angle in the third part.", "deg", "θ_3", "straight"),
            MODULUS,
            *DUCT,
            positive(
                "measured_elongation",
                "Measured elongation from the first force to the final force.",
                "mm",
                "ΔL_1",
                False,
            ),
            positive("first_force_share", "First force over the final force.", "percent", "p_0", False),
            zero(
                "deduction",
                "Elongation inside the jack and slip of the wedges, if the measured value has them in it.",
                "mm",
                "ΔL_d",
                "nothing to take off",
            ),
        ),
        outputs=(
            Output("elongation", "Computed elongation of the whole tendon.", "mm", "ΔL_p"),
            Output("elongation_1", "Elongation of part 1.", "mm", "ΔL_p1"),
            Output("elongation_2", "Elongation of part 2.", "mm", "ΔL_p2"),
            Output("elongation_3", "Elongation of part 3.", "mm", "ΔL_p3"),
            Output("entry_stress", "Stress behind the anchor at the jack.", "MPa", "σ_pt"),
            Output("end_stress", "Stress at the far end.", "MPa", "σ_end"),
            Output("lowest_elongation", "Smallest measured value that is good.", "mm", "ΔL_min"),
            Output("highest_elongation", "Largest measured value that is good.", "mm", "ΔL_max"),
            Output("first_elongation", "Elongation up to the first force, worked out from the rest.", "mm", "ΔL_2"),
            Output("real_elongation", "Measured elongation of the tendon in the concrete.", "mm", "ΔL"),
            Output("deviation", "Measured less computed value, over the computed value.", "percent", "e"),
        ),
        formulas=(
            "σ_pt = σ_con·(1 − p_m)",
            "Part i: ΔL_pi = σ_i·[1 + e^(−(μ·θ_i + κ·l_i))]·l_i/(2·E_p), σ_1 = σ_pt",
            "Next part: σ_(i+1) = σ_i·e^(−(μ·θ_i + κ·l_i)), σ_end after the last part",
            "ΔL_p = ΔL_p1 + ΔL_p2 + ΔL_p3",
            "ΔL_min = 0.94·ΔL_p, ΔL_max = 1.06·ΔL_p",
            "ΔL_2 = p_0/(1 − p_0)·ΔL_1",
            "ΔL = ΔL_1 + ΔL_2 − ΔL_d",
            "e = (ΔL − ΔL_p)/ΔL_p",
        ),
        assumptions=(
            "The stress falls in a straight line within each part.",
            "Force and elongation grow together from the first force on.",
        ),
        limitations=(
            "Follows GB 50666-2011. The friction factors are those of GB/T 50010, Table 10.2.4.",
            "The tendon is stressed from one end. For stressing from both ends at the same time, enter the parts up to the point where friction from both sides meets, and add the values of both sides.",
            "Use the real elastic modulus and area from the test report of the steel. They often explain a gap.",
        ),
        sources=(
            gb50666("Annex D", "Computed and measured elongation."),
            gb50666("6.4.5", "Limit of 6 % for the difference."),
            gb50010("10.2.4", "Friction factors."),
        ),
        related=(
            "mechanical/R-7003",
            "mechanical/R-7001",
            "mechanical/R-7013",
        ),
        formula=_formula,
    )
)
