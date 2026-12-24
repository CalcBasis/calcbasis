"""mechanical/K-3006 — bridge crane frame under skewing forces."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-3006"


def _formula(v, ctx):
    force, span, base, gap = v["side_force"], v["span"], v["wheel_base"], v["girder_distance"]
    if gap > base:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the girders are further apart than the wheels.",
            hint="Give a wheel base that is at least as large as the distance between the girders.",
        )
    outside = force * (base - gap) / 2.0
    if v["guided"] == "both":
        near = far = force * base / 2.0
        drive = 2.0 * force * base / span
        inside_near = inside_far = abs(outside - near)
    else:
        softness = 3.0 * span * v["carriage_inertia"] / (gap * v["girder_inertia"])
        even = outside / 2.0 / (1.0 + softness)
        near, far = force * base / 4.0 + even, force * base / 4.0 - even
        drive = force * base / span
        inside_near, inside_far = abs(outside - near), far
    largest = max(outside, inside_near, inside_far)
    result = {
        "near_moment": near,
        "far_moment": far,
        "girder_shear": drive / 2.0,
        "girder_axial": abs(force * base - 2.0 * near) / gap,
        "carriage_moment": largest,
        "drive_force": drive,
    }
    if v["girder_modulus"] is not None:
        result["girder_stress"] = near * 1000.0 / v["girder_modulus"]
    if v["carriage_modulus"] is not None:
        result["carriage_stress"] = largest * 1000.0 / v["carriage_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bridge crane frame under skewing forces",
        version="1.0.0",
        summary="Moments and forces in the plane frame of two girders and two end carriages when the crane runs skew and the rails push its wheels sideways.",
        keywords=(
            "skewing bridge crane frame moment",
            "horizontal frame girders end carriages skew",
            "crab angle crane bridge girder joint",
            "桥式起重机 偏斜 桥架 平面框架",
            "桥架 水平刚架 端梁 主梁 弯矩",
            "啃轨 侧向力 主端梁连接",
        ),
        inputs=(
            Param(
                "guided",
                "End carriages that the rails push sideways: both of them, or only one.",
                kind="choice",
                choices=("both", "one"),
            ),
            positive(
                "side_force", "Side force on the front wheel, with the opposite force on the rear wheel.", "kN", "S"
            ),
            positive("span", "Span of the crane.", "m", "L"),
            positive("wheel_base", "Distance between front and rear wheel.", "m", "W"),
            positive("girder_distance", "Distance between the two girders.", "m", "b"),
            positive("girder_inertia", "Second moment of area of one girder for sideways bending.", "cm**4", "I_g"),
            positive(
                "carriage_inertia", "Second moment of area of an end carriage for sideways bending.", "cm**4", "I_c"
            ),
            positive(
                "girder_modulus", "Section modulus of one girder for sideways bending.", "cm**3", "W_g", required=False
            ),
            positive("carriage_modulus", "Section modulus of an end carriage for it.", "cm**3", "W_c", required=False),
        ),
        outputs=(
            Output("near_moment", "Moment at the end of each girder, at the guided carriage.", "kN*m", "M_1"),
            Output("far_moment", "Moment at the other end of each girder.", "kN*m", "M_2"),
            Output("girder_shear", "Sideways shear force in each girder.", "kN", "Q"),
            Output("girder_axial", "Axial force in each girder, pull in one and push in the other.", "kN", "N"),
            Output("carriage_moment", "Largest moment in the end carriages.", "kN*m", "M_c"),
            Output("drive_force", "Force along each rail that balances the side forces.", "kN", "T"),
            Output("girder_stress", "Largest sideways bending stress in a girder.", "MPa", "σ_g"),
            Output("carriage_stress", "Largest sideways bending stress in a carriage.", "MPa", "σ_c"),
        ),
        formulas=(
            "c = (W − b)/2",
            "Both carriages guided: M_1 = M_2 = S·W/2, T = 2·S·W/L",
            "One carriage guided: M_1 = S·W/4 + M_s, M_2 = S·W/4 − M_s, T = S·W/L",
            "M_s = S·c/[2·(1 + 3·L·I_c/(b·I_g))]",
            "Q = T/2, N = |S·W − 2·M_1|/b",
            "Both: M_c = max(S·c, |S·c − M_1|). One: M_c = max(S·c, |S·c − M_1|, M_2)",
            "σ_g = M_1/W_g, σ_c = M_c/W_c",
        ),
        assumptions=(
            "Girders and carriages are joined stiffly and lie in one plane. Both girders are alike, and so are the carriages.",
            "The girders stand in the middle between the wheels.",
            "Changes in length and shear strain are left out.",
        ),
        limitations=(
            "The side force itself comes from a crane code or from the page for skewing forces.",
            "Bolted or slotted joints between girder and carriage are softer and move the moments.",
            "Add the stresses from vertical loads and from travel acceleration.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-1301", "mechanical/K-3302", "mechanical/K-3301", "mechanical/K-1201"),
        formula=_formula,
    )
)
