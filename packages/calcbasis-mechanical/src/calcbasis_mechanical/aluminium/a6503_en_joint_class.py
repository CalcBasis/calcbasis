"""mechanical/A-6503 — classes of joints (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, positive

CALC_ID = "mechanical/A-6503"


def _formula(v, ctx):
    limit, top = v["elastic_moment"], v["ultimate_moment"]
    if limit > top * (1.0 + EPS):
        raise bad("The elastic moment is above the ultimate one.", "Check the two moments of the member.")
    if v["elastic_rotation"] >= v["ultimate_rotation"]:
        raise bad("The elastic rotation is not below the ultimate one.", "Check the two rotations of the member.")
    member = limit / v["elastic_rotation"]
    least = 1.0 - EPS
    stiffness, strength = v["joint_stiffness"] / member, v["joint_moment"] / top
    turn = v["joint_rotation"] / v["ultimate_rotation"]
    rigid, full, ductile = stiffness >= least, strength >= least, turn >= least
    restored = v["joint_moment"] / limit >= least
    brittle = v["joint_rotation"] < v["elastic_rotation"] * least
    complete = rigid and full and ductile
    ignored = {
        "elastic": rigid and restored,
        "plastic": full or (restored and ductile),
        "hardening": complete,
    }[v["analysis"]]
    if brittle:
        ctx.warn(
            "brittle_joint",
            "The joint breaks before the member leaves its elastic range. Limit its rotation in any analysis.",
        )
    elif not ductile and v["analysis"] != "elastic":
        ctx.warn("rotation_limit", "The joint turns less than the member. Limit its rotation in the analysis.")
    return {
        "in_model": 0.0 if ignored else 1.0,
        "rigid": float(rigid),
        "full_strength": float(full),
        "elastic_restored": float(restored),
        "ductility_class": 0.0 if brittle else 2.0 if ductile else 1.0,
        "fully_restoring": float(complete),
        "stiffness_ratio": stiffness,
        "strength_ratio": strength,
        "elastic_strength_ratio": v["joint_moment"] / limit,
        "rotation_ratio": turn,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Classes of aluminium beam joints: rigid, full strength, ductile (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Compares a joint with the member it connects and says by annex L of Eurocode 9 if the joint "
            "must be part of the model for elastic, plastic or hardening analysis."
        ),
        keywords=(
            "joint classification aluminium Eurocode 9 annex L",
            "semi-rigid partial strength joint aluminum frame",
            "rigid full strength ductile connection EN 1999",
            "铝合金 节点分类 刚度 强度 延性",
            "欧标铝合金 半刚性节点 整体分析",
        ),
        inputs=(
            choice(
                "analysis",
                "Global analysis: elastic, plastic (perfectly plastic after yielding) or hardening.",
                "elastic",
                "plastic",
                "hardening",
            ),
            positive(
                "joint_stiffness", "Initial stiffness of the joint over the length it takes up.", "kN*m/rad", "S_j"
            ),
            positive("joint_moment", "Moment resistance of the joint.", "kN*m", "M_j"),
            positive("joint_rotation", "Rotation of the joint when it breaks.", "rad", "θ_j"),
            positive("elastic_moment", "Elastic moment of the member.", "kN*m", "M_e"),
            positive("ultimate_moment", "Ultimate moment of the member.", "kN*m", "M_u"),
            positive("elastic_rotation", "Rotation of the same length of the member at M_e.", "rad", "θ_e"),
            positive("ultimate_rotation", "Rotation of the same length of the member at M_u.", "rad", "θ_u"),
        ),
        outputs=(
            Output("in_model", "1 if the joint must be part of the model, 0 if it may be ignored.", "1", "i_m"),
            Output("rigid", "1 if rigid, 0 if semi-rigid.", "1", "i_r"),
            Output("full_strength", "1 if full strength, 0 if partial strength.", "1", "i_s"),
            Output("elastic_restored", "1 if the joint carries the elastic moment of the member.", "1", "i_e"),
            Output("ductility_class", "2 ductile, 1 semi-ductile, 0 brittle.", "1", "i_d"),
            Output(
                "fully_restoring", "1 if the joint matches the member in stiffness, strength and rotation.", "1", "i_f"
            ),
            Output("stiffness_ratio", "Stiffness over that of the member.", "1", "r_S"),
            Output("strength_ratio", "Resistance over the ultimate moment of the member.", "1", "r_M"),
            Output("elastic_strength_ratio", "Resistance over the elastic moment of the member.", "1", "r_e"),
            Output("rotation_ratio", "Rotation over the ultimate rotation of the member.", "1", "r_θ"),
        ),
        formulas=(
            "rigid: r_S = S_j·θ_e/M_e ≥ 1",
            "full strength: r_M = M_j/M_u ≥ 1; elastic strength restored: r_e = M_j/M_e ≥ 1",
            "ductile: r_θ = θ_j/θ_u ≥ 1; brittle: θ_j < θ_e; otherwise semi-ductile",
            "elastic analysis: ignore the joint if it is rigid and restores the elastic strength",
            "plastic analysis: ignore it if full strength, or ductile with elastic strength restored",
            "hardening analysis: ignore it if rigid, full strength and ductile",
        ),
        assumptions=(
            ("The joint and the piece of member it replaces have the same length, so their curves can be compared."),
        ),
        limitations=(
            EN_NOTE,
            (
                "The code does not name the case of a partial-strength joint that restores the elastic strength "
                "but is not ductile. For plastic analysis such a joint is put into the model here."
            ),
            "The curve of the joint must come from tests or from a proven model.",
            ("These classes differ from those of EN 1993-1-8, which compare the joint with the beam span."),
        ),
        sources=(en1999("Annex L, L.2 to L.7 and table L.1", "Classification of connections."),),
        related=(
            "mechanical/A-4404",
            "mechanical/A-6110",
            "mechanical/A-3105",
        ),
        formula=_formula,
    )
)
