"""mechanical/R-7008 — Losses of prestress (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_modulus,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-7008"
# Expressions (3.28) to (3.30): factor, exponent and loss after 1000 hours in percent
RELAXATION = {"class_1": (5.39, 6.7, 8.0), "class_2": (0.66, 9.1, 2.5), "class_3": (1.98, 8.0, 4.0)}


def _formula(v, ctx):
    fpk, jack, ep, x = v["tendon_strength"], v["jacking_stress"], v["tendon_modulus"], v["distance"]
    proof = v["proof_strength"] or 0.9 * fpk
    if proof > fpk or jack > proof:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stresses do not fit: jacking_stress ≤ proof_strength ≤ tendon_strength.",
            hint="Check the three stresses.",
        )
    f = v["concrete_strength"]
    check_range("en1992", f, None, CALC_ID)
    length, slip, post = v["tendon_length"], v["anchor_slip"], v["method"] == "post_tensioned"
    if x > length * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: distance is beyond the end of the tendon.", hint="It counts from the jack."
        )
    ecm = en_modulus(f)
    early = v["early_modulus"] * 1000.0 if v["early_modulus"] is not None else ecm
    friction, slipped, reach = 0.0, 0.0, None
    if post:
        turn = v["friction"] * ((v["turn_per_length"] or 0.0) + v["wobble"])
        friction = jack * (1.0 - math.exp(-turn * x))
        fall = jack * turn
        if slip > 0.0:
            reach = math.sqrt(slip / 1000.0 * ep / fall) if fall > 0.0 else math.inf
            if reach <= length:
                slipped = max(2.0 * fall * (reach - x), 0.0)
            else:
                slipped = slip / 1000.0 * ep / length + fall * (length - 2.0 * x)
                reach = length
        share = (v["tendon_count"] - 1.0) / (2.0 * v["tendon_count"])
    else:
        slipped = slip / 1000.0 * ep / length
        share = 1.0
    before = jack - friction - slipped
    elastic = share * ep * v["transfer_stress"] / early
    start = before - elastic
    if start <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing of the prestress is left.",
            hint="Check the friction values and the slip.",
        )
    factor, power, loss = RELAXATION[v["relaxation_class"]]
    rho = v["relaxation_1000h"] if v["relaxation_1000h"] is not None else loss
    held = start if post else before
    level = held / fpk
    relaxed = held * factor * rho * math.exp(power * level) * (v["hours"] / 1000.0) ** (0.75 * (1.0 - level)) * 1e-5
    ap, ac = v["tendon_area"], v["concrete_area"]
    creep = v["creep_coefficient"]
    top = v["shrinkage"] / 1000.0 * ep + 0.8 * relaxed + ep / ecm * creep * v["lasting_stress"]
    below = 1.0 + ep / ecm * ap / ac * (1.0 + ac / v["second_moment"] * v["tendon_offset"] ** 2) * (1.0 + 0.8 * creep)
    lasting = top / below
    end = start - lasting
    if end <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing of the prestress is left.",
            hint="Check creep, shrinkage and the stress of the concrete.",
        )
    if jack > min(0.8 * fpk, 0.9 * proof) * (1.0 + 1e-9):
        ctx.warn("jacking_too_high", "The stress at the jack is above min(0.8·f_pk, 0.9·f_p01) of 5.10.2.1.")
    if start > min(0.75 * fpk, 0.85 * proof) * (1.0 + 1e-9):
        ctx.warn("transfer_too_high", "The stress after anchoring is above min(0.75·f_pk, 0.85·f_p01) of 5.10.3.")
    result = {
        "friction_loss": friction,
        "slip_loss": slipped,
        "elastic_loss": elastic,
        "relaxation": relaxed,
        "lasting_loss": lasting,
        "stress_after_transfer": start,
        "stress_after_losses": end,
        "force_after_transfer": start * ap / 1000.0,
        "force_after_losses": end * ap / 1000.0,
        "total_loss": 100.0 * (jack - end) / jack,
    }
    if reach is not None and math.isfinite(reach):
        result["slip_reach"] = reach
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Losses of prestress (EN 1992-1-1)",
        version="1.0.1",
        summary="Losses of a tendon from friction, anchor slip, shortening, relaxation, creep and shrinkage, and the prestress before and after the lasting losses, to EN 1992-1-1, 5.10.",
        keywords=(
            "prestress losses",
            "friction loss",
            "wedge draw-in",
            "relaxation",
            "creep",
            "shrinkage",
            "elastic shortening",
            "post-tensioning",
            "EN 1992",
            "Eurocode 2",
            "预应力损失",
            "摩擦损失",
            "锚具回缩",
            "应力松弛",
        ),
        inputs=(
            Param(
                "method",
                "post_tensioned: stressed against the hardened concrete. pre_tensioned: stressed on a bed before the concrete is cast.",
                kind="choice",
                choices=("post_tensioned", "pre_tensioned"),
            ),
            positive("jacking_stress", "Stress of the tendon at the jack.", "MPa", "σ_max"),
            positive("tendon_strength", "Characteristic tensile strength of the tendons.", "MPa", "f_pk"),
            positive(
                "proof_strength",
                "Characteristic 0.1 % proof stress of the tendons. Left out: 0.9 of the tensile strength (3.3.6).",
                "MPa",
                "f_p01",
                False,
            ),
            Param(
                "tendon_modulus",
                "Modulus of the tendons.",
                unit="MPa",
                symbol="E_p",
                default=195000.0,
                default_reason="strand (3.3.6)",
                hard_min=180000.0,
                hard_max=215000.0,
            ),
            positive("tendon_area", "Area of all tendons in the section.", "mm**2", "A_p"),
            positive("tendon_length", "Length of the tendon, or of the stressing bed.", "m", "L"),
            not_negative("distance", "Distance from the jack to the section.", "m", "x"),
            Param(
                "friction",
                "Friction between tendon and duct. Only for post_tensioned.",
                unit="1",
                symbol="μ",
                default=0.19,
                default_reason="strand in a duct inside the concrete (Table 5.1)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            not_negative(
                "turn_per_length",
                "Sum of all changes of direction of the tendon, over its length. Only for post_tensioned.",
                "rad/m",
                "θ'",
                False,
            ),
            Param(
                "wobble",
                "Unplanned change of direction per metre of duct.",
                unit="rad/m",
                symbol="k",
                default=0.01,
                default_reason="the safe end of the range 0.005 to 0.01",
                hard_min=0.0,
                hard_max=0.05,
            ),
            not_negative("anchor_slip", "Slip of the wedges when the tendon is locked.", "mm", "w"),
            Param(
                "tendon_count",
                "Number of equal tendons that are stressed one after the other. Only for post_tensioned.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=1,
                default_reason="all tendons at once, no loss from shortening",
            ),
            not_negative(
                "transfer_stress",
                "Compression of the concrete at the level of the tendons just after transfer, from prestress and self-weight.",
                "MPa",
                "σ_c0",
            ),
            CYLINDER,
            positive(
                "early_modulus",
                "Modulus of the concrete at transfer. Left out: the value at 28 days.",
                "GPa",
                "E_c0",
                False,
            ),
            Param(
                "relaxation_class",
                "class_1: wire or strand with ordinary relaxation. class_2: wire or strand with low relaxation. class_3: hot-rolled and processed bars.",
                kind="choice",
                choices=("class_1", "class_2", "class_3"),
                default="class_2",
                default_reason="today's usual strand",
            ),
            positive(
                "relaxation_1000h",
                "Relaxation after 1000 hours from the certificate. Left out: 8, 2.5 or 4 percent for class 1, 2 or 3.",
                "percent",
                "ρ_1000",
                False,
            ),
            Param(
                "hours",
                "Time for the lasting losses.",
                unit="hour",
                symbol="t",
                default=500000.0,
                default_reason="the final value (3.3.2)",
                hard_min=1.0,
                hard_max=1000000.0,
            ),
            not_negative("shrinkage", "Shrinkage strain after transfer (mechanical/R-1102).", "mm/m", "ε_cs"),
            not_negative(
                "creep_coefficient", "Creep coefficient for a load at transfer (mechanical/R-1101).", "1", "φ_c"
            ),
            not_negative(
                "lasting_stress",
                "Compression of the concrete at the level of the tendons under prestress and the quasi-permanent load.",
                "MPa",
                "σ_cQ",
            ),
            positive("concrete_area", "Area of the concrete section.", "mm**2", "A_c"),
            positive("second_moment", "Second moment of area of the concrete section.", "mm**4", "I_c"),
            not_negative("tendon_offset", "Distance from the centroid of the section to the tendons.", "mm", "z_p"),
        ),
        outputs=(
            Output("stress_after_transfer", "Stress of the tendon just after transfer.", "MPa", "σ_pm0"),
            Output("stress_after_losses", "Stress of the tendon after all losses.", "MPa", "σ_pm"),
            Output("force_after_transfer", "Force just after transfer.", "kN", "P_m0"),
            Output("force_after_losses", "Force after all losses.", "kN", "P_mt"),
            Output("total_loss", "All losses over the stress at the jack.", "percent", "η"),
            Output("friction_loss", "Loss from friction.", "MPa", "Δσ_μ"),
            Output("slip_loss", "Loss from the slip of the wedges.", "MPa", "Δσ_sl"),
            Output("slip_reach", "Length over which the slip is felt.", "m", "l_sl"),
            Output("elastic_loss", "Loss from the shortening of the concrete at transfer.", "MPa", "Δσ_el"),
            Output("relaxation", "Relaxation of the tendon at a constant length.", "MPa", "Δσ_pr"),
            Output("lasting_loss", "Loss from creep, shrinkage and relaxation together.", "MPa", "Δσ_csr"),
        ),
        formulas=(
            "Δσ_μ = σ_max·(1 − e^(−μ·(θ' + k)·x)), post-tensioned",
            "l_sl = √(w·E_p/p), p = σ_max·μ·(θ' + k), Δσ_sl = 2·p·(l_sl − x) for l_sl ≤ L, else w·E_p/L + p·(L − 2·x)",
            "pre-tensioned: Δσ_μ = 0, Δσ_sl = w·E_p/L",
            "Δσ_el = j·E_p·σ_c0/E_c0, j = (n − 1)/(2·n), pre-tensioned: j = 1",
            "σ_pm0 = σ_max − Δσ_μ − Δσ_sl − Δσ_el",
            "class 1: Δσ_pr/σ_pi = 5.39·ρ_1000·e^(6.7·m)·(t/1000)^(0.75·(1 − m))·10⁻⁵, m = σ_pi/f_pk",
            "class 2: 0.66 and 9.1, class 3: 1.98 and 8.0 instead of 5.39 and 6.7",
            "Δσ_csr = (ε_cs·E_p + 0.8·Δσ_pr + (E_p/E_cm)·φ_c·σ_cQ)/(1 + (E_p/E_cm)·(A_p/A_c)·(1 + A_c·z_p²/I_c)·(1 + 0.8·φ_c))",
            "σ_pm = σ_pm0 − Δσ_csr, P_m0 = σ_pm0·A_p, P_mt = σ_pm·A_p",
            "η = (σ_max − σ_pm)/σ_max",
        ),
        assumptions=(
            "The tendon turns evenly over its length and is stressed from one end.",
            "For the slip, the stress falls in a straight line along the tendon. The friction on the way back is as large as on the way in.",
            "σ_pi is σ_pm0 for post-tensioned tendons, and the stress before the release for pre-tensioned ones. The small change from the lasting loads is left out.",
        ),
        limitations=(
            SCOPE_EN,
            "For bonded tendons at one section. For unbonded tendons use mean stresses over the length.",
            "Pre-tensioned: relaxation before the release and heat curing are not taken off on their own.",
            "The friction and slip of the real system come from its technical approval.",
        ),
        sources=(
            en1992("5.10.4 to 5.10.6", "Losses, Expressions (5.44) to (5.46) and Table 5.1."),
            en1992("3.3.2, 5.10.2, 5.10.3", "Relaxation, Expressions (3.28) to (3.30), and stress limits."),
            statics,
        ),
        related=(
            "mechanical/R-7601",
            "mechanical/R-7602",
            "mechanical/R-1101",
            "mechanical/R-1102",
        ),
        formula=_formula,
    )
)
