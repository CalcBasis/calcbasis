"""mechanical/A-9604 — leaning ladders (mechanics)."""

from __future__ import annotations

from math import cos, pi, sin

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, load, passes, positive

CALC_ID = "mechanical/A-9604"


def _formula(v, ctx):
    length, angle = v["length"], v["angle"] * pi / 180.0
    place = v["load_position"] if v["load_position"] is not None else length / 2.0
    if place > length * (1.0 + EPS):
        raise bad("The load is above the upper support.", "load_position runs along the ladder from its foot.")
    lean, rise = cos(angle), sin(angle)
    point, own = v["load"] * v["load_factor"] * lean, v["weight"] * v["load_factor"] * lean / length
    foot = point * (1.0 - place / length) + own * length / 2.0
    spot = place
    if own > 0.0:
        if foot < own * place:
            spot = foot / own
        elif foot - point > own * place:
            spot = (foot - point) / own
    moment = foot * spot - own * spot**2 / 2.0 - point * max(0.0, spot - place)
    down = v["load"] + v["weight"]
    if down <= 0.0:
        raise bad("load and weight are both zero.", "Give the load on the ladder or its weight.")
    push = (v["load"] * place + v["weight"] * length / 2.0) * lean / (length * rise)
    worst = (v["load"] + v["weight"] / 2.0) * lean / rise
    share, near = v["rail_share"], min(place, length - place)
    rail = v["youngs_modulus"] * v["rail_inertia"]
    sag = (
        share
        * (
            v["load"] * lean * near * (3.0 * length**2 - 4.0 * near**2) / 48.0
            + 5.0 * v["weight"] * lean * length**3 / 384.0
        )
        / rail
    )
    stress = share * moment / v["rail_modulus"]
    out = {
        "rail_moment": share * moment / 1.0e6,
        "rail_stress": stress,
        "deflection": sag,
        "wall_push": push,
        "foot_force": down,
        "friction_needed": push / down,
        "friction_at_top": worst / down,
    }
    uses = [stress / v["design_strength"]]
    if v["friction"] is not None:
        uses.append(worst / down / v["friction"])
        if uses[-1] > 1.0 + EPS:
            ctx.warn(
                "foot_slides",
                "The foot can slide before the user reaches the top. Set the ladder steeper or hold its foot.",
            )
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The ladder")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaning aluminium ladder: rails and grip of the foot",
        version="1.0.1",
        summary=(
            "Bending stress and deflection of the side rails of an aluminium ladder that leans on a wall, "
            "and the friction its foot needs so that it does not slide."
        ),
        keywords=(
            "aluminium ladder side rail bending",
            "leaning ladder friction foot slide",
            "portable aluminum ladder load deflection",
            "铝合金梯子 梯梁 受弯",
            "铝梯 斜靠 防滑 摩擦系数",
        ),
        inputs=(
            positive("length", "Length along the ladder from its foot to the upper support.", "mm", "L"),
            positive("angle", "Angle between ladder and ground.", "deg", "α", hard_min=30.0, hard_max=89.0),
            load("load", "Weight of the user with tools.", "N", "P"),
            load("weight", "Weight of the ladder.", "N", "G", default=0.0, default_reason="Small against the user."),
            positive(
                "load_position",
                (
                    "Distance along the ladder from its foot to the user. Without a value: half way, which gives "
                    "the largest moment."
                ),
                "mm",
                "x",
                required=False,
            ),
            positive("rail_modulus", "Section modulus of one side rail.", "mm**3", "W"),
            positive("rail_inertia", "Second moment of area of one side rail.", "mm**4", "I"),
            positive(
                "design_strength",
                "Design strength of the rail, or the allowed stress if load_factor is 1.",
                "MPa",
                "f_d",
            ),
            positive(
                "rail_share",
                "Part of the load that one rail takes.",
                "1",
                "κ",
                hard_min=0.5,
                hard_min_exclusive=False,
                hard_max=1.0,
                default=0.5,
                default_reason="The user stands in the middle between the rails.",
            ),
            positive(
                "load_factor",
                "Factor on the loads for the stress.",
                "1",
                "γ",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=5.0,
                default=1.0,
                default_reason="Stress under the real loads.",
            ),
            positive(
                "friction",
                "Friction coefficient between foot and ground, to check sliding.",
                "1",
                "μ",
                hard_max=2.0,
                required=False,
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("rail_moment", "Largest moment in one rail.", "kN*m", "M"),
            Output("rail_stress", "Bending stress in one rail.", "MPa", "σ"),
            Output("deflection", "Deflection at the middle, across the ladder.", "mm", "w"),
            Output("wall_push", "Force on the wall.", "N", "H_w"),
            Output("foot_force", "Upright force on the ground.", "N", "V_f"),
            Output("friction_needed", "Friction coefficient needed with the user at x.", "1", "μ_x"),
            Output("friction_at_top", "Friction coefficient needed with the user at the top.", "1", "μ_L"),
        ),
        formulas=(
            "P_n = γ·P·cos α, g = γ·G·cos α/L, F = P_n·(1 − x/L) + g·L/2",
            "M = κ·max(F·s − g·s²/2 − P_n·⟨s − x⟩), σ = M/W",
            "w = κ·cos α·(P·e·(3·L² − 4·e²)/48 + 5·G·L³/384)/(E·I), e = min(x; L − x)",
            "H_w = (P·x + G·L/2)·cos α/(L·sin α), V_f = P + G",
            "μ_x = H_w/V_f, μ_L = (P + G/2)/((P + G)·tan α)",
            "U = max(σ/f_d; μ_L/μ)",
        ),
        assumptions=(
            "The wall is smooth: it pushes at a right angle and gives no friction.",
            "The rails bend as beams on two supports; the rungs do not help.",
        ),
        limitations=(
            "Rungs, joints, twisting, buckling of thin rails and use as a scaffold are not covered.",
            "Standards for ladders ask for load tests. This calculation does not replace them.",
            "Extension ladders are weaker at the lap: use the values of the weaker part.",
        ),
        sources=(
            Source(
                title="Statics of a leaning ladder with a smooth wall (own derivation)",
                license_status="own_derivation",
                note=(
                    "Equilibrium of the ladder and bending of its rails under the parts of the loads across the ladder."
                ),
            ),
        ),
        related=(
            "mechanical/G-9205",
            "mechanical/A-3704",
            "mechanical/A-9603",
        ),
        formula=_formula,
    )
)
