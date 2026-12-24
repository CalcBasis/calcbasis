"""mechanical/K-1309 — collision of a load on a rigid mast (IS 807)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-1309"


def _formula(v, ctx):
    base, depth = v["wheel_base"], v["load_depth"]
    weight, load = v["trolley_mass"] * GRAVITY, v["load_mass"] * GRAVITY
    centre = v["trolley_lever"] if v["trolley_lever"] is not None else base / 2.0
    place = v["load_lever"] if v["load_lever"] is not None else base / 2.0
    hold = weight * centre + load * place
    force = hold / depth
    total = weight + load
    grip = v["friction"] * total
    used = min(force, grip) if v["friction"] > 0.0 else force
    out = {
        "holding_moment": hold,
        "tilting_force": force,
        "wheel_load": total / 2.0,
        "deceleration": force / (total / GRAVITY),
        "design_force": used,
        "mast_moment": used * (depth - v["mast_top"]),
    }
    if v["friction"] > 0.0:
        out["grip_force"] = grip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Collision of a load on a rigid mast",
        version="1.0.0",
        summary="Horizontal force when a load that is guided by a rigid mast hits an obstacle, as the force that lifts two trolley wheels off the rails, with the moment in the mast, by IS 807.",
        keywords=(
            "rigid mast crane collision force",
            "trolley wheels lift off load hits obstacle",
            "stacker crane mast impact",
            "刚性导架 起重机 碰撞力",
            "小车 被顶起 倾翻力",
            "硬腿 导柱 碰撞 水平力",
        ),
        inputs=(
            positive("trolley_mass", "Mass of the trolley with its mast.", "t", "m_t"),
            optional_zero("load_mass", "Load on the mast.", "t", "m_Q", "empty"),
            positive("wheel_base", "Distance of the trolley wheels in the direction of the movement.", "m", "b"),
            positive("load_depth", "Point that hits, below the rails of the trolley.", "m", "z"),
            positive(
                "trolley_lever",
                "Centre of the trolley from the wheels that stay on the rail. Empty: in the middle.",
                "m",
                "x_t",
                required=False,
            ),
            positive(
                "load_lever",
                "Centre of the load from the same wheels. Empty: in the middle.",
                "m",
                "x_Q",
                required=False,
            ),
            optional_zero(
                "friction",
                "Friction between wheel and rail, if all wheels are driven and nothing else pushes the trolley.",
                None,
                "μ",
                "the tilting force counts",
                hard_max=1.0,
            ),
            optional_zero(
                "mast_top", "Section of the mast that you check, below the rails.", "m", "z_1", "at rail level"
            ),
        ),
        outputs=(
            Output("design_force", "Horizontal force at the load.", "kN", "H"),
            Output("tilting_force", "Force that lifts two wheels.", "kN", "H_k"),
            Output("grip_force", "Force at which the wheels slip.", "kN", "H_μ"),
            Output("holding_moment", "Moment of the weights about the other wheels.", "kN*m", "M_G"),
            Output("wheel_load", "Load on each of the two other wheels.", "kN", "P"),
            Output("mast_moment", "Moment in the mast at the section.", "kN*m", "M"),
            Output("deceleration", "Deceleration that belongs to the tilting force.", "m/s**2", "a"),
        ),
        formulas=(
            "M_G = (m_t·x_t + m_Q·x_Q)·g",
            "H_k = M_G/z, P = (m_t + m_Q)·g/2",
            "H_μ = μ·(m_t + m_Q)·g, H = min(H_k, H_μ); without μ: H = H_k",
            "M = H·(z − z_1), a = H_k/(m_t + m_Q)",
        ),
        assumptions=(
            "The trolley has four wheels, and two of them lift at the same time.",
            "The trolley tips as a stiff body, and no hooks below the rail hold it down.",
        ),
        limitations=(
            INDIAN,
            "Hooks or rollers that stop the wheels from lifting make the force larger. Then use the energy of the impact.",
            "The bridge gets the same force at rail level and a moment. Check its girders for both.",
            "At high speed a mast that hits a wall can break before the wheels lift. Use speed limits near obstacles.",
        ),
        sources=(
            is807(
                "clause 6.1.3.6",
                "Collision counts only for rigidly guided loads, with the force that lifts two trolley wheels.",
            ),
            STATICS,
        ),
        related=("mechanical/K-1306", "mechanical/K-1308", "mechanical/K-6313", "mechanical/K-3308"),
        formula=_formula,
    )
)
