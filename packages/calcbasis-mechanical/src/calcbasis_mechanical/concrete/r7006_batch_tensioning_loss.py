"""mechanical/R-7006 — Loss from tensioning in batches and from a wound ring (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    modulus_of_concrete,
)
from ._prestress import CONTROL, MODULUS

CALC_ID = "mechanical/R-7006"


def _formula(v, ctx):
    count, batch = v["batches"], v["batch"]
    if batch > count:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: batch must not be above batches.", hint="The first batch is number 1."
        )
    control, loss = v["control_stress"], v["first_loss"]
    if loss >= control:
        raise CalcError("invalid_value", f"{CALC_ID}: the loss is above the control stress.", hint="Check first_loss.")
    if v["eccentricity"] > 0.0 and v["inertia"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an eccentric tendon needs inertia.",
            hint="Second moment of area of the net section.",
        )
    force = (control - loss) * v["batch_area"]
    one = force * (
        1.0 / v["section_area"] + (v["eccentricity"] ** 2 / v["inertia"] if v["inertia"] is not None else 0.0)
    )
    ratio = v["tendon_modulus"] / modulus_of_concrete(v["concrete"])
    later = count - batch
    raised = ratio * one * later
    ring = 0.0
    if v["ring_diameter"] is not None and v["ring_diameter"] <= 3.0 * (1.0 + 1e-9):
        ring = 30.0
    result = {
        "raise": raised,
        "jack_stress": control + raised,
        "stress_per_batch": one,
        "modulus_ratio": ratio,
        "first_raise": ratio * one * (count - 1),
        "mean_loss": ratio * one * (count - 1) / 2.0,
        "mean_loss_share": 100.0 * ratio * one * (count - 1) / 2.0 / control,
        "ring_loss": ring,
        "batch_force": force / 1e3,
    }
    if v["strength"] is not None:
        top = control + result["first_raise"]
        result["strength_share"] = 100.0 * top / v["strength"]
        if top > 0.80 * v["strength"] * (1.0 + 1e-9):
            ctx.warn(
                "jack_stress_too_high",
                "The raised stress of the first batch is above 0.80 of the strength, the limit of 10.1.3 for strands with its bonus. Accept the loss for the first batches instead.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Loss from tensioning in batches and from a wound ring (GB/T 50010)",
        version="1.0.0",
        summary="Stress that a post-tensioned tendon loses when later tendons press the concrete, the raised jack stress of each batch, and the loss of a ring wound with a spiral tendon.",
        keywords=(
            "batch tensioning",
            "elastic shortening",
            "prestress loss",
            "post-tensioned",
            "circular prestressing",
            "GB/T 50010",
            "分批张拉",
            "弹性压缩损失",
            "环形构件",
            "螺旋预应力筋",
            "局部挤压损失",
        ),
        inputs=(
            Param("batches", "Number of batches with the same force.", whole=True, unit="1", symbol="m", hard_min=2),
            Param(
                "batch",
                "Batch that you ask for. 1 is tensioned first.",
                whole=True,
                unit="1",
                symbol="i",
                hard_min=1,
                default=1,
                default_reason="the first batch loses most",
            ),
            positive("batch_area", "Area of the tendons of one batch.", "mm**2", "A_p1"),
            CONTROL,
            zero(
                "first_loss",
                "Loss of one batch from friction and slip at the anchor, σ_l1 + σ_l2.",
                "MPa",
                "σ_l",
                "left out, on the safe side",
            ),
            positive("section_area", "Net area of the concrete section.", "mm**2", "A_n"),
            positive("inertia", "Second moment of area of the net section.", "mm**4", "I_n", False),
            zero(
                "eccentricity",
                "Distance of the tendons from the centroid of the section, the same for all batches.",
                "mm",
                "e",
                "tendons at the centroid",
            ),
            CONCRETE_GRADE,
            MODULUS,
            positive(
                "strength",
                "Characteristic strength of strands or wires, for a check of the jack stress.",
                "MPa",
                "f_ptk",
                False,
            ),
            positive("ring_diameter", "Diameter of a ring that is wound with a spiral tendon.", "m", "D", False),
        ),
        outputs=(
            Output(
                "raise",
                "Loss of this batch from the later ones, and the raise of its jack stress that makes up for it.",
                "MPa",
                "Δσ",
            ),
            Output("jack_stress", "Raised jack stress of this batch.", "MPa", "σ_i"),
            Output("first_raise", "The same for the first batch.", "MPa", "Δσ_1"),
            Output("mean_loss", "Mean loss of all batches without a raise.", "MPa", "σ_m"),
            Output("mean_loss_share", "This loss over the control stress.", "percent", "δ"),
            Output("stress_per_batch", "Concrete stress at the tendons from one batch.", "MPa", "σ_pc1"),
            Output("modulus_ratio", "Modulus of the tendon over that of the concrete.", "1", "α_E"),
            Output("batch_force", "Force of one batch.", "kN", "N_1"),
            Output("strength_share", "Raised stress of the first batch over the strength.", "percent", "k_1"),
            Output("ring_loss", "Loss of a wound ring from local crushing.", "MPa", "σ_l6"),
        ),
        formulas=(
            "N_1 = (σ_con - σ_l)·A_p1",
            "σ_pc1 = N_1·(1/A_n + e²/I_n)",
            "Δσ = α_E·σ_pc1·(m - i), α_E = E_p/E_c",
            "σ_i = σ_con + Δσ",
            "σ_m = α_E·σ_pc1·(m - 1)/2, δ = σ_m/σ_con",
            "σ_l6 = 30 MPa for D ≤ 3 m, else 0",
        ),
        assumptions=(
            "All batches have the same area, the same force and the same distance from the centroid.",
            "The section stays elastic and uncracked.",
        ),
        limitations=(
            SCOPE,
            "A member that lifts off its bed also feels its own weight. That stress is left out here.",
            "For tendons at different heights, work out the stress at each tendon by hand.",
            "The ring loss is only for post-tensioned rings with a spiral tendon, σ_l6 of Table 10.2.1.",
        ),
        sources=(
            gb50010("10.2.6", "Tensioning in batches."),
            gb50010("10.2.1, 10.1.3", "Ring loss and limit of the control stress."),
        ),
        related=(
            "mechanical/R-7001",
            "mechanical/R-7003",
            "mechanical/R-7007",
        ),
        formula=_formula,
    )
)
