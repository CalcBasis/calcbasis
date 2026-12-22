"""mechanical/L-7105 — distribution of the seismic base shear over the height, EN 1998-1 4.3.3.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7105"


def _formula(v, ctx):
    rows = v["levels"]
    column = "height" if v["mode_shape"] == "linear" else "displacement"
    weights = [r[column] * r["mass"] for r in rows]
    total = sum(weights)
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column {column} is zero at every level.",
            hint="Give the displacement of each level in the first mode, or use mode_shape linear.",
        )
    forces = [v["base_shear"] * w / total for w in weights]
    heights = [r["height"] for r in rows]
    if any(a >= b for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the levels must be listed from the lowest to the highest.",
            hint="Sort the rows by height.",
        )
    k = int(v["level"])
    if k > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: level {k} is beyond the {len(rows)} listed.",
            hint="level counts the rows from 1 at the bottom.",
        )
    ctx.warn("level_forces", "Level forces: " + "; ".join(f"{i}: {f:.3f}" for i, f in enumerate(forces, 1)))
    return {
        "level_force": forces[k - 1],
        "storey_shear": sum(forces[k - 1 :]),
        "overturning_moment": sum(f * z for f, z in zip(forces, heights, strict=True)),
        "top_force": forces[-1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Distribution of seismic forces over the height (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Horizontal seismic force at each level of a building, F_i = F_b s_i m_i/Σ s_j m_j, with a first mode that "
            "rises linearly with height or with given modal displacements (EN 1998-1 4.3.3.2.3), the storey shear and "
            "the overturning moment at the base."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "storey forces",
            "vertical distribution",
            "lateral force method",
            "overturning moment",
            "欧标楼层地震力",
            "水平地震力沿高度分布",
            "欧标层剪力",
        ),  # fmt: skip
        inputs=(
            Param("base_shear", "Seismic base shear (mechanical/L-7104).", unit="kN", symbol="F_b", hard_min=0.0),
            Param(
                "mode_shape",
                "linear: displacements proportional to height; given: use the displacement column.",
                kind="choice",
                choices=("linear", "given"),
                default="linear",
                default_reason="Approximation allowed by 4.3.3.2.3(3).",
            ),
            Param(
                "levels",
                "Levels with mass, from the lowest to the highest.",
                kind="table",
                fields=(
                    Param(
                        "height",
                        "Height z_i above the foundation or a rigid basement.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("mass", "Storey mass m_i.", unit="t", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "displacement",
                        "First-mode displacement s_i to any scale; 0 when mode_shape is linear.",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "level",
                "Row number of the level to report, 1 at the bottom.",
                whole=True,
                symbol="i",
                hard_min=1.0,
                default=1.0,
                default_reason="The lowest level; the warning lists every level.",
            ),
        ),
        outputs=(
            Output("level_force", "Seismic force at the level.", "kN", "F_i"),
            Output("storey_shear", "Shear in the storey below the level.", "kN", "V_i"),
            Output("overturning_moment", "Overturning moment at the base.", "kN*m", "M_b"),
            Output("top_force", "Seismic force at the top level.", "kN", "F_n"),
        ),
        formulas=(
            "F_i = F_b z_i m_i/Σ(z_j m_j) (linear)",
            "F_i = F_b s_i m_i/Σ(s_j m_j) (given)",
            "V_i = Σ F_j for j ≥ i, M_b = Σ F_j z_j",
        ),
        assumptions=("Floors are rigid in their plane.",),
        limitations=("Accidental torsion is not included (4.3.3.2.4).",),
        sources=(
            en1998_1(
                "4.3.3.2.3, expressions (4.10) and (4.11)",
                "Storey shear and overturning moment follow from equilibrium.",
            ),
        ),
        related=("mechanical/L-7104", "mechanical/L-7110", "mechanical/L-7111"),
        formula=_formula,
    )
)
