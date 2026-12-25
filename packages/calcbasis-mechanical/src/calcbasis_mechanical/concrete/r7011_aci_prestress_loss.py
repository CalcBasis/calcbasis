"""mechanical/R-7011 — Friction, anchor slip and stress limits of a tendon (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    SCOPE_CODES,
    aci318,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-7011"


def _formula(v, ctx):
    jack, ultimate, elastic = v["jacking_stress"], v["tendon_strength"], v["tendon_yield"]
    if elastic > ultimate:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tendon_yield must not be above tendon_strength.",
            hint="It is about 0.85 or 0.90 of the strength for strand.",
        )
    length = v["length"] * 1000.0
    power = v["wobble"] * v["length"] + v["friction"] * math.radians(v["angle"])
    if v["method"] == "linear":
        if power > 0.3 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the linear formula is only for K·l_x + μ·α up to 0.3.",
                hint="Choose method exact.",
            )
        far = jack / (1.0 + power)
    else:
        far = jack * math.exp(-power)
    limit = min(0.94 * elastic, 0.80 * ultimate)
    result = {
        "friction_exponent": power,
        "friction_loss": jack - far,
        "stress_after_friction": far,
        "jacking_limit": limit,
    }
    if jack > limit * (1.0 + 1e-9):
        ctx.warn("jacking_too_high", f"The jacking stress is above the limit of {limit:.4g} MPa (18.5.1).")
    anchor, highest, here = jack, jack, far
    if need_together(
        CALC_ID,
        "Give anchor_slip and tendon_modulus together, or leave both out.",
        anchor_slip=v["anchor_slip"],
        tendon_modulus=v["tendon_modulus"],
    ):
        if power <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: without friction the slip spreads over the whole tendon.",
                hint="Calculate the loss as slip times modulus over length, and enter it in other_losses.",
            )
        slope = (jack - far) / length
        reach = math.sqrt(v["anchor_slip"] * v["tendon_modulus"] / slope)
        anchor = jack - 2.0 * slope * reach
        if anchor <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slip takes away the whole stress at the anchor.",
                hint="The tendon is too short or the slip too large for this tendon.",
            )
        highest = jack - slope * reach
        here = min(far, anchor + slope * length)
        result |= {"slip_length": reach / 1000.0, "slip_loss": 2.0 * slope * reach}
        if reach > length:
            ctx.warn(
                "slip_reaches_section",
                "The slip of the anchor reaches past this section. The tendon must go on for at least the slip length.",
            )
    rest = v["other_losses"]
    if rest >= here:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: other_losses are larger than the stress in the tendon.",
            hint="Enter the sum of the later losses in MPa.",
        )
    end, later = 0.70 * ultimate, min(0.82 * elastic, 0.74 * ultimate)
    if anchor > end * (1.0 + 1e-9):
        ctx.warn("anchor_stress_too_high", f"The stress at the anchor is above 0.70·f_pu = {end:.4g} MPa (18.5.1).")
    if highest > later * (1.0 + 1e-9):
        ctx.warn(
            "tendon_stress_too_high",
            f"The highest stress in the tendon is above the limit of {later:.4g} MPa after the prestress acts (18.5.1).",
        )
    return result | {
        "anchor_stress": anchor,
        "anchor_limit": end,
        "highest_stress": highest,
        "tendon_limit": later,
        "section_stress": here,
        "effective_stress": here - rest,
        "total_loss": 100.0 * (jack - here + rest) / jack,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Friction, anchor slip and stress limits of a tendon (ACI 318-95)",
        version="1.0.0",
        summary="Stress of a post-tensioned tendon after friction, slip at the anchor and later losses, with the limits of the code, to ACI 318-95, 18.5 and 18.6.",
        keywords=(
            "prestress loss",
            "friction loss",
            "wobble coefficient",
            "curvature friction",
            "anchorage seating",
            "effective prestress",
            "jacking stress",
            "ACI 318",
            "预应力损失",
            "摩擦损失",
            "锚具回缩",
            "张拉控制应力",
            "有效预应力",
            "美标预应力损失",
        ),
        inputs=(
            positive("jacking_stress", "Stress in the tendon at the jack.", "MPa", "f_pj"),
            positive(
                "tendon_strength",
                "Specified tensile strength of the tendon, 1860 MPa for Grade 270 strand.",
                "MPa",
                "f_pu",
            ),
            positive("tendon_yield", "Specified yield strength of the tendon.", "MPa", "f_py"),
            positive("length", "Length of the tendon from the jack to the section.", "m", "l_x"),
            not_negative(
                "angle", "Sum of all changes of angle of the tendon from the jack to the section.", "deg", "α"
            ),
            not_negative(
                "wobble",
                "Wobble coefficient per metre. The commentary gives 0.0005 to 0.0020 per foot for strand in ducts, that is 0.0016 to 0.0066 per metre.",
                "1/m",
                "K",
            ),
            not_negative(
                "friction",
                "Curvature friction coefficient. The commentary gives 0.15 to 0.25 for strand in ducts and 0.05 to 0.15 for greased or coated tendons.",
                "1",
                "μ",
            ),
            Param(
                "method",
                "exact: Eq. (18-1). linear: Eq. (18-2).",
                kind="choice",
                choices=("exact", "linear"),
                default="exact",
                default_reason="valid for every length",
            ),
            positive("anchor_slip", "Slip of the wedges when the jack lets go.", "mm", "Δ_s", False),
            positive("tendon_modulus", "Modulus of elasticity of the tendon, from its supplier.", "MPa", "E_p", False),
            zero(
                "other_losses",
                "Sum of the losses from elastic shortening, creep, shrinkage and relaxation.",
                "MPa",
                "Δ_f",
                "no later losses",
            ),
        ),
        outputs=(
            Output("effective_stress", "Stress at the section after all losses.", "MPa", "f_se"),
            Output("total_loss", "All losses over the jacking stress.", "percent", "p"),
            Output("friction_exponent", "Exponent of the friction formula.", "1", "κ"),
            Output("friction_loss", "Loss from friction.", "MPa", "f_fr"),
            Output("stress_after_friction", "Stress at the section before the jack lets go.", "MPa", "f_x"),
            Output("slip_length", "Length that feels the slip of the anchor.", "m", "l_s"),
            Output("slip_loss", "Loss at the anchor from this slip.", "MPa", "f_sl"),
            Output("anchor_stress", "Stress at the anchor after the slip.", "MPa", "f_a"),
            Output("highest_stress", "Highest stress along the tendon after the slip.", "MPa", "f_m"),
            Output("section_stress", "Stress at the section after friction and slip.", "MPa", "f_i"),
            Output("jacking_limit", "Limit of the jacking stress.", "MPa", "f_j1"),
            Output("anchor_limit", "Limit at the anchor after the slip.", "MPa", "f_a1"),
            Output("tendon_limit", "Limit of the highest stress after the slip.", "MPa", "f_m1"),
        ),
        formulas=(
            "κ = K·l_x + μ·α, f_x = f_pj·e^(−κ), f_fr = f_pj − f_x",
            "linear, for κ ≤ 0.3: f_x = f_pj/(1 + κ)",
            "m = f_fr/l_x, l_s = √(Δ_s·E_p/m), f_sl = 2·m·l_s",
            "f_a = f_pj − f_sl, f_m = f_pj − m·l_s, f_i = min(f_x, f_a + m·l_x)",
            "f_se = f_i − Δ_f, p = (f_pj − f_se)/f_pj",
            "f_j1 = min(0.94·f_py, 0.80·f_pu), f_a1 = 0.70·f_pu, f_m1 = min(0.82·f_py, 0.74·f_pu)",
        ),
        assumptions=(
            "Between the jack and the section the stress falls in a straight line for the slip of the anchor.",
            "The friction is the same in both directions.",
        ),
        limitations=(
            SCOPE_CODES,
            "The code names elastic shortening, creep, shrinkage and relaxation, but has no formulas for them. Enter their sum in other_losses.",
            "The makers of the tendon and the anchor may ask for a lower jacking stress.",
            "The friction coefficients scatter. Compare the measured elongation with the calculation, see R-7012.",
        ),
        sources=(
            aci318("18.5", "Limits of the tendon stress."),
            aci318("18.6", "Losses and friction, Table R18.6.2."),
        ),
        related=(
            "mechanical/R-7606",
            "mechanical/R-7306",
            "mechanical/R-7012",
            "mechanical/R-7002",
        ),
        formula=_formula,
    )
)
