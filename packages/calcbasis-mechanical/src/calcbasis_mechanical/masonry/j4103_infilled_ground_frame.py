"""mechanical/J-4103 — ground floor frame with a built-in brick shear wall (JGJ 248)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50011, jgj248, missing

CALC_ID = "mechanical/J-4103"


_COLUMN, _WALL = 0.8, 0.9  # seismic adjustment factors of 5.4.9


def _formula(v, ctx):
    out = {"added_force": v["wall_shear"] * v["storey_height"] / v["span"], "added_shear": v["wall_shear"]}
    given = [v[name] is not None for name in ("total_shear", "wall_strength", "wall_area")] + [bool(v["columns"])]
    if not any(given):
        return out
    if not all(given):
        raise missing(
            CALC_ID, "the strength needs columns, total_shear, wall_strength and wall_area.", "Give all four or none."
        )
    columns = 0.0
    for row in v["columns"]:
        height = row["clear_height"] * (1.0 if row["walls"] < 1.5 else 2.0 / 3.0)
        columns += (row["top_moment"] + row["bottom_moment"]) / height / _COLUMN
    area = v["wall_area"] * (1.25 if v["opening"] == "no" else 1.0)
    wall = v["wall_strength"] * area * 1000.0 / _WALL
    out |= {
        "column_part": columns,
        "wall_part": wall,
        "capacity": columns + wall,
        "utilization": v["total_shear"] / (columns + wall),
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The shear is larger than the strength of wall and columns.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ground floor frame with a built-in brick shear wall (JGJ 248)",
        version="1.0.0",
        summary="Extra force and shear that a brick wall built into the ground floor frame puts on the columns, and the shear strength of wall and columns together in an earthquake.",
        keywords=(
            "frame supported masonry building",
            "ground floor frame",
            "infill shear wall",
            "extra axial force in column",
            "底部框架抗震墙",
            "嵌砌砖墙",
            "附加轴力",
            "附加剪力",
            "框架柱",
            "masonry",
            "砌体结构",
            "JGJ 248",
        ),
        inputs=(
            Param(
                "wall_shear",
                "Design shear that the wall carries. With a wall at both sides of a column take the larger one.",
                unit="kN",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_height",
                "Height of the frame storey, between the axes of the beams.",
                unit="m",
                symbol="H_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span of the frame, between the axes of the columns.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "columns",
                "Columns at the ends of the wall, one row each, for the strength.",
                kind="table",
                fields=(
                    Param(
                        "top_moment",
                        "Bending strength at the top.",
                        unit="kN*m",
                        symbol="M_u",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "bottom_moment",
                        "Bending strength at the foot.",
                        unit="kN*m",
                        symbol="M_l",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "clear_height", "Clear height.", unit="m", symbol="H_n", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "walls",
                        "Walls that touch the column: 1 at an end, 2 with a wall at both sides.",
                        symbol="n_w",
                        hard_min=1.0,
                        whole=True,
                        hard_max=2,
                    ),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
            Param(
                "total_shear",
                "Design shear of wall and columns together, for the strength.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_strength",
                "Seismic shear strength of the wall, for the strength.",
                unit="MPa",
                symbol="f_vE",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_area",
                "Level area of the wall. With an opening: the net area without piers narrower than a quarter of the height of the opening.",
                unit="m**2",
                symbol="A_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening",
                "yes: the wall has an opening.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="full wall",
            ),
        ),
        outputs=(
            Output("added_force", "Extra axial force of a column.", "kN", "N_a"),
            Output("added_shear", "Extra shear of a column.", "kN", "V_a"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear strength of wall and columns together.", "kN", "V_u"),
            Output("column_part", "Part of the columns.", "kN", "V_c"),
            Output("wall_part", "Part of the wall.", "kN", "V_m"),
        ),
        formulas=(
            "N_a = V_w·H_f/l, V_a = V_w",
            "V ≤ (1/γ_REc)·Σ(M_u + M_l)/H_0 + (1/γ_REw)·f_vE·A_w0",
            "H_0 = H_n, or 2/3·H_n with walls at both sides; A_w0 = 1.25·A_w without opening",
        ),
        assumptions=(
            "The wall is built before the frame is cast, tied to the columns, and keeps the detailing rules of 5.5.25 and 5.5.26.",
            "Seismic adjustment factors 0.8 for the columns and 0.9 for the wall (5.4.9).",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "JGJ 248 allows built-in brick walls in the ground floor only at intensity 6. Use reinforced concrete walls elsewhere.",
            "The bending strength of the columns comes from the concrete code, without seismic factors. Level bars and tie columns in the wall are not counted.",
        ),
        sources=(
            jgj248("4.1.12, 5.4.9", "Equations 4.1.12-1, 4.1.12-2 and 5.4.9."),
            gb50011("7.2.9", "The same rules for ground floors with built-in walls."),
        ),
        related=(
            "mechanical/J-4101",
            "mechanical/J-4102",
            "mechanical/J-4001",
        ),
        formula=_formula,
    )
)
