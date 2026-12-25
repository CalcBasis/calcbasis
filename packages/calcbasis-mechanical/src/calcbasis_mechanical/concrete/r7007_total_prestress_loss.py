"""mechanical/R-7007 — Total prestress loss and effective stress (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._prestress import (
    CONTROL,
    METHOD,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-7007"


def _formula(v, ctx):
    pre = v["method"] == "pretensioned"
    control = v["control_stress"]
    slip, rub, relax, creep = v["slip_loss"], v["friction_loss"], v["relaxation_loss"], v["creep_loss"]
    heat = 2.0 * v["temperature_difference"]
    ring = 0.0
    if v["ring_diameter"] is not None and v["ring_diameter"] <= 3.0 * (1.0 + 1e-9):
        ring = 30.0
    if pre and v["ring_diameter"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loss of a wound ring belongs to post-tensioned members.",
            hint="Leave ring_diameter out, or choose post_tensioned.",
        )
    if not pre and heat > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loss from heating belongs to pretensioned members.",
            hint="Leave temperature_difference out, or choose pretensioned.",
        )
    early = v["early_relaxation"] / 100.0
    if pre:
        first = slip + rub + heat + early * relax
        second = creep + (1.0 - early) * relax
        least = 100.0
    else:
        first, second, least = slip + rub, relax + creep + ring, 80.0
    added = first + second
    total = max(added, least)
    if added < least * (1.0 - 1e-9):
        ctx.warn("least_loss_governs", f"The losses add up to less than {least:g} MPa, so the smallest total counts.")
    if total >= control:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the losses use up the whole stress.",
            hint="Check the units and the values of the losses.",
        )
    return {
        "total_loss": total,
        "first_loss": first,
        "second_loss": second,
        "added_loss": added,
        "least_loss": least,
        "heat_loss": heat,
        "ring_loss": ring,
        "stress_after_first": control - first,
        "effective_stress": control - total,
        "loss_share": 100.0 * total / control,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Total prestress loss and effective stress (GB/T 50010)",
        version="1.0.0",
        summary="All losses of a pretensioned or post-tensioned tendon added up in two stages to GB/T 50010, 10.2.7, with the smallest total and the effective stress.",
        keywords=(
            "total prestress loss",
            "effective prestress",
            "stages of prestress loss",
            "steam curing",
            "GB/T 50010",
            "预应力总损失",
            "有效预应力",
            "第一批损失",
            "第二批损失",
        ),
        inputs=(
            METHOD,
            CONTROL,
            zero("slip_loss", "Loss from slip at the anchor (mechanical/R-7002).", "MPa", "σ_l1", "none"),
            zero(
                "friction_loss",
                "Loss from friction in the duct or at a bend (mechanical/R-7003).",
                "MPa",
                "σ_l2",
                "none",
            ),
            zero("relaxation_loss", "Loss from relaxation of the steel (mechanical/R-7004).", "MPa", "σ_l4", "none"),
            zero("creep_loss", "Loss from creep and shrinkage (mechanical/R-7005).", "MPa", "σ_l5", "none"),
            zero(
                "temperature_difference",
                "Pretensioned: how much warmer the tendon gets than the bench while the concrete is heated.",
                "delta_degC",
                "Δt",
                "no heating",
            ),
            Param(
                "early_relaxation",
                "Pretensioned: share of the relaxation that comes before release.",
                unit="percent",
                symbol="p_4",
                default=100.0,
                default_reason="the standard puts all of it in the first stage",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "ring_diameter", "Post-tensioned: diameter of a ring with a tendon wound around it.", "m", "d_r", False
            ),
        ),
        outputs=(
            Output("total_loss", "Total loss that counts.", "MPa", "σ_l"),
            Output("first_loss", "Losses before the concrete is pressed.", "MPa", "σ_lI"),
            Output("second_loss", "Losses after the concrete is pressed.", "MPa", "σ_lII"),
            Output("added_loss", "Sum of all losses.", "MPa", "σ_sum"),
            Output("least_loss", "Smallest total of the standard.", "MPa", "σ_lmin"),
            Output("heat_loss", "Loss from heating.", "MPa", "σ_l3"),
            Output("ring_loss", "Loss from the wound tendon that bites into the concrete.", "MPa", "σ_l6"),
            Output("stress_after_first", "Control stress less the first losses.", "MPa", "σ_I"),
            Output("effective_stress", "Control stress less the total loss.", "MPa", "σ_II"),
            Output("loss_share", "Total loss over the control stress.", "percent", "p_l"),
        ),
        formulas=(
            "Pretensioned: σ_lI = σ_l1 + σ_l2 + σ_l3 + p_4·σ_l4, σ_lII = σ_l5 + (1 − p_4)·σ_l4",
            "Post-tensioned: σ_lI = σ_l1 + σ_l2, σ_lII = σ_l4 + σ_l5 + σ_l6",
            "σ_l3 = 2·Δt in MPa, Δt in °C",
            "σ_l6 = 30 MPa for rings with d_r ≤ 3 m, else 0",
            "σ_sum = σ_lI + σ_lII, σ_l = max(σ_sum, σ_lmin)",
            "σ_lmin = 100 MPa for pretensioned, 80 MPa for post-tensioned members",
            "σ_I = σ_con − σ_lI, σ_II = σ_con − σ_l, p_l = σ_l/σ_con",
        ),
        assumptions=("All losses are for the same section of the tendon.",),
        limitations=(
            SCOPE,
            "In pretensioned members the concrete also shortens at release. This elastic part is not a loss here. It is α_E·σ_pc in mechanical/R-7201.",
            "If post-tensioned tendons are stressed one after the other, the later ones shorten the concrete under the first ones. Raise the control stress of the first ones by α_E·σ_pci (10.2.6).",
        ),
        sources=(
            gb50010("10.2.1", "Table 10.2.1 and the smallest total loss."),
            gb50010("10.2.7", "Losses in the two stages."),
        ),
        related=(
            "mechanical/R-7002",
            "mechanical/R-7003",
            "mechanical/R-7004",
            "mechanical/R-7005",
            "mechanical/R-7201",
        ),
        formula=_formula,
    )
)
