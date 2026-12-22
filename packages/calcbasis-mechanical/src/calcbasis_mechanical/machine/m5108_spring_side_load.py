"""mechanical/M-5108 — compression spring under axial and side load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import exactly_one, positive
from ._spring import ELASTIC, IS_7906_1, SHEAR_MODULUS, active, coil, index, rate, wahl, wire

CALC_ID = "mechanical/M-5108"

HARINGX = Source(
    title="Column with bending and shear flexibility under an axial force",
    license_status="own_derivation",
    note="The compressed spring as a column with the length L, the bending stiffness R·L·D²/(4·(1/2 + G/E)) and the shear "
    "stiffness R·L·E/G. With seats that stay parallel this gives equation (18) of IS 7906-1 exactly.",
)


def _formula(v, ctx):
    d, big_d, free = v["wire_diameter"], v["coil_diameter"], v["free_length"]
    given = exactly_one(CALC_ID, v, "force", "deflection")
    w = index(CALC_ID, ctx, d, big_d)
    stiff = rate(v["shear_modulus"], d, big_d, v["active_coils"])
    force = v["force"] if given == "force" else v["deflection"] * stiff
    travel = force / stiff
    if travel >= free:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {force:.4g} N would press the spring by {travel:.4g} mm, more than its free length.",
            hint="Check force, number of coils and free length.",
        )
    xi, slender = travel / free, free / big_d
    ratio = v["shear_modulus"] / v["elastic_modulus"]
    bend, push = 0.5 + ratio, ratio + (1.0 - xi) / xi
    angle = slender * xi * math.sqrt(bend * push)
    if angle >= math.pi / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the spring buckles sideways under {force:.4g} N alone.",
            hint="Use a shorter spring, a larger coil or a guide; mechanical/M-5104 gives the limit.",
        )
    eta = xi / (xi - 1.0 + math.sqrt(push / bend) * math.tan(angle) / slender)
    side = eta * stiff
    length = free - travel
    result = {
        "rate_ratio": eta,
        "side_rate": side,
        "axial_rate": stiff,
        "loaded_length": length,
    }
    side_given = [name for name in ("side_force", "side_deflection") if v[name] is not None]
    if not side_given:
        return result
    if len(side_given) == 2:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: side_force and side_deflection are both given.",
            hint="Give one of them; the other follows from the side rate.",
        )
    push_side = v["side_force"] if v["side_force"] is not None else v["side_deflection"] * side
    shift = push_side / side
    if shift >= big_d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the seats would move {shift:.4g} mm sideways, more than the coil diameter.",
            hint="Use a smaller side force, a shorter spring or a larger coil.",
        )
    stress = 8.0 / (math.pi * d**3) * (force * (big_d + shift) + push_side * (length - d))
    seat = 100.0 * push_side * length / (force * (big_d - shift))
    result.update(
        side_load=push_side,
        side_shift=shift,
        shear_stress=stress,
        corrected_stress=wahl(w) * stress,
        seat_utilization=seat,
    )
    if seat > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "seat_lifts",
            "The end coils lift off their seats on one side, so the side rate and the stress are no longer right. Press the "
            "spring more or hold its ends.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring under side load",
        version="1.0.0",
        summary=(
            "Sideways rate, sideways movement and stress of a compression spring between parallel seats, and whether its ends "
            "stay on the seats."
        ),
        keywords=(
            "lateral stiffness of a spring",
            "transverse spring rate",
            "side load on a spring",
            "horizontal spring stiffness",
            "弹簧横向刚度",
            "弹簧侧向力",
            "横向载荷",
        ),
        inputs=(
            wire(),
            coil(),
            active(),
            positive("free_length", "Length of the spring without load.", "mm", "L_0"),
            positive("force", "Force along the axis. Give this or deflection.", "N", "F", required=False),
            positive("deflection", "Deflection along the axis.", "mm", "s", required=False),
            positive("side_force", "Force across the axis.", "N", "F_Q", required=False),
            positive(
                "side_deflection",
                "Sideways movement of the seats, in place of the side force.",
                "mm",
                "s_Q",
                required=False,
            ),
            SHEAR_MODULUS,
            ELASTIC,
        ),
        outputs=(
            Output("side_rate", "Side force per sideways movement.", "N/mm", "R_Q"),
            Output("axial_rate", "Force per deflection along the axis.", "N/mm", "R"),
            Output("rate_ratio", "Side rate over axial rate.", "1", "η"),
            Output("loaded_length", "Length under the axial force.", "mm", "L"),
            Output("side_load", "Side force.", "N", "F_Q"),
            Output("side_shift", "Sideways movement of the seats.", "mm", "s_Q"),
            Output("shear_stress", "Largest shear stress without correction.", "MPa", "τ_max"),
            Output("corrected_stress", "Largest shear stress with the factor k, for a moving load.", "MPa", "τ_kmax"),
            Output("seat_utilization", "Tilting moment over the one that lifts an end off its seat.", "percent", "U_s"),
        ),
        formulas=(
            "ξ = s/L_0, λ = L_0/D, B = 1/2 + G/E, A = G/E + (1 − ξ)/ξ",
            "η = R_Q/R = ξ/[ξ − 1 + √(A/B)/λ·tan(λ·ξ·√(A·B))]",
            "s_Q = F_Q/R_Q, L = L_0 − s",
            "τ_max = 8/(π·d³)·[F·(D + s_Q) + F_Q·(L − d)], τ_kmax = k·τ_max",
            "U_s = F_Q·L/(F·(D − s_Q)) ≤ 1",
        ),
        assumptions=(
            "Both seats stay parallel and the end coils rest flat on them.",
            "Small sideways movement, so that the side rate stays constant.",
        ),
        limitations=(
            "The side rate depends on the seats; measure it where the exact value matters.",
            "A side load shortens the life of a spring; a guide or a joint is the better way.",
        ),
        sources=(IS_7906_1, HARINGX),
        related=("mechanical/M-5101", "mechanical/M-5104"),
        formula=_formula,
    )
)
