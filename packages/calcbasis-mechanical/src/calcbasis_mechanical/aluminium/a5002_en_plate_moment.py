"""mechanical/A-5002 — flat aluminium plates under a moment in their plane (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    CLASS,
    EN_NOTE,
    EPS,
    GAMMA_1,
    GAMMA_2,
    LIMITS,
    PROOF,
    ULTIMATE,
    WELDS,
    check_strengths,
    choice,
    en1999,
    load,
    local_factor,
    passes,
    positive,
)

CALC_ID = "mechanical/A-5002"


def _formula(v, ctx):
    check_strengths(v)
    width, thickness, strength = v["width"], v["thickness"], v["proof_strength"]
    beta, eps = 0.4 * width / thickness, sqrt(250.0 / strength)
    key = (v["part"], v["buckling_class"], v["welds"])
    _, second, third = (eps * most for most in LIMITS[key])
    share = local_factor(*key, beta / eps)
    elastic, plastic = thickness * width**2 / 6.0, thickness * width**2 / 4.0
    if beta <= second * (1.0 + EPS):
        found, counted = 2.0, plastic
    elif beta <= third * (1.0 + EPS):
        found, counted = 3.0, elastic + (third - beta) / (third - second) * (plastic - elastic)
    else:
        found, half = 4.0, width / 2.0
        # the compressed half gets the reduced thickness; the neutral axis moves towards the tension edge
        area = half * (1.0 + share)
        level = (half * half / 2.0 + share * half * 1.5 * half) / area  # from the tension edge
        inertia = thickness * half**3 * (1.0 + share) / 12.0
        inertia += thickness * half * ((level - half / 2.0) ** 2 + share * (1.5 * half - level) ** 2)
        counted = inertia / max(level, width - level)
    out = {"yield_resistance": counted * strength / v["gamma_m1"] / 1.0e6}
    if v["net_modulus"] is not None:
        out["net_resistance"] = v["net_modulus"] * v["ultimate_strength"] / v["gamma_m2"] / 1.0e6
    lowest = min(out.values())
    use = v["moment"] / lowest
    passes(ctx, use, "The plate")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "effective_modulus": counted,
        "buckling_factor": share,
        "section_class": found,
        "slenderness_parameter": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat aluminium plates under a moment in their plane (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an unstiffened rectangular aluminium plate to a moment that acts in its plane, "
            "by Eurocode 9, with local buckling of the pressed half."
        ),
        keywords=(
            "unstiffened plate in-plane bending aluminium",
            "plate edge moment buckling aluminum Eurocode 9",
            "EN 1999 6.5.3 plate in-plane moment",
            "铝合金 无加劲板 面内弯矩",
            "欧标 铝板 面内受弯 屈曲",
        ),
        inputs=(
            load("moment", "Design moment in the plane of the plate.", "kN*m", "M_Ed"),
            positive("width", "Width, the depth in bending.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
            choice(
                "part",
                "internal if both long edges are held, outstand if the pressed one is free.",
                "internal",
                "outstand",
            ),
            CLASS,
            WELDS,
            positive(
                "net_modulus",
                "Elastic modulus of the net section at holes and welds, with ρ_u in soft zones.",
                "mm**3",
                "W_net",
                required=False,
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN*m", "M_Rd"),
            Output("yield_resistance", "Resistance to yielding and buckling.", "kN*m", "M_o,Rd"),
            Output("net_resistance", "Resistance at holes and welds.", "kN*m", "M_u,Rd"),
            Output("effective_modulus", "Section modulus that counts.", "mm**3", "W"),
            Output("buckling_factor", "Factor on the thickness of the pressed half.", "1", "ρ_c"),
            Output("section_class", "Class of the plate; 2 stands for 1 or 2.", "1", "class"),
            Output("slenderness_parameter", "Slenderness parameter.", "1", "β", intermediate=True),
        ),
        formulas=(
            "β = 0.40·b/t, compared with β_2 and β_3 of A-1503",
            "class 1, 2: W = t·b²/4",
            "class 3: W = W_el + (β_3 − β)/(β_3 − β_2)·(t·b²/4 − W_el), W_el = t·b²/6",
            "class 4: W with ρ_c·t in the pressed half, ρ_c as in A-1605",
            "M_o,Rd = W·f_o/γ_M1, M_u,Rd = W_net·f_u/γ_M2",
            "U = M_Ed/min(M_o,Rd; M_u,Rd)",
        ),
        assumptions=("No lengthwise welds inside the width.",),
        limitations=(
            EN_NOTE,
            (
                "If the moment falls along the plate, class 4 buckling may be checked at 0.4 times the buckling "
                "half wavelength from the end with the larger moment."
            ),
            ("A stress that varies across the width is split into a force (A-5001) and a moment, then use A-5004."),
        ),
        sources=(en1999("6.5.3 and 6.5.4", "Unstiffened plates under in-plane moment."),),
        related=(
            "mechanical/A-5001",
            "mechanical/A-5003",
            "mechanical/A-5004",
        ),
        formula=_formula,
    )
)
