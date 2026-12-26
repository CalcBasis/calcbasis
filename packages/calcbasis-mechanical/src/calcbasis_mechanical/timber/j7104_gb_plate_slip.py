"""mechanical/J-7104 — truss plate: slip of the teeth in service (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-7104"


def _formula(v, ctx):
    capacity = v["slip_strength"] * v["plate_area"] / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The plate slips too much in service.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "required_area": 1000.0 * v["force"] / v["slip_strength"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate: slip of the teeth in service (GB 50005)",
        version="1.0.0",
        summary="Resistance of the teeth of a punched metal plate to slip under the loads of normal use.",
        keywords=(
            "slip",
            "serviceability",
            "板齿抗滑移",
            "正常使用",
            "truss plate",
            "punched metal plate",
            "nail plate",
            "齿板连接",
            "齿板",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "force",
                "Force from the characteristic combination of loads, without partial factors.",
                unit="kN",
                symbol="N_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_area",
                "Contact area of the plate on the member, less the strips at the end and along the edge, counted like the strength for one plate or for the pair.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_strength",
                "Slip strength of the teeth per area for the directions of force, grain and plate.",
                unit="MPa",
                symbol="n_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("capacity", "Resistance to slip.", "kN", "N_s"),
            Output("required_area", "Contact area that the force needs.", "mm**2", "A_n"),
        ),
        formulas=("N_s = n_s·A ≥ N_k",),
        assumptions=("The strips at the end and the edge of the member are already taken off the area.",),
        limitations=(
            GB_SCOPE,
            "The strengths belong to the product. Take them from its maker or from tests to Annex M, for one plate or for the pair, and count the area and the width in the same way.",
            "The plates sit in pairs on both faces, in dry timber.",
        ),
        sources=(gb50005("6.3.3, 6.3.10", "Equation 6.3.10."),),
        related=(
            "mechanical/J-7101",
            "mechanical/J-7102",
        ),
        formula=_formula,
    )
)
