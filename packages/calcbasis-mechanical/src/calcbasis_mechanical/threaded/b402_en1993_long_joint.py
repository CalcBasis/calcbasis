"""mechanical/B-402 — reduction factor for long bolted joints, EN 1993-1-8 3.8."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1993 import EN_1993_1_8_2005

CALC_ID = "mechanical/B-402"


def _formula(v, ctx):
    lj, d = v["joint_length"], v["bolt_diameter"]
    raw = 1.0 - (lj - 15.0 * d) / (200.0 * d)
    beta = min(1.0, max(0.75, raw))
    if lj <= 15.0 * d:
        ctx.warn("not_long", "The joint is not longer than 15 d: no reduction.")
    if raw < 0.75:
        ctx.warn("lower_limit", "The factor is at its lower limit of 0.75.")
    out = {"length_ratio": lj / d, "reduction_factor": beta}
    r = v["shear_resistance"]
    if r is not None:
        out["reduced_resistance"] = beta * r
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Long joint reduction factor (EN 1993-1-8)",
        version="1.0.0",
        summary=(
            "Works out the reduction factor β_Lf = 1 - (L_j - 15 d)/(200 d), between 0.75 and 1, on the shear "
            "resistance of all bolts of a joint whose length L_j between the first and last fastener in the "
            "force direction exceeds 15 d (EN 1993-1-8 3.8), and the reduced resistance if given."
        ),
        keywords=("long joint", "β_Lf", "EN 1993-1-8", "Eurocode 3", "长接头", "折减系数"),
        inputs=(
            Param(
                "joint_length",
                "Distance L_j between the centres of the end bolts in the force direction.",
                unit="mm",
                symbol="L_j",
                hard_min=0.0,
            ),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                metric_thread=True,
            ),
            Param(
                "shear_resistance",
                "Shear resistance of one bolt F_v,Rd, to be reduced. Optional.",
                unit="kN",
                symbol="F_v,Rd",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("length_ratio", "L_j / d.", "1", "L_j/d", intermediate=True),
            Output("reduction_factor", "Long joint reduction factor β_Lf.", "1", "β_Lf"),
            Output("reduced_resistance", "β_Lf F_v,Rd.", "kN", "β_Lf F_v,Rd"),
        ),
        formulas=("β_Lf = 1 - (L_j - 15 d)/(200 d), 0.75 ≤ β_Lf ≤ 1",),
        assumptions=("Shear force transferred along the joint length, bolts in a line in the force direction.",),
        limitations=(
            "Does not apply where the force is spread evenly along the joint, for example a beam web to flange "
            "shear connection.",
            "Written from EN 1993-1-8:2005.",
        ),
        sources=(EN_1993_1_8_2005,),
        related=("mechanical/B-19", "mechanical/B-21", "mechanical/B-25"),
        formula=_formula,
    )
)
