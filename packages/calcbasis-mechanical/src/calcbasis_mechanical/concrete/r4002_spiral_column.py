"""mechanical/R-4002 — Round column with a spiral under an axial force (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    above_c50,
    gb50010,
)
from ._column import (
    AXIAL,
    BAR_GRADE,
    least_total,
    round_stability,
)

CALC_ID = "mechanical/R-4002"


def _formula(v, ctx):
    d, core_d, grade, steel = v["diameter"], v["core_diameter"], v["concrete"], v["steel"]
    if core_d >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: core_diameter must be below diameter.",
            hint="It is measured between the inner faces of the spiral.",
        )
    fc = CONCRETE[grade][0]
    fy, fyv = min(STEEL[steel][1], 400.0), STEEL[v["spiral_steel"]][1]
    slenderness = v["effective_length"] * 1000.0 / d
    factor = round_stability(slenderness)
    if factor is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a slenderness of {slenderness:.4g} is above Table 6.2.15.",
            hint="Use a larger section.",
        )
    gross, inside, bars = math.pi * d**2 / 4.0, math.pi * core_d**2 / 4.0, v["steel_area"]
    plain = 0.9 * factor * (fc * (gross - bars if bars > 0.03 * gross else gross) + fy * bars)
    alpha = above_c50(grade, 1.0, 0.85)
    wire = math.pi * v["spiral_diameter"] ** 2 / 4.0
    turned = math.pi * core_d * wire / v["pitch"]
    raised = 0.9 * (fc * inside + fy * bars + 2.0 * alpha * fyv * turned)
    force = v["force"] * 1000.0
    result = {
        "tied_capacity": plain / 1000.0,
        "spiral_capacity": raised / 1000.0,
        "turned_steel": turned,
        "slenderness": slenderness,
        "steel_share": turned / bars,
        "confinement": alpha,
        "largest_pitch": max(min(80.0, core_d / 5.0), 0.0),
    }
    counts = 1.0
    if slenderness > 12.0:
        ctx.warn("too_slender", "Above l_0/d = 12 the spiral does not count.")
        counts = 0.0
    if turned < 0.25 * bars * (1.0 - 1e-12):
        ctx.warn("weak_spiral", "The spiral is below a quarter of the bars along the column and does not count.")
        counts = 0.0
    if raised < plain:
        counts = 0.0
    capacity = min(raised, 1.5 * plain) if counts else plain
    if counts and raised > 1.5 * plain:
        ctx.warn(
            "cover_spalls",
            "The strength is held at 1.5 times that of a column with ties, so that the cover does not fall off in use.",
        )
    if v["pitch"] > result["largest_pitch"] * (1.0 + 1e-9) or v["pitch"] < 40.0:
        ctx.warn("pitch", f"The pitch should lie between 40 mm and {result['largest_pitch']:.4g} mm (9.3.2).")
    if bars < least_total(grade, steel) * gross * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The bars along the column are below the least steel (Table 8.5.1).")
    needed = (force / 0.9 - fc * inside - fy * bars) / (2.0 * alpha * fyv)
    if needed > 0.0:
        result["needed_pitch"] = math.pi * core_d * wire / needed
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is above the strength of the column.")
    result.update({"capacity": capacity / 1000.0, "utilization": 100.0 * force / capacity, "spiral_counts": counts})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Round column with a spiral under an axial force (GB/T 50010)",
        version="1.0.1",
        summary="Strength of a round concrete column with a spiral or welded hoops, and the pitch that a force needs, to GB/T 50010, 6.2.16.",
        keywords=(
            "spiral column",
            "confined concrete",
            "hoops",
            "helical reinforcement",
            "螺旋箍筋柱",
            "间接钢筋",
            "焊接环筋",
            "约束混凝土",
            "核心截面",
            "GB 50010",
        ),
        inputs=(
            AXIAL,
            positive("diameter", "Diameter of the column.", "mm", "d"),
            positive("core_diameter", "Diameter of the core between the inner faces of the spiral.", "mm", "d_cor"),
            positive("effective_length", "Effective length of the column, from R-4003.", "m", "l_0"),
            CONCRETE_GRADE,
            BAR_GRADE,
            positive("steel_area", "Area of all bars along the column.", "mm**2", "A'_s"),
            Param(
                "spiral_steel",
                "Grade of the spiral.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("spiral_diameter", "Diameter of the spiral bar.", "mm", "d_v"),
            positive("pitch", "Pitch of the spiral or spacing of the hoops.", "mm", "s"),
        ),
        outputs=(
            Output("capacity", "Strength of the column that counts.", "kN", "N_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("spiral_capacity", "Strength with the spiral, before its limits.", "kN", "N_s"),
            Output("tied_capacity", "Strength as a column with ordinary ties.", "kN", "N_t"),
            Output("spiral_counts", "1 if the spiral counts, 0 if not.", "1", "k_s"),
            Output("needed_pitch", "Pitch at which the strength with the spiral equals the force.", "mm", "s_n"),
            Output("turned_steel", "Spiral as an equal area of bars along the column.", "mm**2", "A_ss0"),
            Output("steel_share", "This area over the bars along the column, at least 0.25.", "1", "r_s"),
            Output("largest_pitch", "Largest pitch of the code.", "mm", "s_max"),
            Output("slenderness", "Effective length over diameter.", "1", "r_l"),
            Output("confinement", "Factor for strong concrete.", "1", "α"),
        ),
        formulas=(
            "N_s = 0.9·(f_c·A_cor + f'_y·A'_s + 2·α·f_yv·A_ss0)",
            "A_ss0 = π·d_cor·A_ss1/s, A_ss1 = π·d_v²/4, A_cor = π·d_cor²/4",
            "N_t = 0.9·φ·(f_c·A + f'_y·A'_s), above 3 % of bars A − A'_s in place of A",
            "N_u = min(N_s, 1.5·N_t); N_u = N_t if r_l = l_0/d > 12, r_s = A_ss0/A'_s < 0.25 or N_s < N_t",
            "α = 1.0 up to C50, 0.85 for C80, linear between",
            "s_n = π·d_cor·A_ss1/A_n, A_n = (N/0.9 − f_c·A_cor − f'_y·A'_s)/(2·α·f_yv)",
            "s_max = min(80 mm, d_cor/5)",
        ),
        assumptions=("The spiral holds the core together like a tube. The cover outside the spiral is lost.",),
        limitations=(
            SCOPE,
            "The force acts in the middle.",
            "HRB500 bars along the column count with 400 MPa, but a spiral counts with its full strength (4.2.3).",
        ),
        sources=(
            gb50010("6.2.16", "Strength with a spiral and the cases in which it does not count."),
            gb50010("6.2.15, 9.3.2", "Strength with ties and pitch of the spiral."),
        ),
        related=(
            "mechanical/R-4001",
            "mechanical/R-4003",
        ),
        formula=_formula,
    )
)
