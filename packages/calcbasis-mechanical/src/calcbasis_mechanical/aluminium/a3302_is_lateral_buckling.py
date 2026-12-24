"""mechanical/A-3302 — lateral buckling of beams (IS 8147:1976)."""

from __future__ import annotations

from dataclasses import replace
from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, outside, positive
from ._is8147 import BENDING, IS_NOTE, PROOF_C, PROOF_T, STRESS, ULT, buckling, is8147, no_buckling

CALC_ID = "mechanical/A-3302"
RESTRAINT = {
    ("beam", "full"): 0.7,
    ("beam", "twist_only"): 1.0,
    ("beam", "continuity"): 1.2,
    ("cantilever", "full"): 1.0,
    ("cantilever", "twist_only"): 1.2,
    ("cantilever", "continuity"): 2.5,
}
SHAPES = {
    "central_load": 0.74,
    "uniform_load": 0.89,
    "quarter_loads": 0.96,
    "tip_load": 0.78,
    "cantilever_uniform": 0.49,
}
LEVELS = {  # beams, cantilevers
    "i_section": (0.9, 0.3),
    "solid_rectangle": (1.5, 0.5),
    "hollow_rectangle": (2.1, 0.7),
    "other": (2.7, 0.9),
    "one_axis": (2.7, 0.9),
}


def _formula(v, ctx):
    kind = v["member"]
    restraint = RESTRAINT[kind, v["restraint"]]
    loading = v["loading"]
    if loading == "end_moments":
        ratio = need(v, "moment_ratio", "A part between supports with end moments")
        shape = max(0.6 + 0.4 * ratio, 0.4)
    else:
        shape = SHAPES[loading]
    if (loading in ("tip_load", "cantilever_uniform")) != (kind == "cantilever"):
        raise bad("The loading does not fit the member.", "Use tip_load or cantilever_uniform for a cantilever only.")
    section = v["section"]
    ix, iy, j = v["inertia_major"], v["inertia_minor"], v["torsion_constant"]
    reach, extra = v["length"], 0.0
    if loading != "end_moments":
        factor, end = LEVELS[section]
        if kind == "cantilever":
            factor = end
        if section == "i_section":
            factor *= need(v, "flange_width", "An I-section") / need(v, "flange_thickness", "An I-section")
        elif section in ("other", "one_axis"):
            factor *= sqrt(iy / j)
        extra = factor * v["load_height"]
    if section == "one_axis":
        if kind == "cantilever":
            raise outside(
                CALC_ID, "the code has no rule for cantilevers with one axis of symmetry.", "Use exact theory."
            )
        extra += 5.0 * v["shear_centre_offset"] * sqrt(iy / j)
    effective = restraint * shape * (reach + extra)
    if effective <= 0.0:
        raise outside(
            CALC_ID, "the load acts so low that the formula gives no buckling length.", "Set load_height to 0."
        )
    out = {"restraint_factor": restraint, "moment_factor": shape, "effective_length": effective}
    if ix <= iy * (1.0 + EPS):
        ctx.warn("no_buckling", "The beam bends about its weaker axis, so it does not buckle sideways.")
        slenderness = 0.0
    else:
        slenderness = 2.3 * (ix * (ix - iy) / (j * iy)) ** 0.25 * sqrt(effective / v["edge_distance"])
        if v["warping_constant"] is not None:
            if loading != "end_moments" or section == "one_axis":
                raise bad(
                    "Warping counts only with side support at the loads and two axes of symmetry.",
                    "Leave out warping_constant.",
                )
            out["warping_factor"] = (1.0 + 26.0 * v["warping_constant"] / (v["length"] ** 2 * j)) ** -0.25
            slenderness *= out["warping_factor"]
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"], BENDING)
    out |= {"slenderness": slenderness, "allowable_stress": stress, "buckling_limit": limit}
    if v["stress"] is not None:
        use = v["stress"] / stress
        if v["stress_minor"] is not None:
            tension = no_buckling(v["proof_tension"] or v["proof_compression"], v["ultimate_strength"], BENDING)
            use += v["stress_minor"] / tension
        out["utilization"] = use
        if use > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The beam does not pass the check for lateral buckling.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral buckling of aluminium beams (IS 8147)",
        version="1.0.0",
        summary=(
            "Effective length, slenderness and permissible bending stress of aluminium beams and "
            "cantilevers that can buckle sideways, also with bending about both axes, by IS 8147."
        ),
        keywords=(
            "IS 8147 lateral buckling aluminium beam",
            "aluminium beam effective length compression flange k1 k2",
            "aluminium cantilever sideways buckling permissible stress",
            "铝合金 印标 梁 侧向屈曲",
            "铝合金 IS 8147 悬臂梁 侧扭",
        ),
        inputs=(
            choice(
                "member",
                "beam (also a part of a beam between side supports) or cantilever with a free end.",
                "beam",
                "cantilever",
            ),
            choice(
                "section",
                (
                    "i_section, solid_rectangle, hollow_rectangle, other (two axes of symmetry), one_axis "
                    "(symmetric about the minor axis only, such as a tee)."
                ),
                "i_section",
                "solid_rectangle",
                "hollow_rectangle",
                "other",
                "one_axis",
            ),
            positive("length", "Distance between points of side support, or length of the cantilever.", "mm", "L"),
            choice(
                "restraint",
                (
                    "Restraint at the side supports: full (against twisting and turning in plan), twist_only "
                    "(against twisting; in plan only by continuity), continuity (both only by continuity)."
                ),
                "full",
                "twist_only",
                "continuity",
            ),
            choice(
                "loading",
                (
                    "end_moments if the loads are at points with side support. Otherwise central_load, "
                    "uniform_load, quarter_loads (two loads at the quarter points), tip_load or cantilever_uniform."
                ),
                "end_moments",
                "central_load",
                "uniform_load",
                "quarter_loads",
                "tip_load",
                "cantilever_uniform",
            ),
            Param(
                "moment_ratio",
                "Smaller over larger end moment, positive if both bend the part the same way.",
                unit="1",
                symbol="M_1/M_2",
                hard_min=-1.0,
                hard_max=1.0,
                required=False,
            ),
            positive("inertia_major", "Second moment of area about the major axis.", "mm**4", "I_x"),
            positive("inertia_minor", "Second moment of area about the minor axis.", "mm**4", "I_y"),
            positive("torsion_constant", "Torsion factor.", "mm**4", "J"),
            positive("edge_distance", "Distance from the neutral axis to the compression edge.", "mm", "y"),
            positive("flange_width", "Width of the flange of an I-section.", "mm", "b", required=False),
            positive("flange_thickness", "Thickness of this flange.", "mm", "t_2", required=False),
            Param(
                "load_height",
                ("Height of the load above the shear centre (below: negative), without side support at the loads."),
                unit="mm",
                symbol="y_l",
                default=0.0,
                default_reason="Load at the level of the shear centre.",
            ),
            Param(
                "shear_centre_offset",
                (
                    "Distance from the centroid to the shear centre for one_axis: positive if the shear centre lies "
                    "on the tension side."
                ),
                unit="mm",
                symbol="g",
                default=0.0,
                default_reason="Zero for two axes of symmetry.",
            ),
            positive(
                "warping_constant",
                "Warping factor, for the reserve of wide sections with side support at the loads.",
                "mm**6",
                "H",
                required=False,
            ),
            PROOF_C,
            ULT,
            STRESS,
            load("stress_minor", "Stress from bending about the minor axis.", "MPa", "f_y", required=False),
            replace(PROOF_T, required=False),
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Slenderness for lateral buckling.", "1", "λ_lat"),
            Output("effective_length", "Effective length of the compression flange.", "mm", "l_f"),
            Output("restraint_factor", "Factor for the restraint.", "1", "k_1"),
            Output("moment_factor", "Factor for the shape of the moment diagram.", "1", "k_2"),
            Output("warping_factor", "Factor for warping resistance.", "1", "k_w"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("utilization", "Check with both bending stresses; at most 1.", "1", "U"),
        ),
        formulas=(
            "λ_lat = 2.3·(I_x·(I_x − I_y)/(J·I_y))^(1/4)·√(l_f/y)·k_w",
            "l_f = k_1·k_2·(L + k_3·y_l), side support at the loads: l_f = k_1·k_2·L",
            "beam: k_1 = 0.7, 1.0, 1.2; cantilever: k_1 = 1.0, 1.2, 2.5",
            "end moments: k_2 = max(0.6 + 0.4·M_1/M_2, 0.4)",
            ("k_2 = 0.74 central, 0.89 uniform, 0.96 quarter points, 0.78 tip, 0.49 cantilever uniform"),
            "I: k_3 = 0.9·b/t_2; solid 1.5; hollow 2.1; other 2.7·√(I_y/J); cantilever: one third",
            "one axis: add 5·g·√(I_y/J) to L",
            "k_w = (1 + 26·H/(L²·J))^(−1/4)",
            "λ ≤ 8: p = 0.44·f_2c + 0.14·f_u",
            "8 < λ < λ_s: straight line to p_s = 0.44·f_2c − 0.02·f_u − 15 at λ_s",
            "λ ≥ λ_s: p = 3.4·10⁵/λ²",
            "U = f/p + f_y/(0.44·f_2t + 0.14·f_u)",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            (
                "The code also has curves for I-sections, channels and rectangles; the general formula is used "
                "here for all."
            ),
            "Local buckling of the compression flange must be checked too (A-1611).",
            "Channels: the load must pass through the shear centre.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.3.4 and appendix K", "Lateral buckling of beams."),),
        related=(
            "mechanical/A-3301",
            "mechanical/A-3101",
            "mechanical/A-1611",
            "mechanical/A-4301",
        ),
        formula=_formula,
    )
)
