"""mechanical/C-7005 — Punching of a raft or box cap by its inner piles (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import EFFECTIVE_DEPTH, TENSILE, jgj94, positive, punching_depth_factor
from ._pile_cap import NET_LOADS, SCOPE, clamp

CALC_ID = "mechanical/C-7005"


def _formula(v, ctx):
    h0, height = v["effective_depth"] / 1000.0, v["cap_height"]
    if h0 >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth is not below the height of the slab.",
            hint="effective_depth is in mm, cap_height in m.",
        )
    side = v["pile_size"] * (0.8 if v["shape"] == "round" else 1.0)
    depth_factor = punching_depth_factor(1000.0 * height)
    unit = depth_factor * v["tensile_strength"] * 1000.0 * h0
    one = 2.8 * (side + h0) * unit
    use = 100.0 * v["pile_load"] / one
    result = {"pile_capacity": one, "pile_use": use, "pile_side": side, "depth_factor": depth_factor}
    names = ("group_load", "group_x", "group_y", "gap_x", "gap_y")
    lost = [n for n in names if v[n] is None]
    if 0 < len(lost) < len(names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of the group also needs {', '.join(lost)}.",
            hint="Give all five values, or none of them.",
        )
    if not lost:
        ax, ay = (min(v[n], h0) for n in ("gap_x", "gap_y"))
        bx, by = (0.84 / (clamp(a / h0, 0.25, 1.0) + 0.2) for a in (ax, ay))
        whole = 2.0 * (bx * (v["group_y"] + ay) + by * (v["group_x"] + ax)) * unit
        share = 100.0 * v["group_load"] / whole
        use = max(use, share)
        result |= {"group_capacity": whole, "group_use": share, "factor_x": bx, "factor_y": by}
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The punching load is {use:.4g} % of the resistance.")
    return {"utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a raft or box cap by its inner piles (JGJ 94)",
        version="1.0.0",
        summary="Punching of a raft or box cap by one inner pile and by a group of piles between the walls, to JGJ 94-2008, 5.9.8.",
        keywords=(
            "piles punch through the raft",
            "桩冲破筏板",
            "raft punching by pile",
            "inner pile punching",
            "pile group punching",
            "piled raft slab",
            "box foundation",
            "筏形承台冲切",
            "箱形承台",
            "内部基桩冲切",
            "桩群冲切",
            "基桩对承台冲切",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the piles.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive("cap_height", "Thickness of the slab.", "m", "h"),
            EFFECTIVE_DEPTH,
            TENSILE,
            positive("pile_load", "Net design load of the inner pile.", "kN", "N_l"),
            positive(
                "group_load",
                "Sum of the net design loads of the piles inside the punching body between the walls.",
                "kN",
                "N_g",
                False,
            ),
            positive(
                "group_x", "Size of this pile group along x, between the outer edges of the piles.", "m", "b_x", False
            ),
            positive("group_y", "Size of this pile group along y.", "m", "b_y", False),
            positive(
                "gap_x",
                "Distance along x from the wall to the edge of the nearest pile of the group.",
                "m",
                "a_0x",
                False,
            ),
            positive(
                "gap_y",
                "Distance along y from the wall to the edge of the nearest pile of the group.",
                "m",
                "a_0y",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two uses.", "percent", "η"),
            Output("pile_capacity", "Punching resistance against one pile.", "kN", "R_1"),
            Output("pile_use", "Load of the pile over it.", "percent", "η_1"),
            Output("group_capacity", "Punching resistance against the group.", "kN", "R_2"),
            Output("group_use", "Load of the group over it.", "percent", "η_2"),
            Output("pile_side", "Side of the square pile that replaces a round one.", "m", "b_p"),
            Output("depth_factor", "Factor for the thickness of the slab.", "1", "β_hp"),
            Output("factor_x", "Punching factor along x.", "1", "β_0x"),
            Output("factor_y", "Punching factor along y.", "1", "β_0y"),
        ),
        formulas=(
            "R_1 = 2.8·(b_p + h_0)·β_hp·f_t·h_0",
            "R_2 = 2·(β_0x·(b_y + a_0y) + β_0y·(b_x + a_0x))·β_hp·f_t·h_0",
            "β_0x = 0.84/(λ_0x + 0.2), β_0y = 0.84/(λ_0y + 0.2)",
            "λ_0x = a_0x/h_0, λ_0y = a_0y/h_0, both within 0.25 and 1.0",
            "round pile: b_p = 0.8·d",
            "β_hp = 1 up to h = 800 mm, 0.9 from 2000 mm",
            "η_1 = N_l/R_1, η_2 = N_g/R_2, η = max(η_1, η_2)",
        ),
        assumptions=(
            NET_LOADS,
            "A gap that is wider than h_0 counts with h_0, because the punching body stands at 45° or steeper.",
        ),
        limitations=(
            SCOPE,
            "Piles near a wall or a column, at the edge and at the corner need their own checks, see mechanical/C-7003 and mechanical/C-7004.",
            "The shear of the slab along the walls is a separate check, see mechanical/C-7006.",
        ),
        sources=(jgj94("5.9.8, item 3, and 5.9.7", "Punching by one inner pile and by a group."),),
        related=(
            "mechanical/C-7003",
            "mechanical/C-7004",
            "mechanical/C-7006",
            "mechanical/C-5102",
        ),
        formula=_formula,
    )
)
