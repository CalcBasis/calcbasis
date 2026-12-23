"""mechanical/A-4403 — initial sway and bow of aluminium frames (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EN_NOTE, EPS, between, choice, en1999, load, need, positive

CALC_ID = "mechanical/A-4403"
BOW = {("A", "elastic"): 300.0, ("A", "plastic"): 250.0, ("B", "elastic"): 200.0, ("B", "plastic"): 150.0}  # table 5.1


def _formula(v, ctx):
    height, length = v["height"], v["member_length"]
    tall = between(2.0 / sqrt(height), 2.0 / 3.0, 1.0)
    row = sqrt(0.5 * (1.0 + 1.0 / v["columns"]))
    sway = tall * row / 200.0
    bow = length / BOW[v["buckling_class"], v["analysis"]]
    out = {"sway": sway, "bow": bow, "height_factor": tall, "column_factor": row}
    force = v["force"]
    if force is not None:
        out["sway_force"] = sway * force
        out["bow_load"] = 8.0 * force * bow / length**2 * 1.0e3
        out["bow_end_force"] = 4.0 * force * bow / length
    if v["horizontal_load"] is not None:
        across = v["horizontal_load"] / need(v, "vertical_load", "The check of the horizontal load")
        out["load_ratio"] = across
        out["sway_ignorable"] = 1.0 if across >= 0.15 * (1.0 - EPS) else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Initial sway and bow of aluminium frames (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Out-of-plumb of the columns and bow of the members for the analysis of an aluminium frame by "
            "Eurocode 9, and the horizontal forces that stand for them."
        ),
        keywords=(
            "initial sway imperfection aluminium frame",
            "bow imperfection e0 L aluminum buckling class",
            "equivalent horizontal force EN 1999 5.3.2",
            "铝合金框架 初始缺陷 初倾",
            "欧标 铝合金 初弯曲 等效水平力",
        ),
        inputs=(
            positive("height", "Height of the structure.", "m", "h"),
            positive("columns", "Columns in a row that carry at least half the average load.", "1", "m", whole=True),
            positive("member_length", "Length of the member for the bow.", "mm", "L"),
            CLASS,
            choice(
                "analysis",
                "How the frame is analysed.",
                "elastic",
                "plastic",
                default="elastic",
                default_reason="Usual for aluminium.",
            ),
            load("force", "Design compression force in the member.", "kN", "N_Ed", required=False),
            load("horizontal_load", "Total design horizontal load on the building.", "kN", "H_Ed", required=False),
            positive("vertical_load", "Total design vertical load on the building.", "kN", "V_Ed", required=False),
        ),
        outputs=(
            Output("sway", "Initial sway, as a slope.", "1", "φ"),
            Output("bow", "Initial bow at mid-length.", "mm", "e_0"),
            Output("sway_force", "Horizontal force at both ends of the column for the sway.", "kN", "H_φ"),
            Output("bow_load", "Even load along the member for the bow.", "kN/m", "q_0"),
            Output("bow_end_force", "Force at each end that balances this load.", "kN", "H_0"),
            Output("sway_ignorable", "1 if the sway of a building may be ignored, otherwise 0.", "1", "s_φ"),
            Output("height_factor", "Factor for the height.", "1", "α_h"),
            Output("column_factor", "Factor for the number of columns.", "1", "α_m"),
            Output("load_ratio", "Horizontal over vertical load.", "1", "H/V", intermediate=True),
        ),
        formulas=(
            "φ = 1/200·α_h·α_m",
            "α_h = 2/√h (h in m), between 2/3 and 1; α_m = √(0.5·(1 + 1/m))",
            "e_0 = L/300 (class A), L/200 (class B); plastic analysis: L/250, L/150",
            "H_φ = φ·N_Ed, q_0 = 8·N_Ed·e_0/L², H_0 = 4·N_Ed·e_0/L",
            "s_φ = 1 if H_Ed ≥ 0.15·V_Ed",
        ),
        assumptions=("The recommended values of table 5.1; a national annex may set others.",),
        limitations=(
            EN_NOTE,
            "Apply the sway in each direction, one at a time.",
            (
                "The bow is needed in the frame analysis only for slender members with a stiff joint (A-4404); "
                "the member checks contain it otherwise."
            ),
        ),
        sources=(en1999("5.3.2 and table 5.1", "Imperfections for global analysis."),),
        related=(
            "mechanical/A-4404",
            "mechanical/A-4405",
            "mechanical/A-2203",
        ),
        formula=_formula,
    )
)
