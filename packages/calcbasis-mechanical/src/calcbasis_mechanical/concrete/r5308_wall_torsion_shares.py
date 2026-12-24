"""mechanical/R-5308 — Shear forces of walls in a building that twists."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    need_together,
    statics,
)

CALC_ID = "mechanical/R-5308"


def _formula(v, ctx):
    walls = []
    for k in range(1, 5):
        if need_together(
            CALC_ID,
            "Every wall needs its stiffness and its place.",
            **{f"stiffness_{k}": v[f"stiffness_{k}"], f"place_{k}": v[f"place_{k}"]},
        ):
            walls.append((k, v[f"stiffness_{k}"], v[f"place_{k}"]))
    total = sum(stiff for _, stiff, _ in walls)
    centre = sum(stiff * place for _, stiff, place in walls) / total
    twist = sum(stiff * (place - centre) ** 2 for _, stiff, place in walls) + v["cross_stiffness"]
    offset = v["force_place"] - centre
    extra = v["accidental"]
    force = v["force"]
    if twist <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: these walls do not resist a twist.",
            hint="Add walls at other places or the walls at right angles.",
        )
    result = {"centre": centre, "offset": offset, "torsion": force * offset, "twist_stiffness": twist}
    worst = 0.0
    for k, stiff, place in walls:
        arm = place - centre
        shares = [force * stiff * (1.0 / total + side * arm / twist) for side in (offset + extra, offset - extra)]
        shear = max(shares, key=abs)
        result[f"shear_{k}"] = shear
        worst = max(worst, abs(shear) / (force * stiff / total))
    result["largest_factor"] = worst
    turn = max(abs(offset + extra), abs(offset - extra)) * force / twist
    result["shift"] = 1000.0 * force / total
    result["rotation"] = turn
    if worst > 1.5:
        ctx.warn(
            "strong_twist",
            "The twist raises the force of one wall by more than half. Move the walls or add some near the edges.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear forces of walls in a building that twists",
        version="1.0.0",
        summary="Splits a horizontal force between up to four parallel walls when the walls do not stand evenly, with the twist of a stiff floor, from statics.",
        keywords=(
            "torsion",
            "centre of rigidity",
            "eccentric walls",
            "shear distribution",
            "rigid diaphragm",
            "扭转",
            "刚度中心",
            "剪力墙剪力分配",
            "偏心",
            "刚性楼板",
        ),
        inputs=(
            positive("force", "Horizontal force of the storey along the walls.", "kN", "V"),
            Param(
                "force_place",
                "Place of the force, measured across the walls from any fixed line.",
                unit="m",
                symbol="x_V",
            ),
            zero(
                "accidental",
                "Extra distance of the force to either side, for example 5 % of the length of the building.",
                "m",
                "e_a",
                "none",
            ),
            positive(
                "stiffness_1", "Stiffness of wall 1 along the force: force for a shift of one metre.", "kN/m", "D_1"
            ),
            Param("place_1", "Place of wall 1, from the same line.", unit="m", symbol="x_1"),
            positive(
                "stiffness_2", "Stiffness of wall 2 along the force: force for a shift of one metre.", "kN/m", "D_2"
            ),
            Param("place_2", "Place of wall 2, from the same line.", unit="m", symbol="x_2"),
            positive(
                "stiffness_3",
                "Stiffness of wall 3 along the force: force for a shift of one metre.",
                "kN/m",
                "D_3",
                False,
            ),
            Param("place_3", "Place of wall 3, from the same line.", unit="m", symbol="x_3", required=False),
            positive(
                "stiffness_4",
                "Stiffness of wall 4 along the force: force for a shift of one metre.",
                "kN/m",
                "D_4",
                False,
            ),
            Param("place_4", "Place of wall 4, from the same line.", unit="m", symbol="x_4", required=False),
            zero(
                "cross_stiffness",
                "Share of the walls at right angles: sum of their stiffness times the square of their distance from the centre.",
                "kN*m",
                "K_y",
                "no walls at right angles",
            ),
        ),
        outputs=(
            Output("shear_1", "Shear force of wall 1.", "kN", "V_1"),
            Output("shear_2", "Shear force of wall 2.", "kN", "V_2"),
            Output("shear_3", "Shear force of wall 3. Only with this wall.", "kN", "V_3"),
            Output("shear_4", "Shear force of wall 4. Only with this wall.", "kN", "V_4"),
            Output("centre", "Place of the centre of stiffness.", "m", "x_c"),
            Output("offset", "Distance of the force from it.", "m", "e"),
            Output("torsion", "Twisting moment without the extra distance.", "kN*m", "T"),
            Output("twist_stiffness", "Stiffness against a twist.", "kN*m", "K_t"),
            Output("largest_factor", "Largest force of a wall over its force without a twist.", "1", "k_t"),
            Output("shift", "Shift of the centre of stiffness.", "mm", "u_c"),
            Output("rotation", "Twist of the floor.", "rad", "θ"),
        ),
        formulas=(
            "x_c = Σ(D_i·x_i)/ΣD_i, e = x_V − x_c, T = V·e",
            "K_t = Σ(D_i·(x_i − x_c)²) + K_y",
            "V_i = V·D_i/ΣD_i + V·(e ± e_a)·D_i·(x_i − x_c)/K_t, the larger one of both signs counts",
            "u_c = V/ΣD_i, θ = V·(|e| + e_a)/K_t",
            "k_t = max(V_i·ΣD_i/(V·D_i))",
        ),
        assumptions=(
            "The floor is stiff in its own plane, so all walls move with it.",
            "All walls stay elastic and resist only in their own plane.",
        ),
        limitations=(
            "One storey is treated at a time.",
            "A twist lowers the force of some walls. Many codes do not allow to count that; then use the force without the twist for them.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-5301",
            "mechanical/R-5305",
        ),
        formula=_formula,
    )
)
