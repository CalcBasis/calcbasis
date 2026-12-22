"""mechanical/M-5104 — buckling of a compression spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._spring import ELASTIC, IS_7906_1, SHEAR_MODULUS, coil

CALC_ID = "mechanical/M-5104"

SEATING = {
    "fixed_free": 2.0,
    "both_pivoted": 1.0,
    "fixed_sliding": 1.0,
    "fixed_pivoted": 0.7,
    "both_fixed": 0.5,
}


def _formula(v, ctx):
    big_d, free = v["coil_diameter"], v["free_length"]
    ratio = v["shear_modulus"] / v["elastic_modulus"]
    if not 0.0 < ratio < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shear modulus is {ratio:.3g} times the modulus of elasticity.",
            hint="For metals G is about 0.38 to 0.4 times E; check the two inputs.",
        )
    nu = SEATING[v["seating"]]
    slender = nu * free / big_d
    never = math.pi * math.sqrt((1.0 - ratio) / (0.5 + ratio))
    result = {
        "slenderness": free / big_d,
        "effective_slenderness": slender,
        "safe_slenderness": never,
        "safe_free_length": never * big_d / nu,
    }
    travel = v["deflection"]
    if travel is not None and travel >= free:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the deflection of {travel:g} mm is not smaller than the free length of {free:g} mm.",
            hint="Give the deflection from the free length, not the length under load.",
        )
    root = 1.0 - (1.0 - ratio) / (0.5 + ratio) * (math.pi / slender) ** 2
    if root < 0.0:
        return result
    limit = free * 0.5 / (1.0 - ratio) * (1.0 - math.sqrt(root))
    result["buckling_deflection"] = limit
    result["buckling_length"] = free - limit
    if travel is not None:
        result["utilization"] = 100.0 * travel / limit
        if travel > limit * (1.0 + 1e-9):
            ctx.warn(
                "spring_buckles",
                f"The spring buckles after {limit:.4g} mm, before it reaches {travel:g} mm. Guide it in a sleeve or on a pin, "
                "or use a larger coil or two shorter springs with a guided plate between them.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of a compression spring",
        version="1.0.0",
        summary=(
            "Deflection at which a slender compression spring bends out sideways, for five kinds of seats, and the free length "
            "below which it never does."
        ),
        keywords=(
            "spring buckling",
            "slender spring",
            "spring stability",
            "spring guide",
            "弹簧失稳",
            "压缩弹簧稳定性",
            "细长比",
            "弹簧屈曲",
        ),
        inputs=(
            coil(),
            positive("free_length", "Length of the spring without load.", "mm", "L_0"),
            positive("deflection", "Largest deflection in use.", "mm", "s", required=False),
            Param(
                "seating",
                "Seats of the spring. fixed: flat end on a flat seat that cannot tilt. pivoted: a seat that can tilt. "
                "fixed_free: the upper seat can tilt and move sideways. fixed_sliding: the upper seat cannot tilt but can move "
                "sideways. both_fixed: neither seat can tilt or move sideways.",
                kind="choice",
                choices=tuple(SEATING),
                default="both_pivoted",
                default_reason="on the safe side for guided plates",
            ),
            SHEAR_MODULUS,
            ELASTIC,
        ),
        outputs=(
            Output("effective_slenderness", "Seating factor times free length over coil diameter.", "1", "λ_ν"),
            Output("safe_slenderness", "Below this value the spring never buckles.", "1", "λ_s"),
            Output("safe_free_length", "Longest free length that never buckles with these seats.", "mm", "L_s"),
            Output(
                "buckling_deflection", "Deflection at which the spring buckles; absent if it never does.", "mm", "s_K"
            ),
            Output("buckling_length", "Length of the spring at that point.", "mm", "L_K"),
            Output("utilization", "Deflection over the buckling deflection.", "percent", "U"),
            Output("slenderness", "Free length over coil diameter.", "1", "λ"),
        ),
        formulas=(
            "λ = L_0/D, λ_ν = ν·λ, γ = G/E",
            "s_K = L_0·0.5/(1 − γ)·[1 − √(1 − (1 − γ)/(0.5 + γ)·(π/λ_ν)²)]",
            "λ_s = π·√((1 − γ)/(0.5 + γ)), L_s = λ_s·D/ν",
            "ν = 2 (fixed and free), ν = 1 (both pivoted, or fixed and sliding)",
            "ν = 0.7 (fixed and pivoted), ν = 0.5 (both fixed)",
        ),
        assumptions=("Round wire, force along the axis, seats that behave as chosen.",),
        limitations=(
            "Real springs buckle a little earlier than calculated; keep a margin.",
            "The formula also gives values for deflections the coils do not allow; compare with mechanical/M-5103.",
            "Side loads or crooked ends bend the spring from the start; see mechanical/M-5108.",
        ),
        sources=(IS_7906_1,),
        related=("mechanical/M-5101", "mechanical/M-5103", "mechanical/M-5108"),
        formula=_formula,
    )
)
