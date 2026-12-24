"""mechanical/R-3304 — Punching of a flat slab on a column (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._abroad import SCOPE_EN, en1992
from ._punch_en import PUNCHING, read_punching

CALC_ID = "mechanical/R-3304"


def _formula(v, ctx):
    p = read_punching(v, CALC_ID)
    face = 100.0 * p.column_stress / p.column_limit
    use = 100.0 * p.stress / p.strength
    if face > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "column_face",
            "The stress at the column face is too high, even with shear steel. Use a thicker slab, a larger column or a column head.",
        )
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "needs_shear_steel",
            "The slab needs shear steel around the column (mechanical/R-3305), more top steel, or more thickness.",
        )
    return {
        "utilization": max(face, use),
        "perimeter_utilization": use,
        "column_utilization": face,
        "stress": p.stress,
        "strength": p.strength,
        "column_stress": p.column_stress,
        "column_limit": p.column_limit,
        "force_limit": p.strength * p.basic * p.d / p.beta / 1e3,
        "perimeter": p.basic,
        "column_perimeter": p.at_column,
        "used_factor": p.beta,
        "depth_factor": p.depth_factor,
        "used_ratio": p.ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a flat slab on a column (EN 1992-1-1)",
        version="1.0.0",
        summary="Punching of a slab at an inner, edge or corner column without shear steel: stress at the column face and on the control perimeter at 2d, and their limits, to EN 1992-1-1, 6.4.",
        keywords=(
            "punching shear",
            "flat slab",
            "control perimeter",
            "edge column",
            "corner column",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标冲切",
            "无梁楼盖",
            "边柱",
            "角柱",
            "控制周长",
        ),
        inputs=(*PUNCHING,),
        outputs=(
            Output("utilization", "Larger of both checks.", "percent", "η"),
            Output("perimeter_utilization", "Check on the control perimeter, without shear steel.", "percent", "η_1"),
            Output("column_utilization", "Check at the column face.", "percent", "η_0"),
            Output("stress", "Shear stress on the control perimeter.", "MPa", "v_Ed"),
            Output("strength", "Strength of the slab without shear steel.", "MPa", "v_Rdc"),
            Output("column_stress", "Shear stress at the column face.", "MPa", "v_0"),
            Output("column_limit", "Its limit.", "MPa", "v_max"),
            Output(
                "force_limit", "Largest column force without shear steel, from the control perimeter.", "kN", "V_Rdc"
            ),
            Output("perimeter", "Length of the control perimeter.", "mm", "u_1"),
            Output("column_perimeter", "Length that counts at the column face.", "mm", "u_0"),
            Output("used_factor", "Factor for the moment that was used.", "1", "β_u"),
            Output("depth_factor", "Factor for the depth.", "1", "k"),
            Output("used_ratio", "Top steel that counts.", "percent", "ρ_l"),
        ),
        formulas=(
            "v_Ed = β·V_Ed/(u_1·d) ≤ v_Rdc, v_0 = β·V_Ed/(u_0·d) ≤ v_max",
            "Inner column: u_1 = 2·(c_1 + c_2) + 4·π·d − u_o, u_0 = 2·(c_1 + c_2); round: u_0 = π·c_1, u_1 = u_0 + 4·π·d − u_o",
            "Edge: u_1 = c_2 + 2·(c_1 + g) + 2·π·d − u_o, u_0 = c_2 + min(3·d, 2·c_1)",
            "Corner: u_1 = c_1 + c_2 + 2·g + π·d − u_o, u_0 = min(3·d, c_1 + c_2)",
            "An edge or corner column with a longer u_1 than an inner one counts as an inner one",
            "v_Rdc = max[0.18/γ_c·k·(100·ρ_l·f_ck)^(1/3), 0.035·k^1.5·√f_ck] + 0.1·σ_cp",
            "k = 1 + √(200/d) ≤ 2, ρ_l = √(ρ_ly·ρ_lz) ≤ 2 %",
            "v_max = 0.4·0.6·(1 − f_ck/250)·α_cc·f_ck/γ_c",
            "V_Rdc = v_Rdc·u_1·d/β, β_u = β or 1.15, 1.4, 1.5 for inner, edge and corner columns",
        ),
        assumptions=(
            "The rough factors β hold where walls or a core brace the building and the spans next to each other differ by at most 25 %.",
        ),
        limitations=(
            SCOPE_EN,
            "The slab has an even thickness: column heads and drops need more checks (6.4.2 (8) to (11)).",
            "The factors 0.18, 0.035, 0.1 and 0.4 are the recommended values. A National Annex may change them.",
            "A column closer to the edge than d needs edge bars (9.3.1.4).",
            "Bottom bars must pass through the column (mechanical/R-3311).",
        ),
        sources=(
            en1992("6.4.2, 6.4.3, 6.4.4 (1), 6.4.5 (3), Figures 6.15 and 6.21N", "Perimeters, stresses and strength."),
        ),
        related=(
            "mechanical/C-4302",
            "mechanical/R-3305",
            "mechanical/R-3203",
            "mechanical/R-3301",
            "mechanical/C-4301",
        ),
        formula=_formula,
    )
)
