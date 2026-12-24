"""mechanical/A-9603 — aluminium railings (GB 50429-2007 and statics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import YOUNG, bad, choice, load, passes, positive
from ._gb50429 import GB_NOTE, gb50429
from ._sheet_shell import mechanics

CALC_ID = "mechanical/A-9603"


def _formula(v, ctx):
    strength, spacing, height = v["design_strength"], v["post_spacing"], v["rail_height"]
    push, press = v["horizontal_load"], v["vertical_load"]
    share = 1.0 / 8.0 if v["rail_continuity"] == "single_span" else 1.0 / 10.0
    out = {"post_force": push * spacing / 1.0e3, "post_moment": push * spacing * height / 1.0e6}
    weak = v["haz_factor"] if v["post_base"] == "welded" else 1.0
    if weak is None:
        raise bad(
            "A welded post base needs haz_factor.", "Enter the factor of the heat-affected zone, table 3.3.1 (A-1201)."
        )
    out["post_stress"] = out["post_moment"] * 1.0e6 / (v["post_shape_factor"] * v["post_modulus"])
    out["post_utilization"] = out["post_stress"] / (weak * strength)
    across = push * spacing**2 * share / v["rail_modulus_h"]
    down = press * spacing**2 * share / (v["rail_modulus_v"] or v["rail_modulus_h"])
    out["rail_stress"] = across + down if v["loads"] == "together" else max(across, down)
    out["rail_utilization"] = out["rail_stress"] / strength
    uses = [out["post_utilization"], out["rail_utilization"]]
    if v["post_inertia"] is not None:
        out["post_deflection"] = push / v["load_factor"] * spacing * height**3 / (3.0 * YOUNG * v["post_inertia"])
        if v["deflection_limit"] is not None:
            uses.append(out["post_deflection"] / v["deflection_limit"])
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The railing")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium railing posts and handrail (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of the posts and the handrail of an aluminium railing under line loads at the top, "
            "with a welded or clamped post base, and the movement at the top."
        ),
        keywords=(
            "aluminium railing post design",
            "aluminum handrail bending line load",
            "balustrade post base welded",
            "铝合金栏杆 立柱 扶手 计算",
            "铝栏杆 抗弯 挠度",
            "铝合金护栏",
        ),
        inputs=(
            positive(
                "horizontal_load",
                "Design horizontal line load on the handrail (L-1213, times its load factor).",
                "kN/m",
                "q_h",
            ),
            load(
                "vertical_load",
                "Design vertical line load on the handrail.",
                "kN/m",
                "q_v",
                default=0.0,
                default_reason="Not checked.",
            ),
            choice(
                "loads",
                "Loads act one at a time or together on the handrail.",
                "separate",
                "together",
                default="separate",
                default_reason="GB 55001-2021 4.2.14 applies them one at a time (L-1213).",
            ),
            positive("post_spacing", "Distance between posts.", "mm", "a"),
            positive("rail_height", "Height of the handrail above the section checked at the post base.", "mm", "h"),
            positive("design_strength", "Design strength of the alloy for bending.", "MPa", "f"),
            positive(
                "post_modulus", "Section modulus of a post against the horizontal load, net of holes.", "mm**3", "W_p"
            ),
            Param(
                "post_shape_factor",
                "Shape factor of table 6.1.1 (A-3001).",
                unit="1",
                symbol="γ_x",
                hard_min=1.0,
                hard_max=1.1,
                default=1.0,
                default_reason="Safe value for every section.",
            ),
            choice("post_base", "Fixing of the post.", "clamped", "welded"),
            positive(
                "haz_factor",
                "Welded base: strength factor of the heat-affected zone (A-1201).",
                "1",
                "ρ_haz",
                hard_max=1.0,
                required=False,
            ),
            positive("rail_modulus_h", "Section modulus of the handrail against the horizontal load.", "mm**3", "W_h"),
            positive(
                "rail_modulus_v",
                (
                    "Section modulus of the handrail against the vertical load. Without it the other one is used, "
                    "as for a round tube."
                ),
                "mm**3",
                "W_v",
                required=False,
            ),
            choice(
                "rail_continuity",
                "Handrail over one bay, or over three or more bays without a joint.",
                "single_span",
                "continuous",
                default="single_span",
                default_reason="Safe value.",
            ),
            positive(
                "post_inertia",
                "Second moment of area of a post, for the movement at the top.",
                "mm**4",
                "I_p",
                required=False,
            ),
            Param(
                "load_factor",
                "Load factor contained in the loads, taken out for the movement.",
                unit="1",
                symbol="γ_Q",
                hard_min=1.0,
                hard_max=2.0,
                default=1.0,
                default_reason="Movement under the full design load, which is on the safe side.",
            ),
            positive("deflection_limit", "Largest movement allowed at the top.", "mm", "δ_lim", required=False),
        ),
        outputs=(
            Output("utilization", "Largest of the checks; at most 1.", "1", "U"),
            Output("post_moment", "Moment at the base of a post, for its anchors.", "kN*m", "M_p"),
            Output("post_force", "Horizontal force at the base of a post, for its anchors.", "kN", "V_p"),
            Output("post_stress", "Stress in the post.", "MPa", "σ_p"),
            Output("post_utilization", "Post: stress over strength.", "1", "U_p"),
            Output("rail_stress", "Stress in the handrail.", "MPa", "σ_r"),
            Output("rail_utilization", "Handrail: stress over strength.", "1", "U_r"),
            Output("post_deflection", "Movement at the top of a post.", "mm", "δ_p"),
        ),
        formulas=(
            "M_p = q_h·a·h, V_p = q_h·a",
            "σ_p = M_p/(γ_x·W_p) ≤ ρ_haz·f, ρ_haz = 1 for a clamped base",
            "σ_r = q·a²/(8·W); three or more bays: q·a²/(10·W)",
            "σ_r = larger of both directions, or their sum if the loads act together",
            "δ_p = (q_h/γ_Q)·a·h³/(3·E·I_p)",
        ),
        assumptions=(
            "Each post carries the load of one full bay as a cantilever.",
            "The welded zone at the base covers the whole section of the post.",
            "E = 70000 MPa.",
        ),
        limitations=(
            GB_NOTE,
            ("Single loads, soft body impact, infill, joints of the handrail and anchors are not checked."),
            "Local buckling of thin walls is not included: see mechanical/A-3001 and A-1601.",
            "The code leaves the movement at the top to the project.",
        ),
        sources=(
            gb50429("6.1.1, 3.3 and table 4.3.7", "Bending strength of members and heat-affected zone."),
            mechanics(
                "Railing post as a cantilever",
                (
                    "Post as a cantilever and handrail as a beam under even load; 1/10 is the largest moment of "
                    "three equal spans."
                ),
            ),
        ),
        related=(
            "mechanical/A-3001",
            "mechanical/A-1201",
            "mechanical/A-6007",
        ),
        formula=_formula,
    )
)
