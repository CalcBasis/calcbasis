"""mechanical/R-4302 — Design shear force of a frame column in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    GRADES,
    SCOPE,
    gb50010,
)
from ._column import (
    CORNER,
    INTENSITY,
    REAL,
    SYSTEM,
    strict_frame,
)

CALC_ID = "mechanical/R-4302"
FACTOR = {
    "frame": {"two": 1.3, "three": 1.2, "four": 1.1},
    "other": {"one": 1.4, "two": 1.2, "three": 1.1, "four": 1.1},
}


def _formula(v, ctx):
    strict = strict_frame(v)
    names = ("real_top_moment", "real_bottom_moment") if strict else ("top_moment", "bottom_moment")
    if any(v[name] is None for name in names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this case needs {names[0]} and {names[1]}.",
            hint=REAL
            if strict
            else "Take the design moments of both ends from R-4301, before the factor for corner columns.",
        )
    total = v[names[0]] + v[names[1]]
    factor = 1.2 if strict else FACTOR[v["system"]][v["seismic_grade"]]
    corner = 1.1 if v["corner"] == "yes" else 1.0
    shear = factor * total / v["clear_height"]
    if v["combined_shear"] is not None and v["combined_shear"] > shear:
        ctx.warn(
            "combination_governs", "The load combination gives more shear than this rule. The larger value is used."
        )
        shear = v["combined_shear"]
    return {"design_shear": corner * shear, "moment_sum": total, "factor": factor, "corner_factor": corner}


register(
    Calculation(
        id=CALC_ID,
        name="Design shear force of a frame column in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Shear force for which a concrete frame column is designed in an earthquake, so that it bends before it fails in shear, to GB/T 50010, 11.4.3 and 11.4.5.",
        keywords=(
            "capacity design",
            "column shear force",
            "strong shear weak bending",
            "强剪弱弯",
            "柱剪力设计值",
            "柱剪力增大系数",
            "角柱",
            "框架柱抗震",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            SYSTEM,
            INTENSITY,
            positive("clear_height", "Clear height of the column.", "m", "H_n"),
            not_negative(
                "top_moment",
                "Design moment at the top, raised by R-4301, for the sense that gives the larger sum.",
                "kN*m",
                "M_t",
                False,
            ),
            not_negative(
                "bottom_moment",
                "Design moment at the bottom, raised by R-4301, turning the same way.",
                "kN*m",
                "M_b",
                False,
            ),
            not_negative(
                "real_top_moment",
                "Real strength in bending at the top, for grade one in a frame structure or at intensity 9.",
                "kN*m",
                "M_tua",
                False,
            ),
            not_negative("real_bottom_moment", "Real strength in bending at the bottom.", "kN*m", "M_bua", False),
            not_negative(
                "combined_shear", "Shear force of the load combination with the earthquake.", "kN", "V_E", False
            ),
            CORNER,
        ),
        outputs=(
            Output("design_shear", "Design shear force of the column.", "kN", "V_d"),
            Output("moment_sum", "Sum of the end moments that is used.", "kN*m", "M_s"),
            Output("factor", "Factor of the code.", "1", "η_v"),
            Output("corner_factor", "Factor for corner columns.", "1", "k_c"),
        ),
        formulas=(
            "V_d = k_c·η_v·M_s/H_n, M_s = M_t + M_b, V_d ≥ k_c·V_E",
            "frames alone: η_v = 1.3, 1.2, 1.1 for grades two, three, four",
            "frames with walls: η_v = 1.4, 1.2, 1.1, 1.1 for grades one to four",
            "grade one in a frame structure or at intensity 9: η_v = 1.2, M_s = M_tua + M_bua",
            "k_c = 1.1 for corner columns, else 1.0",
        ),
        assumptions=("Both end moments turn the column the same way, so they add up.",),
        limitations=(
            SCOPE,
            "The real strength in bending uses the real bars, characteristic strengths and the factor γ_RE.",
            "Transfer columns have further rules (11.4.4).",
        ),
        sources=(gb50010("11.4.3, 11.4.5", "Shear force from the end moments and factor for corner columns."),),
        related=(
            "mechanical/R-4301",
            "mechanical/R-4303",
            "mechanical/L-8116",
        ),
        formula=_formula,
    )
)
