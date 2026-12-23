"""mechanical/A-3202 — sideways buckling of single web beams (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, MODULUS, STRUCTURE, TEMPER, WELDED_YIELD, aa1967, allowable, compare
from ._en1999 import bad, choice, load, need, positive

CALC_ID = "mechanical/A-3202"
CASES = {"uniform": 1.00, "center_load": 1.16, "cantilever_end_load": 1.13, "cantilever_uniform_load": 1.43}


def _formula(v, ctx):
    length, ry = v["length"], v["radius_gyration"]
    if v["load_case"] is not None:
        inertia, depth = need(v, "weak_inertia", "The exact radius"), need(v, "depth", "The exact radius")
        modulus, torsion = (
            need(v, "compression_modulus", "The exact radius"),
            need(v, "torsion_constant", "The exact radius"),
        )
        if v["load_case"] == "end_moments":
            ratio = need(v, "moment_ratio", "The load case end_moments")
            points = ((-1.0, 1.60), (-0.5, 1.53), (0.0, 1.33), (0.5, 1.14), (1.0, 1.00))
            for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
                if x0 <= ratio <= x1:
                    kb = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
        else:
            kb = CASES[v["load_case"]]
        twist = 0.152 * torsion / inertia * (length / depth) ** 2
        if v["load_position"] == "neutral_axis":
            inner = sqrt(1.0 + twist)
        else:
            inner = (0.5 if v["load_position"] == "bottom_flange" else -0.5) + sqrt(1.25 + twist)
        ry = kb / 1.7 * sqrt(inertia * depth / modulus * inner)
    elif ry is None:
        raise bad("A radius of gyration is missing.", "Enter radius_gyration, or load_case with the section values.")
    slender = length / ry
    stress, s1, s2 = allowable("11", slender, v, welded=v["welded_yield"])
    out = {"allowable_stress": stress, "used_radius": ry, "slenderness": slender, "limit_second": s2}
    if v["load_case"] is not None:
        out["moment_factor"] = kb
    if s1 is not None:
        out["limit_first"] = s1
    if v["compression_modulus"] is not None:
        out["allowable_moment"] = stress * v["compression_modulus"] / 1.0e6
        if v["moment"] is not None:
            compare(ctx, out, v["moment"], out["allowable_moment"], "moment")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sideways buckling stress of aluminium I-beams (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive bending stress of aluminium beams with one web that can buckle sideways, "
            "with the simple or the effective radius of gyration, by the 1967 US specification."
        ),
        keywords=(
            "aluminum beam lateral buckling allowable stress",
            "effective ry aluminum beam",
            "Lb/ry aluminum I beam 1967",
            "铝合金 美标 单腹板梁 侧扭 许用应力",
            "铝合金 有效 ry kb 系数 美标",
        ),
        inputs=(
            positive(
                "length",
                (
                    "Length between side supports of the compression flange; for a cantilever its length if the end "
                    "is free."
                ),
                "mm",
                "L_b",
            ),
            positive(
                "radius_gyration",
                (
                    "Radius of gyration about the axis along the web. For uneven flanges take both like the "
                    "compression flange."
                ),
                "mm",
                "r_y",
                required=False,
            ),
            choice(
                "load_case",
                (
                    "For the effective radius: loading between the side supports. uniform covers even moment, even "
                    "load and two equal loads. Without it radius_gyration is used."
                ),
                "uniform",
                "center_load",
                "end_moments",
                "cantilever_end_load",
                "cantilever_uniform_load",
                required=False,
            ),
            Param(
                "moment_ratio",
                ("For end_moments: smaller over larger end moment, negative for a moment that changes sign."),
                unit="1",
                symbol="M_1/M_2",
                hard_min=-1.0,
                hard_max=1.0,
                required=False,
            ),
            choice(
                "load_position",
                "Where the loads act. Loads on a flange must be free to move sideways with it.",
                "neutral_axis",
                "top_flange",
                "bottom_flange",
                default="neutral_axis",
                default_reason="End moments, or loads at the middle of the web.",
            ),
            positive(
                "weak_inertia", "Second moment of area about the axis along the web.", "mm**4", "I_y", required=False
            ),
            positive("compression_modulus", "Section modulus of the compression side.", "mm**3", "S_c", required=False),
            positive("torsion_constant", "Torsion constant.", "mm**4", "J", required=False),
            positive("depth", "Depth of the beam.", "mm", "d", required=False),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            WELDED_YIELD,
            load("moment", "Bending moment, with compression_modulus.", "kN*m", "M", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_moment", "Allowable moment.", "kN*m", "M_a"),
            Output("utilization", "Moment over allowable moment; at most 1.", "1", "U"),
            Output("used_radius", "Radius of gyration that was used.", "mm", "r_ye"),
            Output("moment_factor", "Coefficient for the loading.", "1", "k_b"),
            Output("slenderness", "Slenderness ratio.", "1", "L_b/r_ye"),
            Output(
                "limit_first",
                (
                    "Slenderness limit S_1. Up to it the allowable stress is constant. No value if the last formula "
                    "follows directly."
                ),
                "1",
                "S_1",
            ),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
        ),
        formulas=(
            "L_b/r_y ≤ S_1: F = F_cy/n_y",
            "S_1 < L_b/r_y < S_2: F = (B_c − D_c·L_b/(1.2·r_y))/n_y",
            "L_b/r_y ≥ S_2 = 1.2·C_c: F = π²·E/(n_y·(L_b/(1.2·r_y))²)",
            "axis: r_ye = (k_b/1.7)·√((I_y·d/S_c)·√(1 + 0.152·(J/I_y)·(L_b/d)²))",
            "flange: r_ye = (k_b/1.7)·√((I_y·d/S_c)·(±0.5 + √(1.25 + 0.152·(J/I_y)·(L_b/d)²)))",
            "M_a = F·S_c",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The beam is held upright at its supports.",
            "Between the listed moment ratios k_b is read on a straight line.",
        ),
        limitations=(
            AA_NOTE,
            "Flange and web need their local checks (A-3204).",
            "The plus sign is for loads on the bottom flange, the minus sign for the top flange.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.11 and 4.9", "Compression in single web beams."),),
        related=(
            "mechanical/A-3203",
            "mechanical/A-3204",
            "mechanical/A-3210",
            "mechanical/A-3104",
        ),
        formula=_formula,
    )
)
