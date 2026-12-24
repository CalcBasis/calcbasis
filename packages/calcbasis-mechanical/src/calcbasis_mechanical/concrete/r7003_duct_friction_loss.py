"""mechanical/R-7003 — Prestress loss from friction in the duct (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, zero
from ._prestress import (
    CONTROL,
    DUCT,
    SCOPE,
    duct_friction,
    gb50010,
)

CALC_ID = "mechanical/R-7003"


def _formula(v, ctx):
    wobble, friction = duct_friction(v, CALC_ID)
    control = v["control_stress"] - v["mouth_loss"]
    if control <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loss at the anchor mouth is above the control stress.",
            hint="mouth_loss is a small part of control_stress.",
        )
    turn = math.hypot(v["vertical_angle"], v["horizontal_angle"])
    exponent = wobble * v["distance"] + friction * math.radians(turn)
    loss = -control * math.expm1(-exponent)
    result = {
        "loss": loss,
        "loss_share": 100.0 * loss / control,
        "stress_left": control - loss,
        "exponent": exponent,
        "angle": turn,
        "used_wobble": wobble,
        "used_friction": friction,
    }
    if exponent <= 0.3 * (1.0 + 1e-9):
        result["simple_loss"] = control * exponent
    else:
        ctx.warn(
            "large_friction",
            "Friction takes more than a quarter of the stress. Stress the tendon from both ends or use fewer curves.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestress loss from friction in the duct (GB/T 50010)",
        version="1.0.0",
        summary="Loss from the curves and the wobble of a duct to GB/T 50010, 10.2.4, for sheaths, tubes, pulled cores and unbonded strands.",
        keywords=(
            "friction loss",
            "wobble",
            "curvature friction",
            "post-tensioning",
            "duct",
            "prestress loss",
            "GB/T 50010",
            "孔道摩擦损失",
            "波纹管",
            "摩擦系数",
            "后张法",
        ),
        inputs=(
            CONTROL,
            not_negative(
                "distance",
                "Length of the duct from the jack to the section. The length along the beam will do.",
                "m",
                "x",
            ),
            not_negative(
                "vertical_angle",
                "Sum of the angles by which the tendon turns in the vertical plane up to the section.",
                "deg",
                "α_v",
            ),
            zero(
                "horizontal_angle",
                "The same in the horizontal plane.",
                "deg",
                "α_h",
                "the tendon lies in a vertical plane",
            ),
            *DUCT,
            zero(
                "mouth_loss",
                "Stress lost in the mouth of a wedge anchor, from its maker or from a test.",
                "MPa",
                "σ_m",
                "no friction in the anchor",
            ),
        ),
        outputs=(
            Output("loss", "Loss at the section.", "MPa", "σ_l2"),
            Output("simple_loss", "The simple formula, for an exponent of at most 0.3.", "MPa", "σ_l2s"),
            Output("stress_left", "Stress at the section after friction.", "MPa", "σ_x"),
            Output("loss_share", "Loss over the stress behind the anchor.", "percent", "p_l"),
            Output("exponent", "Exponent κ·x + μ·θ.", "1", "k"),
            Output("angle", "Whole angle that counts.", "deg", "θ"),
            Output("used_wobble", "Wobble factor used.", "1/m", "κ_u"),
            Output("used_friction", "Friction factor used.", "1", "μ_u"),
        ),
        formulas=(
            "σ_l2 = (σ_con − σ_m)·(1 − e^(−k))",
            "k = κ_u·x + μ_u·θ, θ in radians",
            "θ = √(α_v² + α_h²)",
            "k ≤ 0.3: σ_l2s = (σ_con − σ_m)·k",
            "σ_x = σ_con − σ_m − σ_l2, p_l = σ_l2/(σ_con − σ_m)",
            "Table 10.2.4: κ = 0.0015, 0.0015, 0.0010, 0.0014, 0.0040 per metre in the order of the ducts",
            "Table 10.2.4: μ = 0.25, 0.15, 0.30, 0.55, 0.09; threaded bars 0.50 in metal sheaths and 0.60 in pulled cores",
        ),
        assumptions=("Angles add up without a sign: a bend up and a bend down both cost stress.",),
        limitations=(
            SCOPE,
            "For a curve that changes its plane from part to part, add √(Δα_v² + Δα_h²) of the parts yourself and enter the sum as vertical_angle.",
            "Real ducts can differ much from the table. Measure the friction on important jobs (GB 50666, Annex E).",
            "For a tendon that is stressed from both ends, measure from the nearer jack.",
        ),
        sources=(gb50010("10.2.4", "Friction loss, its simple form and Table 10.2.4."),),
        related=(
            "mechanical/R-7002",
            "mechanical/R-7012",
            "mechanical/R-7007",
        ),
        formula=_formula,
    )
)
