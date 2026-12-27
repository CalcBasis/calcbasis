"""mechanical/Z-9102 — stand of a belt conveyor: posts under load and side wind."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STAND, STRUCTURE_LOADS, G, scope_error

CALC_ID = "mechanical/Z-9102"


def _formula(v, ctx):
    down = v["vertical_load"] + v["stand_mass"] * G / 1000.0
    tip = v["wind_force"] * v["wind_height"] / v["post_distance"]
    if v["wind_height"] < v["post_height"] * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the wind force acts below the top of the posts.", hint="Check heights."
        )
    swaying = v["frame"] == "swaying"
    if swaying:
        tip = v["wind_force"] * (v["wind_height"] - v["post_height"]) / v["post_distance"]
    lee, luv = down / 2.0 + tip, down / 2.0 - tip
    length = v["post_height"] * (2.0 if swaying else 1.0)
    euler = math.pi**2 * v["modulus"] * v["moment_of_inertia"] / 100.0 / length**2
    out = {
        "post_load": lee,
        "least_post_load": luv,
        "buckling_length": length,
        "slenderness": 100.0 * length / math.sqrt(v["moment_of_inertia"] / v["area"]),
        "euler_load": euler,
        "buckling_safety": euler / lee,
    }
    stress = 10.0 * lee / v["area"]
    if swaying:
        if down / 2.0 >= euler:
            raise scope_error(CALC_ID, "the posts buckle sideways under the vertical load alone.", "Brace the stand.")
        out["sway_factor"] = 1.0 / (1.0 - down / 2.0 / euler)
        out["post_moment"] = v["wind_force"] * v["post_height"] / 2.0 * out["sway_factor"]
        stress += 1000.0 * out["post_moment"] / v["section_modulus"]
    else:
        out["brace_force"] = v["wind_force"] * math.hypot(v["post_distance"], v["post_height"]) / v["post_distance"]
    out["stress"] = stress
    out["utilization"] = stress * v["safety"] / v["yield_strength"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overstressed", "The stress is above the yield strength divided by the safety.")
    if out["buckling_safety"] < 1.5 * v["safety"]:
        ctx.warn("slender_posts", "The buckling load is close: check the posts as columns after a steel code.")
    if luv < 0.0:
        ctx.warn("post_lifts", "The wind lifts one post: its anchor bolts must hold it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stand of a belt conveyor: posts under load and side wind",
        version="1.0.1",
        summary="Load of both posts of a conveyor stand from the vertical load and side wind, lifting of the windward post, the bending of unbraced posts with the effect of sway, stress, buckling load and the force in a brace.",
        keywords=(
            "conveyor stand",
            "support leg",
            "trestle",
            "post buckling",
            "side wind",
            "brace",
            "支腿",
            "中间架支腿",
            "支架稳定",
            "侧风",
            "斜撑",
            "压杆",
        ),
        inputs=(
            Param(
                "vertical_load",
                "Vertical load on the stand from both stringers.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stand_mass",
                "Mass of the stand with cables.",
                unit="kg",
                symbol="m_S",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "wind_force",
                "Wind force on belt, load and stringers for one stand.",
                unit="kN",
                symbol="W",
                hard_min=0.0,
            ),
            Param(
                "wind_height",
                "Height of the wind force above the feet.",
                unit="m",
                symbol="h_W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("post_height", "Height of the posts.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "post_distance",
                "Distance of the feet across the belt.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "frame",
                "Braced with a diagonal, or posts fixed at the feet that sway.",
                kind="choice",
                choices=("braced", "swaying"),
            ),
            Param("area", "Section area of one post.", unit="cm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment_of_inertia",
                "Second moment of area of one post for bending across the belt.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "Section modulus of one post.",
                unit="cm**3",
                symbol="W_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "safety",
                "Safety against yielding and buckling.",
                symbol="S",
                required=False,
                default=1.5,
                default_reason="usual for main and wind loads together",
                hard_min=1.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("post_load", "Load of the leeward post.", "kN", "N_1"),
            Output("least_post_load", "Load of the windward post, negative if it pulls on its anchors.", "kN", "N_2"),
            Output("buckling_length", "Buckling length.", "m", "L_k"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("euler_load", "Elastic buckling load of one post.", "kN", "N_E"),
            Output("sway_factor", "Growth of the bending by the vertical load.", "1", "k_s"),
            Output("post_moment", "Bending moment at the foot of a post.", "kN*m", "M"),
            Output("stress", "Largest stress.", "MPa", "σ"),
            Output("buckling_safety", "Elastic buckling load over the load of the post.", "1", "S_k"),
            Output("brace_force", "Force in the diagonal.", "kN", "D"),
            Output("utilization", "Stress over yield strength divided by the safety.", "1", "u"),
        ),
        formulas=(
            "N_1,2 = (V + g·m_S/1000)/2 ± W·h_W/b if braced, ± W·(h_W − h)/b if swaying",
            "L_k = h if braced, 2·h if swaying; N_E = 10·π²·E·I/(1000·L_k²)",
            "M = W·h/2·k_s (swaying: the feet hold the rest of the wind moment), k_s = 1/(1 − (N_1 + N_2)/(2·N_E))",
            "σ = 10·N_1/A + 1000·M/W_y, D = W·√(b² + h²)/b",
        ),
        assumptions=(
            "Both stringers carry the same share. The posts stand upright.",
            "Braced posts are hinged at both ends. Swaying posts are fixed at their feet and free to turn at the top.",
        ),
        limitations=(
            "This is an elastic check. The proof of the posts as columns with their real shape follows a steel code.",
            "Belt pull at curves and forces along the belt are not covered: see mechanical/Z-9104.",
        ),
        sources=(
            STAND,
            STRUCTURE_LOADS,
        ),
        related=(
            "mechanical/Z-9101",
            "mechanical/Z-9103",
            "mechanical/Z-9104",
            "mechanical/Z-9106",
        ),
        formula=_formula,
    )
)
