"""mechanical/C-7003 — Punching of a pile cap below the column (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50007, gb55003, jgj94, not_negative, positive, punching_depth_factor, zero
from ._pile_cap import COLUMN_SHAPE, NET_LOADS, RULES, SCOPE, clamp, column_sides

CALC_ID = "mechanical/C-7003"


def _formula(v, ctx):
    side_x, side_y = column_sides(v, CALC_ID)
    h0 = v["effective_depth"] / 1000.0
    if h0 * 1000.0 >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is the height less cover and half a bar.",
        )
    low = 0.25 if v["code"] == "jgj94" else 0.2
    parts = {}
    for name in ("x", "y"):
        gap = v[f"gap_{name}"]
        if gap > h0 * (1.0 + 1e-9):
            ctx.warn(
                "wide_cone",
                f"The piles along {name} stand outside the 45 degree cone. The cone ends at h_0 from the column.",
            )
        ratio = clamp(gap / h0, low, 1.0)
        reach = min(gap, h0) if v["code"] == "jgj94" else ratio * h0
        parts[name] = ratio, 0.84 / (ratio + 0.2), reach
    depth = punching_depth_factor(v["height"])
    (rx, bx, ax), (ry, by, ay) = parts["x"], parts["y"]
    capacity = 2.0 * (bx * (side_y + ay) + by * (side_x + ax)) * depth * v["tensile_strength"] * h0 * 1000.0
    force = v["column_load"] - v["inner_pile_load"]
    if force <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the piles inside the cone carry more than the column load.",
            hint="inner_pile_load is the sum of the piles inside the cone only.",
        )
    use = 100.0 * force / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("punching_exceeded", f"The load uses {use:.4g} % of the strength: make the cap thicker.")
    return {
        "utilization": use,
        "punching_force": force,
        "capacity": capacity,
        "factor_x": bx,
        "factor_y": by,
        "ratio_x": rx,
        "ratio_y": ry,
        "depth_factor": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a pile cap below the column (JGJ 94)",
        version="1.0.0",
        summary="Punching strength of a pile cap below a column or a step, from the distances to the nearest piles, to JGJ 94-2008, 5.9.7, and GB 50007-2011, 8.5.19.",
        keywords=(
            "柱子冲穿承台",
            "柱子会不会冲穿承台",
            "pile cap",
            "punching shear",
            "column punching",
            "cap height",
            "punching cone",
            "承台冲切",
            "柱对承台冲切",
            "冲跨比",
            "冲切系数",
            "承台厚度",
            "冲切破坏锥体",
            "变阶处冲切",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            positive(
                "column_load",
                "Design load at the foot of the column, without the weight of the cap and of the soil on it.",
                "kN",
                "F",
            ),
            zero(
                "inner_pile_load",
                "Sum of the design loads of the piles inside the cone.",
                "kN",
                "Q_i",
                "no pile stands below the column",
            ),
            COLUMN_SHAPE,
            positive(
                "column_x",
                "Side of the column along x, or its diameter. For the check at a step give the size of the step.",
                "m",
                "h_c",
            ),
            positive(
                "column_y", "Side of the column along y. Leave out for a square or round column.", "m", "b_c", False
            ),
            not_negative(
                "gap_x",
                "Clear distance along x from the face of the column to the inner edge of the nearest piles outside the cone.",
                "m",
                "a_0x",
            ),
            not_negative("gap_y", "The same distance along y.", "m", "a_0y"),
            positive("effective_depth", "Effective depth of the cap.", "mm", "h_0"),
            positive("height", "Height of the cap at this section.", "mm", "h"),
            positive("tensile_strength", "Design tensile strength of the concrete (C-1401).", "MPa", "f_t"),
            RULES,
        ),
        outputs=(
            Output("utilization", "Punching force over strength.", "percent", "η"),
            Output("punching_force", "Force that punches through the cap.", "kN", "F_l"),
            Output("capacity", "Punching strength.", "kN", "F_R"),
            Output("factor_x", "Punching factor along x.", "1", "β_0x"),
            Output("factor_y", "Punching factor along y.", "1", "β_0y"),
            Output("ratio_x", "Distance over depth along x, within its limits.", "1", "λ_0x"),
            Output("ratio_y", "Distance over depth along y, within its limits.", "1", "λ_0y"),
            Output("depth_factor", "Factor for the height of the cap.", "1", "β_hp"),
        ),
        formulas=(
            "F_l = F − Q_i ≤ F_R",
            "F_R = 2·(β_0x·(b_c + a_0y) + β_0y·(h_c + a_0x))·β_hp·f_t·h_0",
            "β_0x = 0.84/(λ_0x + 0.2), β_0y = 0.84/(λ_0y + 0.2)",
            "λ_0x = a_0x/h_0, λ_0y = a_0y/h_0, from 0.25 (gb50007: 0.2) to 1.0",
            "β_hp = 1.0 up to h = 800 mm, 0.9 from 2000 mm, linear between",
            "round column: h_c = b_c = 0.8·d_c (jgj94) or 0.886·d_c (gb50007)",
            "η = F_l/F_R",
        ),
        assumptions=(
            NET_LOADS,
            "Round piles count as squares with a side of 0.8 times their diameter, so measure the gap to that square.",
            "A gap above h_0 counts as h_0. With gb50007 a gap below 0.2·h_0 counts as 0.2·h_0 in the perimeter too; with jgj94 the real gap stays.",
        ),
        limitations=(
            SCOPE,
            "The corner piles need their own check (C-7004), and so does the shear (C-7006).",
            "A cap on two piles is a deep beam and has no punching check (C-7008).",
            "A moment in the column is not in the formula. Take the piles with their real loads.",
        ),
        sources=(
            jgj94("5.9.7", "Punching below the column and below a step."),
            gb50007("8.5.19, 8.2.8", "The same check with its limits, and the factor for the height."),
            gb55003("6.2.2", "Requires the check below the column and at the piles."),
        ),
        related=(
            "mechanical/C-7004",
            "mechanical/C-7006",
            "mechanical/C-7001",
            "mechanical/C-4101",
        ),
        formula=_formula,
    )
)
