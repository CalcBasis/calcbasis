"""mechanical/K-6312 — trolley on four girders of a ladle crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6312"


def _formula(v, ctx):
    outer, inner = v["outer_distance"] / 2.0, v["inner_distance"] / 2.0
    if inner >= outer:
        raise CalcError("invalid_value", f"{CALC_ID}: the inner girders lie outside.", hint="Check the two distances.")
    span, young = v["span"], v["elastic_modulus"] * 0.01  # kN/m² for cm⁴
    stiff = 48.0 * young / span**3
    k_out, k_in = stiff * v["outer_inertia"], stiff * v["inner_inertia"]  # kN/m
    hung = v["load_mass"] * v["dynamic_factor"] * GRAVITY
    force = hung + v["trolley_mass"] * GRAVITY
    turn = hung * v["load_offset"]
    if v["trolley_frame"] == "stiff":
        down = force / (2.0 * (k_out + k_in))
        tilt = turn / (2.0 * (k_out * outer**2 + k_in * inner**2))
        near_out, far_out = k_out * (down + tilt * outer), k_out * (down - tilt * outer)
        near_in, far_in = k_in * (down + tilt * inner), k_in * (down - tilt * inner)
    else:  # hinged: a cross beam on each side, loaded at a pin between its two girders
        pin = v["pin_distance"]
        if pin is None:
            raise CalcError("missing_input", f"{CALC_ID}: a hinged trolley needs its pins.", hint="Enter pin_distance.")
        pin /= 2.0
        if not inner <= pin <= outer:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a pin is not between its girders.", hint="Check pin_distance."
            )
        near, far = force / 2.0 + turn / (2.0 * pin), force / 2.0 - turn / (2.0 * pin)
        share = (pin - inner) / (outer - inner)
        near_out, near_in, far_out, far_in = near * share, near * (1.0 - share), far * share, far * (1.0 - share)
    if min(near_out, near_in, far_out, far_in) < -1e-9 * force:
        raise CalcError("out_of_scope", f"{CALC_ID}: the trolley lifts off a rail.", hint="Lower load_offset.")
    out = {
        "outer_load": near_out,
        "inner_load": near_in,
        "far_outer_load": far_out,
        "far_inner_load": far_in,
        "outer_share": 100.0 * (near_out + far_out) / force,
        "outer_moment": near_out * span / 4.0,
        "inner_moment": (near_in + v["second_trolley_mass"] * GRAVITY / 2.0) * span / 4.0,
        "outer_deflection": 1000.0 * near_out / k_out,
        "inner_deflection": 1000.0 * (near_in + v["second_trolley_mass"] * GRAVITY / 2.0) / k_in,
        "total_force": force,
    }
    if v["outer_modulus"] is not None:
        out["outer_stress"] = 1000.0 * out["outer_moment"] / v["outer_modulus"]
    if v["inner_modulus"] is not None:
        out["inner_stress"] = 1000.0 * out["inner_moment"] / v["inner_modulus"]
    if v["trolley_frame"] == "stiff" and v["second_trolley_mass"] > 0.0:
        ctx.warn(
            "second_trolley",
            "The second trolley pushes the inner girders down, and a stiff main trolley then rests more on the outer ones. "
            "This shift is not in the result.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Trolley on four girders: load shares (ladle crane)",
        version="1.0.0",
        summary="Load of each girder when the main trolley of a ladle crane rests on two outer and two inner girders, for a stiff and for a hinged trolley frame, with moments and deflections.",
        keywords=(
            "ladle crane four girders load share",
            "casting crane main trolley six rails",
            "trolley on four girders stiff frame",
            "load distribution main and auxiliary girder foundry crane",
            "铸造起重机 四梁六轨 载荷分配",
            "主梁 副梁 载荷 分配 比例",
            "冶金 铸造 起重机 主小车 铰接",
            "四梁 铸造吊 主梁 受力",
        ),
        inputs=(
            Param(
                "trolley_frame",
                "stiff: one stiff frame on four rails. hinged: on each side a cross beam that turns on a pin and rests on two rails.",
                kind="choice",
                choices=("stiff", "hinged"),
            ),
            positive("span", "Span of the crane.", "m", "l"),
            positive("outer_distance", "Distance of the rails on the two outer girders.", "m", "b_1"),
            positive("inner_distance", "Distance of the rails on the two inner girders.", "m", "b_2"),
            positive("outer_inertia", "Second moment of area of one outer girder.", "cm**4", "I_1"),
            positive("inner_inertia", "Second moment of area of one inner girder.", "cm**4", "I_2"),
            positive("load_mass", "Load with ladle and lifting beam.", "t", "m_Q"),
            positive("trolley_mass", "Mass of the main trolley.", "t", "m_t"),
            optional_zero(
                "load_offset",
                "Distance of the load from the middle of the trolley, across the girders.",
                "m",
                "e",
                "load in the middle",
            ),
            positive("pin_distance", "Distance of the two pins, for a hinged trolley.", "m", "b_p", required=False),
            optional_zero(
                "second_trolley_mass",
                "Mass of the second trolley with its load, on both inner girders at midspan.",
                "t",
                "m_2",
                "second trolley away",
            ),
            Param(
                "dynamic_factor",
                "Factor on the load.",
                symbol="ψ",
                default=1.0,
                default_reason="no factor",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("outer_modulus", "Section modulus of one outer girder.", "cm**3", "W_1", required=False),
            positive("inner_modulus", "Section modulus of one inner girder.", "cm**3", "W_2", required=False),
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
            Output("outer_load", "Load of the outer girder on the side of the load.", "kN", "R_1"),
            Output("inner_load", "Load of the inner girder on this side, from the main trolley.", "kN", "R_2"),
            Output("far_outer_load", "Load of the outer girder on the other side.", "kN", "R_3"),
            Output("far_inner_load", "Load of the inner girder on the other side, from the main trolley.", "kN", "R_4"),
            Output("outer_share", "Part that both outer girders carry together.", "percent", "κ"),
            Output("outer_moment", "Largest moment of the outer girder.", "kN*m", "M_1"),
            Output("inner_moment", "Largest moment of the inner girder, with the second trolley.", "kN*m", "M_2"),
            Output("outer_stress", "Bending stress of the outer girder.", "MPa", "σ_1"),
            Output("inner_stress", "Bending stress of the inner girder.", "MPa", "σ_2"),
            Output("outer_deflection", "Deflection of the outer girder.", "mm", "δ_1"),
            Output("inner_deflection", "Deflection of the inner girder.", "mm", "δ_2"),
            Output("total_force", "Force of main trolley and load.", "kN", "F"),
        ),
        formulas=(
            "F = (ψ·m_Q + m_t)·g, T = ψ·m_Q·g·e, c_i = 48·E·I_i/l³",
            "stiff: δ = F/[2·(c_1 + c_2)], φ = 2·T/(c_1·b_1² + c_2·b_2²)",
            "stiff: R_1 = c_1·(δ + φ·b_1/2), R_2 = c_2·(δ + φ·b_2/2), R_3 = c_1·(δ − φ·b_1/2), R_4 = c_2·(δ − φ·b_2/2)",
            "hinged: N = F/2 ± T/b_p, α = (b_p − b_2)/(b_1 − b_2), R_1 = α·N, R_2 = (1 − α)·N",
            "κ = (R_1 + R_3)/F, G_2 = m_2·g/2",
            "M_1 = R_1·l/4, M_2 = (R_2 + G_2)·l/4, σ_i = M_i/W_i",
            "δ_1 = R_1/c_1, δ_2 = (R_2 + G_2)/c_2",
        ),
        assumptions=(
            "The trolley stands at midspan and acts on each girder as one force. Its own weight acts in its middle.",
            "The girders rest on the same end carriages and do not turn about their own axis.",
            "All rails are level when the crane carries no load.",
        ),
        limitations=(
            "The own weight of the girders is left out. Add its moment and stress.",
            "Rails that are not level change the shares of a stiff trolley a lot. A few millimetres can count, so compare them with the deflections.",
            "The wheel base of the trolley lowers the moments a little.",
            "A stiff frame is only a model. A real frame bends, and its shares lie between the two cases.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3307",
            "mechanical/K-3006",
            "mechanical/K-2501",
            "mechanical/K-3004",
        ),
        formula=_formula,
    )
)
