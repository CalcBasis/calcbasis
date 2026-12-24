"""mechanical/K-3404 — leg forces of a gantry crane when it brakes along the rails."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DYNAMICS, GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3404"


def _formula(v, ctx):
    rate, span, base, high = v["deceleration"], v["span"], v["wheel_base"], v["height"]
    beam, leg = v["girder_mass"] * rate, v["leg_mass"] * rate
    cart = (v["trolley_mass"] + v["swing_factor"] * v["load_mass"]) * rate
    share = v["trolley_x"] / span
    if not 0.0 <= share <= 1.0:
        ctx.warn("overhang", "The trolley is outside the legs, so one side gets less than nothing of its force.")
    free = (beam / 2.0 + cart * (1.0 - share), beam / 2.0 + cart * share)
    total = beam + cart + 2.0 * leg
    part = v["brake_share"]
    brakes = (part * total, (1.0 - part) * total) if part is not None else (free[0] + leg, free[1] + leg)
    tops = tuple(b - leg for b in brakes)
    out = {
        "total_force": total,
        "brake_1": brakes[0],
        "brake_2": brakes[1],
        "top_1": tops[0],
        "top_2": tops[1],
        "side_force": abs(tops[0] - free[0]) * span / base,
    }
    out["skew_moment"] = abs(tops[0] - free[0]) * span
    turns = [t * high + leg * v["leg_centre"] for t in tops]
    out["wheel_change_1"], out["wheel_change_2"] = turns[0] / base, turns[1] / base
    top = max(abs(t) for t in tops)
    if v["leg_type"] == "a_frame":
        slant = math.hypot(high, base / 2.0)
        out["leg_force"] = top * slant / base
    else:
        out["leg_force"] = top * high / base
        out["leg_moment"] = top * high / 2.0
        out["leg_shear"] = top / 2.0
    mass = v["girder_mass"] + 2.0 * v["leg_mass"] + v["trolley_mass"] + v["load_mass"]
    out["needed_friction"] = total / (mass * GRAVITY)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gantry crane braking along the rails: leg forces",
        version="1.0.0",
        summary="Inertia forces of a gantry crane that brakes or starts along its rails, their share on the two sides, the leg forces and corner loads, and the skewing if the brakes do not match the trolley position.",
        keywords=(
            "gantry crane braking leg force",
            "gantry travel inertia legs",
            "gantry crane long travel braking skew",
            "大车制动 支腿 内力",
            "门式起重机 大车 起制动 门架",
            "龙门吊 刹车 支腿 受力",
        ),
        inputs=(
            Param(
                "leg_type",
                "Legs of one side, seen across the rails: a_frame (two legs that meet at the girder) or portal (two upright legs, stiff at the top and free to turn at the sill).",
                kind="choice",
                choices=("a_frame", "portal"),
            ),
            positive("deceleration", "Deceleration or acceleration of the crane.", "m/s**2", "a"),
            positive("span", "Distance between the rails.", "m", "S"),
            positive("wheel_base", "Distance between the two leg feet of one side.", "m", "B"),
            positive("height", "Height of girder and trolley above the leg feet.", "m", "h"),
            positive("girder_mass", "Mass of the girders with all that is fixed to them.", "t", "m_g"),
            optional_zero("leg_mass", "Mass of the legs of one side with sill and drives.", "t", "m_l", "left out"),
            optional_zero("leg_centre", "Centre of this mass above the leg feet.", "m", "h_l", "at the feet"),
            optional_zero("trolley_mass", "Mass of the trolley.", "t", "m_t", "left out"),
            optional_zero("load_mass", "Mass of load and hook block.", "t", "m_Q", "no load"),
            positive(
                "swing_factor",
                "Horizontal force of the hanging load over its mass times the deceleration.",
                None,
                "φ",
                default=2.0,
                default_reason="largest pull of a load that starts to swing",
            ),
            Param("trolley_x", "Trolley from the first rail.", unit="m", symbol="x"),
            Param(
                "brake_share",
                "Part of the brake force that acts on the first rail. Empty: each side brakes its own share.",
                symbol="δ",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("total_force", "Brake force of the whole crane.", "kN", "F"),
            Output("brake_1", "Brake force on the first rail.", "kN", "F_1"),
            Output("brake_2", "Brake force on the second rail.", "kN", "F_2"),
            Output("top_1", "Force between girder and legs on the first side.", "kN", "T_1"),
            Output("top_2", "The same on the second side.", "kN", "T_2"),
            Output("leg_force", "Axial force in one leg, push in front and pull behind.", "kN", "N"),
            Output("leg_moment", "Moment at the top of an upright leg.", "kN*m", "M_l"),
            Output("leg_shear", "Shear in an upright leg.", "kN", "Q_l"),
            Output("wheel_change_1", "Load that moves to the front corner on the first rail.", "kN", "ΔV_1"),
            Output("wheel_change_2", "The same on the second rail.", "kN", "ΔV_2"),
            Output("skew_moment", "Moment that turns the crane on its rails.", "kN*m", "M_s"),
            Output("side_force", "Side force on the rail at a front and a rear corner from this moment.", "kN", "H_s"),
            Output("needed_friction", "Brake force over the weight of the crane with load.", "1", "μ_0"),
        ),
        formulas=(
            "F_g = m_g·a, F_l = m_l·a, F_t = (m_t + φ·m_Q)·a, F = F_g + F_t + 2·F_l",
            "F_01 = F_g/2 + F_t·(1 − x/S), F_02 = F_g/2 + F_t·x/S",
            "F_1 = δ·F, F_2 = (1 − δ)·F; without δ: F_1 = F_01 + F_l, F_2 = F_02 + F_l",
            "T_1 = F_1 − F_l, T_2 = F_2 − F_l, T = max(|T_1|, |T_2|)",
            "a_frame: N = T·√(h² + (B/2)²)/B",
            "portal: N = T·h/B, M_l = T·h/2, Q_l = T/2",
            "ΔV_1 = (T_1·h + F_l·h_l)/B, ΔV_2 = (T_2·h + F_l·h_l)/B",
            "M_s = |T_1 − F_01|·S, H_s = M_s/B",
            "μ_0 = F/[(m_g + 2·m_l + m_t + m_Q)·g]",
        ),
        assumptions=(
            "All forces of girder, trolley and load act at the height of the girder.",
            "The girder is stiff in plan and joined firmly to the legs, so the wheel flanges take the skewing moment.",
            "The two upright legs of a portal side share the force equally, and the sill does not bend them.",
        ),
        limitations=(
            "Only the forces from braking. Add the weights, wind and forces from the trolley.",
            "Every leg gets the forces in both directions, because the crane can brake either way.",
            "The needed friction is an average. A drive on few wheels or a light side slips earlier. See the page for wheels that slip.",
            "A soft frame shakes when the brakes grip. The forces can then be larger than here.",
        ),
        sources=(STATICS, DYNAMICS),
        related=("mechanical/K-3411", "mechanical/K-1201", "mechanical/K-3402", "mechanical/K-7108"),
        formula=_formula,
    )
)
