"""mechanical/R-4404 — Axial force ratio and ties of specially shaped columns (JGJ 149)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
)
from ._shaped import SCOPE_SHAPED, jgj149

CALC_ID = "mechanical/R-4404"
# Table 6.2.2, grades one to four
LIMITS = {
    ("frame", "l"): (None, 0.50, 0.60, 0.70),
    ("frame", "t"): (None, 0.55, 0.65, 0.75),
    ("frame", "cross"): (None, 0.60, 0.70, 0.80),
    ("frame_wall", "l"): (0.40, 0.55, 0.65, 0.75),
    ("frame_wall", "t"): (0.45, 0.60, 0.70, 0.80),
    ("frame_wall", "cross"): (0.50, 0.65, 0.75, 0.85),
}
LEAST = (1.0, 0.8, 0.6, 0.5)  # percent, 6.2.9


def _formula(v, ctx):
    order = ("one", "two", "three", "four").index(v["seismic_grade"])
    shape = "l" if v["shape"] == "z" else v["shape"]
    limit = LIMITS[v["system"], shape][order]
    if limit is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: JGJ 149 has no limit for a pure frame of grade one.",
            hint="Use a frame with shear walls.",
        )
    slope = v["shear_ratio"]
    short = slope is not None and slope <= 2.0
    if slope is not None and slope < 1.5 * (1.0 - 1e-9):
        ctx.warn("short_column", "The shear span ratio should be 1.5 at least with earthquakes (6.2.1).")
    if short:
        limit -= 0.05
    if v["hidden_columns"] == "yes":
        limit += 0.10 if shape != "l" and order < 2 else 0.05
    if v["steel"] == "HRB500":
        limit -= 0.05
    fc = CONCRETE[v["concrete"]][0]
    ratio = 1000.0 * v["force"] / (fc * v["area"])
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn(
            "ratio_too_high", "The axial force ratio is above the limit. Use a larger section or stronger concrete."
        )
    least = max(LEAST[order], 1.2 if short else 0.0)
    result = {
        "axial_ratio": ratio,
        "limit": limit,
        "utilization": 100.0 * ratio / limit,
        "largest_force": limit * fc * v["area"] / 1000.0,
        "least_ratio": least,
    }
    if v["tie_value"] is not None:
        strong = max(fc, CONCRETE["C35"][0])
        fyv = STEEL[v["stirrup_steel"]][1]
        by_value = 100.0 * v["tie_value"] * strong / fyv
        needed = max(by_value, least)
        result.update({"ratio_by_value": by_value, "needed_ratio": needed})
        if v["tie_ratio"] is not None:
            result["tie_utilization"] = 100.0 * needed / v["tie_ratio"]
            result["real_value"] = v["tie_ratio"] / 100.0 * fyv / strong
            if v["tie_ratio"] < needed * (1.0 - 1e-9):
                ctx.warn("too_few_ties", "The ties are below the volume ratio that is needed.")
    elif v["tie_ratio"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of the ties needs tie_value.",
            hint="Read λ_v,min from Table 6.2.9 of JGJ 149 for this axial force ratio.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Axial force ratio and ties of specially shaped columns (JGJ 149)",
        version="1.0.0",
        summary="Checks the axial force ratio of an L-, T-, cross- or Z-shaped column against its limit for the seismic grade and the frame, and finds the volume of ties that its end zones need, to JGJ 149.",
        keywords=(
            "specially shaped column",
            "axial force ratio",
            "volume ratio of ties",
            "confinement",
            "seismic grade",
            "hidden column",
            "异形柱",
            "轴压比限值",
            "配箍特征值",
            "体积配箍率",
            "暗柱",
            "JGJ 149",
        ),
        inputs=(
            Param("shape", "Shape of the section.", kind="choice", choices=("l", "t", "cross", "z")),
            Param(
                "system",
                "frame: a pure frame. frame_wall: a frame with shear walls.",
                kind="choice",
                choices=("frame", "frame_wall"),
            ),
            GRADES,
            positive("force", "Axial force with an earthquake, design value.", "kN", "N"),
            positive("area", "Area of the whole section.", "mm**2", "A"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "hidden_columns",
                "yes: the ends of the limbs have hidden columns with extra bars and ties.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="limbs without hidden columns",
            ),
            positive(
                "shear_ratio", "Shear span ratio of the column. At 2 or below the rules are stricter.", "1", "λ", False
            ),
            Param(
                "tie_value",
                "Least characteristic value of the ties from Table 6.2.9 of JGJ 149 for this shape, grade and axial force ratio.",
                unit="1",
                symbol="λ_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.3,
            ),
            STIRRUP_STEEL,
            positive("tie_ratio", "Volume ratio of the ties that are planned.", "percent", "ρ_v", False),
        ),
        outputs=(
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
            Output("limit", "Limit of the ratio.", "1", "μ_lim"),
            Output("utilization", "Ratio over limit.", "percent", "η"),
            Output("largest_force", "Axial force at the limit.", "kN", "N_max"),
            Output("least_ratio", "Least volume ratio of the ties for the grade.", "percent", "ρ_min"),
            Output("ratio_by_value", "Volume ratio from the characteristic value.", "percent", "ρ_λ"),
            Output("needed_ratio", "Volume ratio of the ties that is needed.", "percent", "ρ_n"),
            Output("tie_utilization", "Needed over planned ratio.", "percent", "η_v"),
            Output("real_value", "Characteristic value of the planned ties.", "1", "λ_r"),
        ),
        formulas=(
            "μ_N = N/(f_c·A) ≤ μ_lim",
            "Frame, grades two to four: μ_lim = 0.50, 0.60, 0.70 (L, Z); 0.55, 0.65, 0.75 (T); 0.60, 0.70, 0.80 (cross)",
            "Frame with walls, grades one to four: 0.40, 0.55, 0.65, 0.75 (L, Z); 0.45, 0.60, 0.70, 0.80 (T); 0.50, 0.65, 0.75, 0.85 (cross)",
            "−0.05 for λ ≤ 2 and for HRB500 bars; hidden columns +0.05, for T and cross of grades one and two +0.10",
            "ρ_n = max(λ_v·f_c/f_yv, ρ_min), f_c of C35 at least",
            "ρ_min = 1.0, 0.8, 0.6, 0.5 % for grades one to four, 1.2 % if λ ≤ 2",
        ),
        assumptions=(
            "The volume ratio of the ties counts the concrete inside them once and leaves out the parts where ties overlap.",
        ),
        limitations=(
            SCOPE_SHAPED,
            "The table of the least characteristic values (6.2.9) is not stored here. Read it from the code and enter tie_value.",
            "With hidden columns read the table at the axial force ratio itself, and do not count the extra ties of the hidden columns (6.2.9).",
            "Spacing and diameter of the ties have their own limits (GB 55008).",
        ),
        sources=(
            jgj149("6.2.1, 6.2.2 and 6.2.9", "Limit of the axial force ratio and volume of the ties."),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-4304",
            "mechanical/R-4306",
            "mechanical/R-4403",
        ),
        formula=_formula,
    )
)
