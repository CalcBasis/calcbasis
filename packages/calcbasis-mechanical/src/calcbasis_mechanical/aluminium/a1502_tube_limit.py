"""mechanical/A-1502 — diameter-to-thickness limit of round aluminium tubes (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, HARDENING, PROOF, TUBE, bad, gb50429, positive
from ._plates import WELDED

CALC_ID = "mechanical/A-1502"


def _formula(v, ctx):
    if v["wall_thickness"] >= v["diameter"] / 2.0:
        raise bad("The wall is as thick as the radius of the tube.", "Check diameter and wall_thickness.")
    most = TUBE[v["hardening"]][v["welded"] == "yes"] * 240.0 / v["proof_strength"]
    ratio = v["diameter"] / v["wall_thickness"]
    if ratio > most * (1.0 + EPS):
        ctx.warn("limit_exceeded", f"D/t = {ratio:.1f} is above {most:.1f}. The code does not allow this tube.")
    return {
        "utilization": ratio / most,
        "ratio": ratio,
        "ratio_limit": most,
        "needed_thickness": v["diameter"] / most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Diameter-to-thickness limit of aluminium tubes (GB 50429)",
        version="1.0.0",
        summary=(
            "Largest ratio of outside diameter to wall thickness of a round aluminium tube in compression by "
            "GB 50429-2007, and the smallest wall for a given diameter."
        ),
        keywords=(
            "aluminium tube D/t limit",
            "aluminum round tube local buckling",
            "minimum wall thickness aluminium tube compression",
            "铝合金圆管 径厚比",
            "铝管 局部屈曲 壁厚",
        ),
        inputs=(
            HARDENING,
            WELDED,
            PROOF,
            positive("diameter", "Outside diameter of the tube.", "mm", "D"),
            positive("wall_thickness", "Wall thickness.", "mm", "t"),
        ),
        outputs=(
            Output("utilization", "Ratio over its limit.", "1", "U"),
            Output("ratio", "Diameter-to-thickness ratio.", "1", "β"),
            Output("ratio_limit", "Largest ratio.", "1", "β_lim"),
            Output("needed_thickness", "Smallest wall for this diameter.", "mm", "t_min"),
        ),
        formulas=(
            "β = D/t, β_lim = β_0·240 MPa/f_02, t_min = D/β_lim",
            "β_0 = 50 weak, 35 strong hardening; welded 35 and 25",
        ),
        assumptions=("The tube is in compression over its whole section.",),
        limitations=(GB_NOTE, "The code gives no effective thickness for tubes above the limit."),
        sources=(gb50429("5.2.1 and table 5.2.1-2", "Limits for round tubes."),),
        related=("mechanical/A-1501", "mechanical/A-2102"),
        formula=_formula,
    )
)
