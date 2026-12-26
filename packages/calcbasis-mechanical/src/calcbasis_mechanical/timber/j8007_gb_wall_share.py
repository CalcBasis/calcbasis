"""mechanical/J-8007 — sharing a storey force among timber shear walls (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-8007"


def _formula(v, ctx):
    walls = v["walls"]
    if v["wall"] > len(walls):
        raise scope_error(CALC_ID, f"there are only {len(walls)} walls.", "Give the number of a row.")
    weight = sum(row["weight"] for row in walls)
    stiffness = sum(row["stiffness"] * row["length"] for row in walls)
    shares = [
        (v["force"] * row["weight"] / weight, v["force"] * row["stiffness"] * row["length"] / stiffness)
        for row in walls
    ]
    gaps = [max(pair) / min(pair) - 1.0 for pair in shares]
    chosen = int(v["wall"]) - 1
    by_area, by_stiffness = shares[chosen]
    design = by_area if gaps[chosen] <= 0.15 + 1e-9 else max(by_area, by_stiffness)
    return {
        "design_force": design,
        "force_by_area": by_area,
        "force_by_stiffness": by_stiffness,
        "difference": gaps[chosen],
        "force_per_length": design / walls[chosen]["length"],
        "largest_difference": max(gaps),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sharing a storey force among timber shear walls (GB 50005)",
        version="1.0.0",
        summary="Share of one shear wall in the force of a storey, by tributary weight for a flexible floor and by stiffness for a rigid one, and the value for design.",
        keywords=(
            "shear wall",
            "load distribution",
            "flexible diaphragm",
            "rigid diaphragm",
            "tributary area",
            "剪力分配",
            "从属面积",
            "刚度分配",
            "柔性楼盖",
            "刚性楼盖",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "force",
                "Horizontal force of the storey in the direction of the walls.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls",
                "Walls of the storey in this direction.",
                kind="table",
                fields=(
                    Param(
                        "length", "Length of the wall.", unit="m", symbol="L_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "stiffness",
                        "Shear stiffness of the wall from Annex N.",
                        unit="kN/mm",
                        symbol="K_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "weight",
                        "Gravity load, or area, of the floor that belongs to the wall. Any unit, the same for all.",
                        symbol="G_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "wall",
                "Row of the wall that is wanted, counted from 1.",
                symbol="j",
                required=False,
                default=1.0,
                default_reason="the first wall",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("design_force", "Force on this wall for design.", "kN", "V_j"),
            Output("force_by_area", "Force by tributary weight.", "kN", "V_A"),
            Output("force_by_stiffness", "Force by stiffness.", "kN", "V_K"),
            Output("difference", "Difference over the smaller of the two.", "1", "δ"),
            Output("force_per_length", "Design force per length of the wall.", "kN/m", "v"),
            Output("largest_difference", "Largest difference among all walls.", "1", "δ_m"),
        ),
        formulas=(
            "V_A = V·G_j/ΣG_i",
            "V_K = V·K_j·L_j/Σ(K_i·L_i)",
            "δ ≤ 0.15: V_j = V_A, else V_j = max(V_A, V_K)",
        ),
        assumptions=("The storey does not twist, or the forces from twist are added by hand.",),
        limitations=(
            GB_SCOPE,
            "The standard does not say by which value the 15 % is measured. The smaller one is used here, which is on the safe side.",
            "With openings below 0.9 m by 0.9 m a wall counts in full length.",
        ),
        sources=(gb50005("9.1.5, 9.1.10", "Equation 9.1.5 and the rule of 15 %."),),
        related=(
            "mechanical/J-8004",
            "mechanical/J-8006",
            "mechanical/J-9101",
        ),
        formula=_formula,
    )
)
