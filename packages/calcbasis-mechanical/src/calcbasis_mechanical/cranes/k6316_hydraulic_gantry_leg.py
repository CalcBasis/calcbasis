"""mechanical/K-6316 — leg of a hydraulic gantry on its track."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6316"


def _formula(v, ctx):
    load, high = v["leg_load"], v["height"]
    bend = v["elastic_modulus"] * v["inertia"] * 0.01  # kN·m²
    foot = v["base_stiffness"] * 1000.0  # kN·m/rad
    low, top = 0.0, math.pi / 2.0
    for _ in range(200):  # u·tan u = c·h/(E·I)
        mid = 0.5 * (low + top)
        if mid * math.tan(mid) < foot * high / bend:
            low = mid
        else:
            top = mid
    critical = bend * (low / high) ** 2
    if load >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the leg buckles or falls over.",
            hint="Lower the leg or use a wider and stiffer base.",
        )
    turn = high * math.sqrt(load / bend)
    reach = high * math.tan(turn) / turn
    start = v["lean"] / 1000.0 + v["side_force"] / load
    lever = start * reach / (1.0 - load * reach / foot)  # base moment over leg load
    plain = start * high
    out = {
        "top_shift": (lever - v["side_force"] * high / load) * 1000.0,
        "base_moment": load * lever,
        "first_moment": load * plain,
        "load_shift": lever * 1000.0,
        "critical_load": critical,
        "safety": critical / load,
    }
    if start > 0.0:
        out["growth"] = lever / plain
    if v["base_width"] is not None:
        half = v["base_width"] / 2.0
        if lever >= half:
            raise CalcError("out_of_scope", f"{CALC_ID}: the leg tips over its base.", hint="Use a wider base.")
        out["base_share"] = 100.0 * lever / half
        if lever > half / 3.0 * (1.0 + 1e-9):
            ctx.warn("base_lifts", "One edge of the base lifts. The base then turns more easily than assumed.")
    if v["area"] is not None and v["section_modulus"] is not None:
        out["leg_stress"] = load / v["area"] * 10.0 + load * lever / v["section_modulus"] * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic gantry: stability of a leg",
        version="1.0.0",
        summary="Leg of a hydraulic gantry as a free standing column on a base that can turn: buckling load, shift of the top from a side force and a leaning track, moment at the base and tipping of the base.",
        keywords=(
            "hydraulic gantry leg stability",
            "telescopic gantry side load tip over",
            "gantry jack leg out of plumb",
            "hydraulic gantry track settlement",
            "液压 龙门吊 立柱 稳定",
            "液压 提升 门架 侧向力",
            "举升 门架 立柱 倾斜",
            "液压 顶升 龙门 倾覆",
        ),
        inputs=(
            positive("leg_load", "Load on one leg, with its share of the header beam.", "kN", "P"),
            optional_zero("side_force", "Side force at the top of this leg.", "kN", "H", "no side force"),
            optional_zero(
                "lean",
                "Lean of the leg before loading, from the track and from play in the leg.",
                "mm/m",
                "ψ",
                "leg stands straight",
            ),
            positive("height", "Height of the header beam above the base.", "m", "h"),
            positive(
                "inertia",
                "Second moment of area of the leg. For a leg with stages use the value that gives the same shift.",
                "cm**4",
                "I",
            ),
            positive("base_stiffness", "Moment that turns the base by 1 mrad on track and ground.", "kN*m/mrad", "c"),
            positive("base_width", "Width of the base in this direction.", "m", "b", required=False),
            positive("area", "Area of the leg at the base.", "cm**2", "A", required=False),
            positive("section_modulus", "Section modulus of the leg at the base.", "cm**3", "W", required=False),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("safety", "Buckling load over leg load.", "1", "ν"),
            Output("critical_load", "Buckling load of the leg on its base.", "kN", "P_k"),
            Output("top_shift", "Shift of the top.", "mm", "δ"),
            Output("base_moment", "Moment at the base.", "kN*m", "M"),
            Output("first_moment", "Moment at the base before the leg bends.", "kN*m", "M_0"),
            Output("growth", "Growth of the moment from the shift.", "1", "κ"),
            Output("load_shift", "Shift of the ground force from the middle of the base.", "mm", "e"),
            Output(
                "base_share",
                "This shift in percent of half the base width. At 100 percent the leg tips.",
                "percent",
                "η",
            ),
            Output("leg_stress", "Largest stress in the leg.", "MPa", "σ"),
        ),
        formulas=(
            "u·tan u = c·h/(E·I), u < π/2, P_k = E·I·u²/h², ν = P_k/P",
            "t = √(E·I/P)·tan(h·√(P/(E·I)))",
            "e = (ψ + H/P)·t/(1 − P·t/c)",
            "M = P·e, M_0 = (P·ψ + H)·h, κ = M/M_0",
            "δ = e − H·h/P",
            "η = e/(b/2), σ = P/A + M/W",
        ),
        assumptions=(
            "The leg stands alone. The header beam gives no support to the side.",
            "The load pushes straight down at the top and follows the shift of the top.",
            "The base turns like a spring, the leg bends like an even column.",
        ),
        limitations=(
            "Soft or uneven ground makes the base turn more. Test the track with load before the lift.",
            "A header beam that slides on the leg, or a load that swings, adds side force.",
            "Oil that leaks or legs that lift at different speeds change the load of each leg.",
            "Stay far below the buckling load, because small errors then grow little. The maker gives the rated load for each height.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-6317",
            "mechanical/K-6304",
            "mechanical/K-5209",
        ),
        formula=_formula,
    )
)
