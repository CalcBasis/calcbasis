"""mechanical/A-3104 — aluminium beams with a weld across that buckle sideways (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    GAMMA_2,
    LATERAL,
    PROOF,
    RHO_O,
    RHO_U,
    ULTIMATE,
    across_factor,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    need,
    optional,
    passes,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-3104"


def _formula(v, ctx):
    check_strengths(v)
    long_zone = v["zone_length"] is not None and v["least_width"] is not None and v["zone_length"] > v["least_width"]
    if long_zone:
        local = need(v, "haz_proof_factor", "A long soft zone")
    else:
        local = (
            v["haz_ultimate_factor"] * v["ultimate_strength"] / v["gamma_m2"] / (v["proof_strength"] / v["gamma_m1"])
        )
    local = min(1.0, local)
    section = v["shape_factor"] * v["elastic_modulus"] * v["proof_strength"] / 1.0e6
    curve = LATERAL[v["section_class"]]
    relative = sqrt(section / v["critical_moment"])
    plain, soft = reduction(relative, *curve), reduction(relative * sqrt(local), *curve)
    section /= v["gamma_m1"]
    length, place = v["length"], v["weld_distance"]
    if place is not None and place > length / 2.0 * (1.0 + EPS):
        raise bad("The weld is more than half the length from the nearest end.", "Measure from the nearer end.")
    across = across_factor(soft, local, None if long_zone else place, length)
    weld_moment = v["moment"] if v["weld_moment"] is None else v["weld_moment"]
    buckling = min(plain, soft * across) * section
    out = {
        "buckling_utilization": v["moment"] / buckling,
        "local_utilization": weld_moment / (local * section),
    }
    use = max(out.values())
    passes(ctx, use, "The beam")
    return {
        "utilization": use,
        "buckling_resistance": buckling,
        "local_resistance": local * section,
        **out,
        "plain_resistance": plain * section,
        "local_factor": local,
        "weld_place_factor": across,
        "reduction_factor": soft,
        "relative_slenderness": relative * sqrt(local),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams with a weld across the member (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Bending and sideways buckling of an aluminium beam that is softened at one place by a weld "
            "across it, by Eurocode 9. A weld near a support costs less than one at mid-span."
        ),
        keywords=(
            "transverse weld aluminium beam bending",
            "cross weld heat affected zone aluminum beam sideways buckling",
            "omega xLT localized weld EN 1999 6.3.3.3",
            "铝合金梁 横向焊缝 受弯",
            "欧标 铝梁 局部热影响区 侧扭",
        ),
        inputs=(
            load("moment", "Largest design moment between points held sideways.", "kN*m", "M_Ed"),
            load(
                "weld_moment",
                "Design moment at the weld; without it the largest moment is used.",
                "kN*m",
                "M_w",
                required=False,
            ),
            choice("section_class", "Class of the section in bending (A-1503).", "class_1_2", "class_3_4"),
            positive("elastic_modulus", "Elastic section modulus of the gross section.", "mm**3", "W_el"),
            positive(
                "shape_factor",
                "Shape factor (A-3101).",
                "1",
                "α",
                hard_max=3.0,
                default=1.0,
                default_reason="Elastic resistance, on the safe side for classes 1 to 3.",
            ),
            positive("critical_moment", "Elastic critical moment (A-3103).", "kN*m", "M_cr"),
            positive("length", "Buckling length between points held sideways.", "mm", "l_c"),
            load(
                "weld_distance",
                (
                    "Distance from the weld to the nearer point held sideways. Without it the weld is taken at the "
                    "middle."
                ),
                "mm",
                "x_s",
                required=False,
            ),
            RHO_U,
            optional(RHO_O),
            positive(
                "zone_length",
                "Length of the soft zone along the member, to see if it is a long one.",
                "mm",
                "l_haz",
                required=False,
            ),
            positive(
                "least_width", "Least width of the section, such as the flange width.", "mm", "b_min", required=False
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Larger of the two checks.", "1", "U"),
            Output("buckling_resistance", "Resistance to sideways buckling.", "kN*m", "M_b,Rd"),
            Output("local_resistance", "Resistance of the softened section.", "kN*m", "M_w,Rd"),
            Output("buckling_utilization", "Buckling check.", "1", "U_b"),
            Output("local_utilization", "Check at the weld.", "1", "U_w"),
            Output("plain_resistance", "Buckling resistance without the weld.", "kN*m", "M_b,0"),
            Output("local_factor", "Factor of the softened section.", "1", "ω_0"),
            Output("weld_place_factor", "Factor for the place of the weld.", "1", "ω_xLT"),
            Output("reduction_factor", "Reduction factor with the soft zone.", "1", "χ_LT"),
            Output(
                "relative_slenderness", "Relative slenderness with the soft zone.", "1", "λ_haz,LT", intermediate=True
            ),
        ),
        formulas=(
            "ω_0 = ρ_u·f_u/γ_M2/(f_o/γ_M1), at most 1; long soft zone: ω_0 = ρ_o",
            "M_Rd = α·W_el·f_o/γ_M1, λ_haz,LT = √(α·W_el·f_o/M_cr)·√ω_0, χ_LT as in A-3102",
            "ω_xLT = ω_0/(χ_LT + (1 − χ_LT)·sin(π·x_s/l_c)), = ω_0 at the middle or for a long zone",
            "M_b,Rd = min(χ_LT·ω_xLT; χ_LT without weld)·M_Rd",
            "M_w,Rd = ω_0·M_Rd, U = max(M_Ed/M_b,Rd; M_w/M_w,Rd)",
        ),
        assumptions=(
            "The rule for members in bending and compression is used without axial force.",
            "A soft zone in one flange counts as if the whole section were soft.",
        ),
        limitations=(
            EN_NOTE,
            "With axial force use A-4104.",
            "Bolt holes instead of a weld: put A_net/A_g in place of ρ_u.",
        ),
        sources=(en1999("6.3.3.3 and 6.2.9.3", "Members with localized welds."),),
        related=(
            "mechanical/A-3102",
            "mechanical/A-3103",
            "mechanical/A-1203",
        ),
        formula=_formula,
    )
)
