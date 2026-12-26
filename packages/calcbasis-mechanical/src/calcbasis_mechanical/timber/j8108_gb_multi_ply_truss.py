"""mechanical/J-8108 — nails between the plies of a multi-ply timber truss (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-8108"


def _formula(v, ctx):
    plies = v["plies"]
    passed = v["load"] * (plies - 1.0) / plies
    force = passed * v["nail_spacing"] / 1000.0 / v["nail_rows"]
    if force > v["nail_capacity"] * (1.0 + 1e-9):
        ctx.warn("overloaded", "The nails are not strong enough. Set them closer or in more rows.")
    return {
        "utilization": force / v["nail_capacity"],
        "ply_load": v["load"] / plies,
        "nail_force": force,
        "largest_spacing": 1000.0 * v["nail_capacity"] * v["nail_rows"] / passed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nails between the plies of a multi-ply timber truss (GB 50005)",
        version="1.0.0",
        summary="Force on the nails that join several equal trusses side by side when the load hangs on the outer one, and the largest spacing of the nails.",
        keywords=(
            "multi-ply truss",
            "girder truss",
            "ply to ply nailing",
            "组合桁架",
            "多榀桁架",
            "钉连接",
            "钉间距",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("plies", "Number of trusses side by side.", symbol="n", hard_min=2.0, hard_max=6.0, whole=True),
            Param(
                "load",
                "Even design load on the group of trusses.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail_spacing",
                "Spacing of the nails along the chord.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail_rows",
                "Rows of nails in the chord.",
                symbol="n_r",
                required=False,
                default=1.0,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "nail_capacity",
                "Design shear capacity of one nail, from mechanical/J-7004.",
                unit="kN",
                symbol="N_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("ply_load", "Load that each truss carries.", "kN/m", "q_1"),
            Output("nail_force", "Force on one nail.", "kN", "F_n"),
            Output("largest_spacing", "Largest spacing of the nails.", "mm", "s_max"),
        ),
        formulas=(
            "q_1 = q/n",
            "F_n = q·((n - 1)/n)·(s/n_r) ≤ N_v",
            "s_max = N_v·n_r·n/(q·(n - 1))",
        ),
        assumptions=(
            "All trusses are alike and carry the same share.",
            "The whole load comes in on one side, so the first joint passes on all but one share.",
        ),
        limitations=(
            GB_SCOPE,
            "Meet the least distances of nails (mechanical/J-7009).",
            "With loads on both sides the nails carry less; the equation stays on the safe side.",
            "Loads from single hangers need bolts or nails close to the hanger as well.",
        ),
        sources=(gb50005("9.4.9", "Equation 9.4.9 and equal shares of the trusses."),),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7009",
            "mechanical/J-8101",
        ),
        formula=_formula,
    )
)
