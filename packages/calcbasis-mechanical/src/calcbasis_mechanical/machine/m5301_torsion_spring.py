"""mechanical/M-5301 — rate, bending stress and angle of a helical torsion spring."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import CURVED_BEAM, ELASTIC, active, bending_factor, coil, index, wire

CALC_ID = "mechanical/M-5301"

COILED_BEAM = Source(
    title="Helical torsion spring as a long bent bar",
    license_status="own_derivation",
    note="The moment is the same in every section of the coils, so the ends turn by M·l/(E·I) with the wire length "
    "l = π·D·n and I = π·d⁴/64. A tangential arm with the length l_1, loaded across its end, adds the angle of a wire of "
    "the length l_1/3.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    given = exactly_one(CALC_ID, v, "moment", "angle")
    w = index(CALC_ID, ctx, d, big_d)
    if n < 2.0 * (1.0 - 1e-9):
        ctx.warn("few_coils", f"Only {n:g} active coils; friction and the arms then change the result a lot.")
    length = math.pi * big_d * n
    arms = (v["first_arm"] + v["second_arm"]) / 3.0
    stiff = v["elastic_modulus"] * math.pi * d**4 / 64.0 / (length + arms)  # N·mm per radian
    per_degree = math.radians(stiff)
    moment = v["moment"] * 1000.0 if given == "moment" else v["angle"] * per_degree
    angle = moment / per_degree
    q = bending_factor(big_d / 2.0, d)
    stress = 32.0 * moment / (math.pi * d**3)
    result = {
        "angular_rate": per_degree,
        "spring_moment": moment / 1000.0,
        "twist_angle": angle,
        "bending_stress": stress,
        "corrected_stress": q * stress,
        "correction_factor": q,
        "spring_index": w,
        "energy": moment * math.radians(angle) / 2000.0,
        "coil_angle_share": 100.0 * length / (length + arms),
    }
    limit = v["allowable_stress"]
    if limit is not None:
        result["utilization"] = 100.0 * stress / limit
        if stress > limit * (1.0 + 1e-9):
            ctx.warn("stress_too_high", f"The bending stress of {stress:.4g} MPa is above the allowable {limit:g} MPa.")
    return result


def _arm(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, unit="mm", symbol=symbol, default=0.0, default_reason="arm held firmly or very short", hard_min=0.0
    )


register(
    Calculation(
        id=CALC_ID,
        name="Torsion spring rate and stress",
        version="1.0.0",
        summary=(
            "Angular rate, angle, moment and bending stress of a helical torsion spring of round wire, with the bending of its "
            "arms."
        ),
        keywords=(
            "torsion spring",
            "helical torsion spring",
            "leg spring",
            "clothes peg spring",
            "EN 13906-3",
            "扭转弹簧",
            "扭簧",
            "扭簧刚度",
        ),
        inputs=(
            wire(),
            coil(),
            active("Number of active coils, without the arms."),
            positive("moment", "Moment about the spring axis. Give this or angle.", "N*m", "M", required=False),
            positive("angle", "Angle by which the ends turn against each other.", "deg", "φ", required=False),
            _arm("first_arm", "Length of the first arm, tangential and loaded across its free end.", "l_1"),
            _arm("second_arm", "Length of the second arm, of the same kind.", "l_2"),
            ELASTIC,
            positive("allowable_stress", "Allowable bending stress of the wire.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("angular_rate", "Moment per degree.", "N*mm/deg", "R_φ"),
            Output("spring_moment", "Moment.", "N*m", "M"),
            Output("twist_angle", "Angle between the ends, with the bending of the arms.", "deg", "φ"),
            Output("bending_stress", "Bending stress without correction, for a resting load.", "MPa", "σ"),
            Output(
                "corrected_stress", "Bending stress at the inner edge of the coil, for a moving load.", "MPa", "σ_q"
            ),
            Output("utilization", "Bending stress over the allowable one.", "percent", "U"),
            Output("energy", "Work stored in the spring.", "J", "W"),
            Output("coil_angle_share", "Part of the angle that comes from the coils.", "percent", "p"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
            Output("correction_factor", "Factor for the curvature of the wire.", "1", "q"),
        ),
        formulas=(
            "M = R_φ·φ, R_φ = E·π·d⁴/(64·(π·D·n + (l_1 + l_2)/3))",
            "σ = 32·M/(π·d³), σ_q = q·σ",
            "q = (r_n − r_i)·d/(8·(r − r_n)·r_i), r = D/2, r_i = r − d/2, r_n = (r + √(r² − d²/4))/2",
            "W = M·φ/2, w = D/d",
        ),
        assumptions=(
            "Round wire, coils that do not rub on each other, moment in the winding direction.",
            "Small pitch, so that the wire bends and hardly twists.",
        ),
        limitations=(
            "Turned against the winding direction the residual stresses are unfavourable; ask the spring maker.",
            "The spring gets narrower and longer when it is wound up; see mechanical/M-5302.",
            "The formulas are derived here. EN 13906-3 was not read; compare with it where the spring must follow it.",
        ),
        sources=(COILED_BEAM, CURVED_BEAM),
        related=("mechanical/M-5302", "mechanical/M-5306"),
        formula=_formula,
    )
)
