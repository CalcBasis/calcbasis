"""mechanical/A-1501 — width-to-thickness limit of aluminium plates in compression (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, HARDENING, PROOF, gb50429
from ._plates import BUCKLING, PLATE, STIFFENER, THICKNESS, WELDED, WIDTH, base_factor, limit

CALC_ID = "mechanical/A-1501"


def _formula(v, ctx):
    factor = v["buckling_factor"] or base_factor(v["plate"])
    most = limit(v["plate"], v["hardening"], v["welded"], v["proof_strength"], v["stiffener_factor"], factor)
    ratio = v["width"] / v["thickness"]
    if ratio > most * (1.0 + EPS):
        ctx.warn(
            "not_fully_effective",
            f"b/t = {ratio:.1f} is above {most:.1f}: the plate buckles locally. Use the effective thickness (A-1601).",
        )
    return {
        "utilization": ratio / most,
        "ratio": ratio,
        "ratio_limit": most,
        "needed_thickness": v["width"] / most,
        "strength_factor": (240.0 / v["proof_strength"]) ** 0.5,
        "relative_buckling_factor": factor / base_factor(v["plate"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Width-to-thickness limit of aluminium plates (GB 50429)",
        version="1.0.0",
        summary=(
            "Largest width-to-thickness ratio at which a flange or web plate of an aluminium section in compression "
            "is fully effective by GB 50429-2007, and the thickness needed for that."
        ),
        keywords=(
            "aluminium width to thickness ratio",
            "aluminum local buckling limit b/t",
            "fully effective plate aluminium",
            "铝合金 宽厚比限值",
            "铝合金板件 全截面有效",
            "铝型材 翼缘 腹板 宽厚比",
        ),
        inputs=(PLATE, HARDENING, WELDED, PROOF, WIDTH, THICKNESS, STIFFENER, BUCKLING),
        outputs=(
            Output("utilization", "Ratio over its limit; at most 1 for a fully effective plate.", "1", "U"),
            Output("ratio", "Width-to-thickness ratio.", "1", "β"),
            Output("ratio_limit", "Largest ratio of a fully effective plate.", "1", "β_lim"),
            Output("needed_thickness", "Thickness for a fully effective plate.", "mm", "t_min"),
            Output("strength_factor", "Factor for the proof strength.", "1", "ε", intermediate=True),
            Output("relative_buckling_factor", "k over its value for even compression.", "1", "k_r", intermediate=True),
        ),
        formulas=(
            "β = b/t, β_lim = β_0·ε·√(η_s·k_r), t_min = b/β_lim",
            "ε = √(240 MPa/f_02), k_r = k/k_0, k_0 = 4 (both edges held) or 0.425 (one edge held)",
            "both edges held: β_0 = 21.5 weak, 17 strong hardening; welded 17 and 15",
            "one edge held: β_0 = 6 weak, 5 strong hardening; welded 5 and 4",
        ),
        assumptions=("Even compression if no buckling factor is given.",),
        limitations=(
            GB_NOTE,
            "Round tubes have a limit of their own (A-1502).",
            "Plates with ribs or a lip also need a check of the parts between them and of the ribs.",
        ),
        sources=(
            gb50429("5.2.1, 5.2.2 and table 5.2.1-1", "Limits, net width, factors for strength, ribs and stress."),
        ),
        related=("mechanical/A-1502", "mechanical/A-1601", "mechanical/A-1602"),
        formula=_formula,
    )
)
