"""mechanical/C-6704 — Few piles that reduce the settlement of a raft on soft soil (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, positive
from ._ground import LAYERS, by_layers, corner

CALC_ID = "mechanical/C-6704"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."
PIERCE = {"sand": 1.0, "silt": 1.15, "clay": 1.3}


def _formula(v, ctx):
    b, length = sorted((v["plan_width"], v["plan_length"]))
    net, count = v["net_area"], v["pile_count"]
    if net >= b * length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the net area must be smaller than the outline of the foundation.",
            hint="net_area is the area of the cap without the piles, in m².",
        )
    p = PIERCE[v["tip_soil"]] * (v["load"] - count * v["pile_capacity"]) / net
    if p <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piles carry the whole load.",
            hint="The method is for few piles, which are used up to their characteristic capacity. For ordinary groups see C-6701.",
        )
    wide = math.sqrt(net * b / length)
    long = net / wide
    size = v["pile_size"]
    square = v["pile_shape"] == "square"
    d = 1.27 * size if square else size
    gap = (0.886 if square else 1.0) * math.sqrt(b * length / count) / size
    part = by_layers(lambda z: 4.0 * p * corner(wide / 2.0, long / 2.0, z), v["layers"], wide, 1.0)
    pull = 280.0 * v["side_resistance"] / v["shaft_modulus"] * d / gap**2
    total = v["experience_factor"] * (part["settlement"] + pull)
    low = 4.0 * p * corner(wide / 2.0, long / 2.0, part["depth"])
    result = {
        "settlement": total,
        "cap_settlement": part["settlement"],
        "pile_settlement": pull,
        "cap_pressure": p,
        "spacing_ratio": gap,
        "equivalent_width": wide,
        "equivalent_length": long,
        "depth": part["depth"],
        "stress_at_depth": low,
    }
    over = v["overburden_at_depth"]
    if over is not None:
        result["stress_share"] = 100.0 * low / over
        if low > 0.1 * over * (1.0 + 1e-9):
            ctx.warn(
                "depth_too_small",
                f"At the lowest layer the added stress is still {100 * low / over:.3g} % of the overburden. The standard asks for 10 % or less: add deeper layers.",
            )
    if gap < 5.0 * (1.0 - 1e-9):
        ctx.warn("close_piles", f"The spacing is {gap:.3g} pile diameters. The method is meant for more than 5 to 6.")
    limit = v["allowed_settlement"]
    if limit is not None:
        result["utilization"] = 100.0 * total / limit
        if total > limit * (1.0 + 1e-9):
            ctx.warn("too_much_settlement", f"The settlement of {total:.4g} mm is above {limit:.4g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Few piles that reduce the settlement of a raft on soft soil (JGJ 94)",
        version="1.0.0",
        summary="Settlement in the middle of a cap or raft that rests on soft soil with few, widely spaced piles, from the pressure below the cap and from the pull of the piles on the soil, to JGJ 94-2008, 5.6.2.",
        keywords=(
            "少量桩减少沉降",
            "软土上打少量桩",
            "few piles stop a building sinking",
            "settlement reducing piles",
            "settlement-reducing piles",
            "piled raft",
            "soft soil",
            "sparse piles",
            "composite pile foundation",
            "raft settlement",
            "cap pressure",
            "减沉复合疏桩基础",
            "疏桩基础",
            "减沉桩",
            "软土地基",
            "承台底附加压力",
            "桩土相互作用沉降",
            "中点沉降",
            "JGJ 94",
        ),
        inputs=(
            positive(
                "load",
                "Quasi-permanent added load at the underside of the cap, less the weight of the dug soil.",
                "kN",
                "F",
            ),
            positive("plan_width", "Width of the outline of the foundation.", "m", "B"),
            positive("plan_length", "Length of the outline of the foundation.", "m", "L"),
            positive("net_area", "Total area of the caps on the soil, without the piles.", "m**2", "A_c"),
            Param("pile_count", "Number of piles.", unit="1", symbol="n", whole=True, hard_min=1.0),
            positive("pile_capacity", "Characteristic capacity of one pile.", "kN", "R_a"),
            Param("pile_shape", "Shape of the pile.", kind="choice", choices=("round", "square")),
            positive("pile_size", "Diameter or side of the pile.", "m", "b_p"),
            Param("tip_soil", "Soil at the tips.", kind="choice", choices=("sand", "silt", "clay")),
            positive("side_resistance", "Mean ultimate side resistance along the pile.", "kPa", "q_su"),
            positive("shaft_modulus", "Mean compression modulus of the soil along the pile.", "MPa", "E_s"),
            LAYERS,
            positive(
                "experience_factor",
                "Factor from local experience.",
                "1",
                "ψ",
                default=1.0,
                default_reason="JGJ 94-2008, 5.6.2, without local experience",
            ),
            positive(
                "overburden_at_depth",
                "Pressure from the weight of the soil at the bottom of the last layer, to check the depth.",
                "kPa",
                "σ_c",
                False,
            ),
            positive("allowed_settlement", "Allowed settlement, for a check.", "mm", "s_a", False),
        ),
        outputs=(
            Output("settlement", "Settlement in the middle.", "mm", "s"),
            Output("utilization", "Settlement over the allowed one.", "percent", "η"),
            Output("cap_settlement", "Part from the pressure below the cap.", "mm", "s_s"),
            Output("pile_settlement", "Part from the pull of the piles on the soil.", "mm", "s_sp"),
            Output("cap_pressure", "Added pressure below the cap.", "kPa", "p_0"),
            Output("spacing_ratio", "Equivalent spacing over the pile size.", "1", "r_a"),
            Output("equivalent_width", "Width of the equal full rectangle.", "m", "B_c"),
            Output("equivalent_length", "Length of the equal full rectangle.", "m", "L_c"),
            Output("depth", "Depth of the layers below the cap.", "m", "z_n"),
            Output("stress_at_depth", "Added stress at that depth.", "kPa", "σ_z"),
            Output("stress_share", "This stress over the overburden.", "percent", "ρ_σ"),
        ),
        formulas=(
            "p_0 = η_p·(F − n·R_a)/A_c, η_p = 1.0 sand, 1.15 silt, 1.30 clay",
            "B_c = √(A_c·B/L), L_c = A_c/B_c",
            "s_s = Σ(A_i/E_si), A_i: area of the added stress below the middle in layer i",
            "round: d = b_p, r_a = √(B·L/n)/b_p; square: d = 1.27·b_p, r_a = 0.886·√(B·L/n)/b_p",
            "s_sp = 280·(q_su/E_s)·d/r_a² (q_su in kPa, E_s in MPa, d in m, s_sp in mm)",
            "s = ψ·(s_s + s_sp)",
        ),
        assumptions=(
            "The piles are used up to their characteristic capacity and the soil below the cap takes the rest of the load.",
            "The added stress follows the elastic half space (Boussinesq) below an even pressure on the equal rectangle.",
        ),
        limitations=(
            SCOPE,
            "The standard prints B_c = B·√A_c/L. This gives the right width only for a square plan, so the calculation uses √(A_c·B/L), which keeps area and side ratio.",
            "Strip caps below walls are turned into one rectangle of the same area, as the standard advises.",
            "The number of piles for a first design comes from 5.6.1 of the standard; it is not worked out here.",
            "Neighbouring foundations add to the settlement; they are not included.",
        ),
        sources=(jgj94("5.6.2 and 5.5.10, with the explanation", "Settlement of a foundation with few piles."),),
        related=(
            "mechanical/C-6701",
            "mechanical/C-6003",
            "mechanical/C-3002",
        ),
        formula=_formula,
    )
)
