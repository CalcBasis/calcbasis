"""mechanical/C-3306 — Lean of a tower or stack from uneven settlement."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE_FREE, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-3306"
SCOPE = SCOPE_FREE


def _formula(v, ctx):
    lean = v["difference"] / 1000.0 / v["distance"]
    weight, arm, stiffness = v["weight"], v["gravity_height"], v["rotational_stiffness"]
    rise, critical = 1.0, 0.0
    if stiffness is not None:
        critical = stiffness / (weight * arm)
        if critical <= 1.0 + 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the ground is too soft to hold the tower upright.",
                hint="weight times gravity_height must stay well below the rotational stiffness of the base.",
            )
        rise = 1.0 / (1.0 - 1.0 / critical)
        if critical < 10.0:
            ctx.warn(
                "soft_base",
                "The weight uses more than a tenth of the stiffness of the base against tilting. Look at the stability of the tower in detail.",
            )
    else:
        ctx.warn(
            "no_further_tilt", "The extra moment tilts the base a little more. Give rotational_stiffness to count this."
        )
    final = lean * rise
    moment = weight * arm * final
    result = {
        "tilt": final,
        "first_tilt": lean,
        "top_movement": 1000.0 * final * v["height"],
        "extra_moment": moment,
        "eccentricity": 1000.0 * arm * final,
        "amplification": rise,
        "stability_ratio": critical,
    }
    if v["section_modulus"] is not None:
        result["extra_pressure"] = moment / v["section_modulus"]
    if v["other_moment"] > 0.0:
        result["moment_share"] = 100.0 * moment / v["other_moment"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lean of a tower or stack from uneven settlement",
        version="1.0.0",
        summary="Tilt of a tower, column or stack from the settlement difference of its foundation, the movement of its top, and the extra moment and base pressure from the leaning weight.",
        keywords=(
            "tower lean",
            "tilt of a column",
            "stack inclination",
            "out of plumb",
            "P-delta",
            "second-order moment",
            "uneven settlement",
            "rotational stiffness",
            "塔器倾斜",
            "塔顶位移",
            "烟囱倾斜",
            "附加弯矩",
            "不均匀沉降",
            "基础倾斜",
            "重力二阶效应",
        ),
        inputs=(
            not_negative(
                "difference", "Difference in settlement between two opposite points of the foundation.", "mm", "Δs"
            ),
            positive("distance", "Distance between these points.", "m", "b"),
            positive("height", "Height of the top above the base of the foundation.", "m", "H"),
            positive("weight", "Weight of the tower with its content and the foundation.", "kN", "G"),
            positive("gravity_height", "Height of the centre of gravity above the base of the foundation.", "m", "h_g"),
            positive(
                "rotational_stiffness",
                "Stiffness of the ground against tilting, moment per radian, for long-lasting load.",
                "kN*m/rad",
                "K_φ",
                False,
            ),
            positive(
                "section_modulus", "Section modulus of the base area, to get the extra pressure.", "m**3", "W", False
            ),
            zero(
                "other_moment",
                "Moment at the base from wind or earthquake, for comparison.",
                "kN*m",
                "M_w",
                "no comparison",
            ),
        ),
        outputs=(
            Output("tilt", "Tilt of the tower.", "1", "θ"),
            Output("first_tilt", "Tilt from the settlement alone.", "1", "θ_1"),
            Output("top_movement", "Sideways movement of the top.", "mm", "u_t"),
            Output("extra_moment", "Moment at the base from the leaning weight.", "kN*m", "ΔM"),
            Output("eccentricity", "Sideways movement of the centre of gravity.", "mm", "e_g"),
            Output("amplification", "Growth of the tilt by the leaning weight.", "1", "k_a"),
            Output("stability_ratio", "Stiffness over the weight moment; 0 when no stiffness is given.", "1", "λ_c"),
            Output("extra_pressure", "Extra pressure at the edge of the base.", "kPa", "Δp"),
            Output("moment_share", "Extra moment over the other moment.", "percent", "r_M"),
        ),
        formulas=(
            "θ_1 = Δs/b",
            "λ_c = K_φ/(G·h_g), k_a = 1/(1 − 1/λ_c), or 1 without K_φ",
            "θ = k_a·θ_1",
            "u_t = θ·H, e_g = θ·h_g",
            "ΔM = G·e_g, Δp = ΔM/W, r_M = ΔM/M_w",
        ),
        assumptions=(
            "The tower and its foundation move as one stiff body, and the tilt is small.",
            "The settlement difference grows in a straight line across the base.",
        ),
        limitations=(
            SCOPE,
            "The bending of the tower itself is not included. For a slender column add it from its own calculation.",
            "The limit of the tilt depends on the code and the height, see C-3302. Trays and rotating parts can need less.",
            "The edge pressure holds only while the whole base stays in contact.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-3302",
            "mechanical/C-3305",
            "mechanical/C-2009",
        ),
        formula=_formula,
    )
)
