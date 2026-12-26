"""mechanical/J-6606 — spaced timber column (IS 883)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_E, IS_FCP, IS_FORCE, IS_LENGTH, IS_SCOPE, is883, is_column_stress, scope_error

CALC_ID = "mechanical/J-6606"


def _formula(v, ctx):
    length, thick, wide = 1000.0 * v["length"], v["member_thickness"], v["member_width"]
    ratio = length / thick
    if ratio > 80.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "S/d of one member may not pass 80.", "Use thicker members.")
    if length / wide > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "S/b may not pass 50.", "Use wider members.")
    restraint = 2.5 if v["fastener_position"] == "near" else 3.0
    strength, modulus = v["compressive_strength"], v["modulus"]
    member, limit, _ = is_column_stress(ratio, strength, modulus, restraint)
    whole, _, _ = is_column_stress(length / wide, strength, modulus)
    allowed = min(member, whole)
    area = v["members"] * thick * wide
    stress = 1000.0 * v["force"] / area
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "utilization": stress / allowed,
        "permissible_stress": allowed,
        "capacity": allowed * area / 1000.0,
        "stress": stress,
        "member_stress": member,
        "whole_stress": whole,
        "slenderness": ratio,
        "slenderness_limit": limit,
        "restraint_factor": restraint,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Spaced timber column (IS 883)",
        version="1.0.0",
        summary="Permissible load of a column of two or more members with blocks between them, from the slenderness of one member and of the whole.",
        keywords=(
            "spaced column",
            "built-up column",
            "end blocks",
            "truss chord",
            "分肢柱",
            "组合柱",
            "垫块",
            "缀块",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            IS_LENGTH,
            Param(
                "member_thickness",
                "Thickness of one member, its least side.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("member_width", "Width of one member.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "members",
                "Number of members.",
                symbol="n",
                required=False,
                default=2.0,
                default_reason="two members",
                hard_min=2.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "fastener_position",
                "near: centre of the end fasteners at 1/20 of the length from the end or closer. far: between 1/20 and 1/10 of it.",
                kind="choice",
                choices=("near", "far"),
                required=False,
                default="near",
                default_reason="the safe value",
            ),
            IS_FCP,
            IS_E,
            IS_FORCE,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("permissible_stress", "Permissible stress, the lower of both directions.", "MPa", "f_c"),
            Output("capacity", "Permissible load.", "kN", "N_p"),
            Output("stress", "Stress in the members.", "MPa", "f_ac"),
            Output(
                "member_stress", "Permissible stress for buckling of the members across their thickness.", "MPa", "f_c1"
            ),
            Output("whole_stress", "Permissible stress for buckling in the direction of the width.", "MPa", "f_c2"),
            Output("slenderness", "Length over the thickness of one member.", "1", "S/d"),
            Output("slenderness_limit", "Limit between intermediate and long columns.", "1", "K_10"),
            Output("restraint_factor", "Restraint factor of the end blocks.", "1", "K_r"),
        ),
        formulas=(
            "S/d ≤ 11: f_c = f_cp",
            "S/d ≤ K_10: f_c = f_cp·(1 - 1/3·(S/(K_10·d))⁴)",
            "S/d > K_10: f_c = 0.329·K_r·E/(S/d)² ≤ 2/3·f_cp",
            "K_10 = 0.584·√(K_r·E/f_cp), K_r = 2.5 or 3",
            "the other way: as a solid column with S/b",
        ),
        assumptions=(
            "Blocks and connectors at the ends hold the members together, and the ends are hinged.",
            "The members share the load evenly.",
        ),
        limitations=(
            IS_SCOPE,
            "Just above the limit K the printed equation for long columns gives up to 0.96 f_cp, more than the 0.67 f_cp of an intermediate column. The stress is held at 0.67 f_cp there, so that it never rises with the length. The Indian handbook SP 33 prints 0.702 in place of 0.584; there both equations meet.",
            "The equations print the factor 2.5; the clause allows 3 when the fasteners sit farther from the end, and it is used in the same place.",
            "The blocks and their fasteners are not checked.",
        ),
        sources=(
            is883(
                "4, 7.6.3.1 to 7.6.3.4",
                "Restraint factor, constant and stresses of spaced columns. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-6604",
            "mechanical/J-6605",
            "mechanical/J-6607",
        ),
        formula=_formula,
    )
)
