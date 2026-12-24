"""mechanical/K-1413 — temperature forces in a gantry frame."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-1413"


def _formula(v, ctx):
    span, height = v["span"], v["height"]
    beam = v["elastic_modulus"] * v["girder_inertia"] * 0.01 / span  # kN·m, stiffness E·I/l
    leg = v["elastic_modulus"] * v["leg_inertia"] * 0.01 / height
    growth = v["expansion"] * v["temperature_change"] * span  # m
    if v["feet"] == "pinned":
        push = growth / (2.0 * height**2 / (3.0 * leg) + height**2 / beam)
        corner, foot = push * height, 0.0
    else:
        shift = 0.5 * growth
        turn = 3.0 * leg * shift / (height * (2.0 * leg + beam))
        corner = 2.0 * beam * turn
        foot = 6.0 * leg * shift / height - 2.0 * leg * turn
        push = (corner + foot) / height
    result = {"free_growth": growth * 1000.0, "foot_force": push, "corner_moment": corner, "foot_moment": foot}
    if v["leg_modulus"] is not None:
        result["leg_stress"] = max(corner, foot) * 1000.0 / v["leg_modulus"]
    if v["girder_modulus"] is not None:
        result["girder_stress"] = corner * 1000.0 / v["girder_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Gantry frame: forces from a change of temperature",
        version="1.0.0",
        summary="Side force at the feet, moments and stresses in a frame with two stiff legs when its girder gets warmer or colder than on the day it was built.",
        keywords=(
            "gantry crane temperature stress",
            "portal frame thermal expansion",
            "crane frame temperature force on rail",
            "门式起重机 温度应力",
            "门架 温差 内力",
            "刚架 温度变化 水平推力",
        ),
        inputs=(
            Param(
                "feet",
                "Feet that can turn (pinned) or that are held (fixed). In both cases they cannot move sideways.",
                kind="choice",
                choices=("pinned", "fixed"),
            ),
            positive("span", "Distance between the legs.", "m", "l"),
            positive("height", "Height of the legs up to the girder axis.", "m", "h"),
            positive("girder_inertia", "Second moment of area of the girder.", "cm**4", "I_b"),
            positive("leg_inertia", "Second moment of area of one leg.", "cm**4", "I_c"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive("expansion", "Coefficient of thermal expansion of the material.", "1/K", "α_T"),
            positive("temperature_change", "Change of temperature of the girder.", "delta_degC", "ΔT"),
            positive("girder_modulus", "Section modulus of the girder.", "cm**3", "W_b", required=False),
            positive("leg_modulus", "Section modulus of a leg.", "cm**3", "W_c", required=False),
        ),
        outputs=(
            Output("free_growth", "Change of length of the free girder.", "mm", "δ"),
            Output("foot_force", "Side force at each foot.", "kN", "H"),
            Output("corner_moment", "Moment at the corners and along the girder.", "kN*m", "M_1"),
            Output("foot_moment", "Moment at the feet.", "kN*m", "M_2"),
            Output("leg_stress", "Bending stress in the legs.", "MPa", "σ_c"),
            Output("girder_stress", "Bending stress in the girder.", "MPa", "σ_b"),
        ),
        formulas=(
            "δ = α_T·ΔT·l, k_b = E·I_b/l, k_c = E·I_c/h",
            "Pinned: H = δ/(2·h²/(3·k_c) + h²/k_b), M_1 = H·h, M_2 = 0",
            "Fixed: θ = 3·k_c·δ/(2·h·(2·k_c + k_b)), M_1 = 2·k_b·θ",
            "M_2 = 3·k_c·δ/h − 2·k_c·θ, H = (M_1 + M_2)/h",
            "σ_c = max(M_1, M_2)/W_c, σ_b = M_1/W_b",
        ),
        assumptions=(
            "Girder and legs each have an even section, and the two legs are the same.",
            "Shortening of the members under axial force is left out. An even growth of both legs gives no force.",
        ),
        limitations=(
            "Wheels with play or a hinged second leg take away most of this force. Use the page for frames without them.",
            "Sun on one side bends a girder. This page has an even temperature over the section.",
            "Wheels slide sideways once H passes the friction on the rail, so friction is an upper limit.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3402", "mechanical/K-3411", "mechanical/K-3405", "mechanical/K-1301"),
        formula=_formula,
    )
)
