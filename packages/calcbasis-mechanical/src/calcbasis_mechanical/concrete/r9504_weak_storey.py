"""mechanical/R-9504 — Weak storey of a tall concrete building: shear strength against the storey above (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9504"


def _formula(v, ctx):
    columns = (v["column_moment_top"], v["column_moment_bottom"], v["clear_height"])
    from_columns = 0.0
    if any(x is not None for x in columns):
        if None in columns:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the columns need column_moment_top, column_moment_bottom and clear_height.",
                hint="Give all three, or none and put the shear strength in other_strength.",
            )
        from_columns = (columns[0] + columns[1]) / columns[2]
    strength = from_columns + v["other_strength"]
    if strength <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the storey has no strength.",
            hint="Give the moments of the columns, or other_strength.",
        )
    ratio = strength / v["strength_above"]
    usual = v["height_class"] == "a"
    wanted, least = (0.80, 0.65) if usual else (0.75, 0.75)
    weak = ratio < wanted * (1.0 - 1e-9)
    if ratio < least * (1.0 - 1e-9):
        ctx.warn("too_weak", "The storey is weaker than JGJ 3 allows at all. Make it stronger.")
    elif weak:
        ctx.warn("weak_storey", "The storey is a weak storey. Raise its earthquake shear by 1.25, or make it stronger.")
    result = {
        "strength": strength,
        "column_strength": from_columns,
        "strength_ratio": ratio,
        "wanted_ratio": wanted,
        "least_ratio": least,
        "utilization": 100.0 * least / ratio,
        "missing_strength": max(wanted * v["strength_above"] - strength, 0.0),
        "shear_factor": 1.25 if weak else 1.0,
    }
    if v["shear"] is not None:
        result["raised_shear"] = result["shear_factor"] * v["shear"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Weak storey of a tall concrete building: shear strength against the storey above (JGJ 3)",
        version="1.0.0",
        summary="Shear strength of a storey, from its columns, walls and braces, against that of the storey above, the limits, and the higher earthquake shear of a weak storey, to JGJ 3, 3.5.3 and 3.5.8.",
        keywords=(
            "weak storey",
            "storey shear strength",
            "vertical irregularity",
            "tall building",
            "JGJ 3",
            "楼层受剪承载力比",
            "薄弱层",
            "受剪承载力突变",
        ),
        inputs=(
            positive("strength_above", "Shear strength of the next storey above, in the same direction.", "kN", "Q_1"),
            positive(
                "column_moment_top",
                "Sum of the bending strengths at the tops of all columns, with the bars as built.",
                "kN*m",
                "M_t",
                False,
            ),
            positive(
                "column_moment_bottom", "Sum of the bending strengths at the feet of all columns.", "kN*m", "M_b", False
            ),
            positive("clear_height", "Clear height of the columns.", "m", "H_n", False),
            zero(
                "other_strength",
                "Shear strength of walls and braces, and of columns that fail in shear first.",
                "kN",
                "Q_w",
                "columns only",
            ),
            positive("shear", "Earthquake shear force of the storey, characteristic value.", "kN", "V_i", False),
            Param(
                "height_class",
                "Height class of JGJ 3: a for usual heights, b for taller, mixed and complex buildings.",
                kind="choice",
                choices=("a", "b"),
                default="a",
                default_reason="usual heights",
            ),
        ),
        outputs=(
            Output("strength_ratio", "Strength of the storey over that of the next one.", "1", "ξ"),
            Output("wanted_ratio", "Ratio below which the storey is a weak storey.", "1", "ξ_1"),
            Output("least_ratio", "Least ratio that is allowed.", "1", "ξ_2"),
            Output("utilization", "Least ratio against the ratio.", "percent", "η"),
            Output("strength", "Shear strength of the storey.", "kN", "Q_i"),
            Output("column_strength", "Part of the columns.", "kN", "Q_c"),
            Output("missing_strength", "Strength to add so that the storey is not weak.", "kN", "Δ Q"),
            Output("shear_factor", "Factor for the earthquake shear of the storey.", "1", "k"),
            Output("raised_shear", "Shear force with this factor.", "kN", "V_d"),
        ),
        formulas=(
            "Q_i = (M_t + M_b)/H_n + Q_w",
            "ξ = Q_i/Q_1",
            "Class a: ξ_1 = 0.80, ξ_2 = 0.65",
            "Class b: ξ_1 = ξ_2 = 0.75",
            "k = 1.25 if ξ < ξ_1, otherwise 1, V_d = k·V_i",
        ),
        assumptions=(
            "The columns yield at both ends at the same time. Their shear strength follows from the two moments.",
        ),
        limitations=(
            SCOPE_WALL,
            "A column counts with its shear strength if that is smaller than the value from its moments. Put such columns into other_strength.",
            "Braces under compression may buckle; count only what they keep.",
            "A storey should not be soft and weak at the same time (3.5.7, mechanical/R-9503).",
        ),
        sources=(
            jgj3("3.5.3, 3.5.8", "Strength of a storey against the next one, and the factor for a weak storey."),
            statics,
        ),
        related=(
            "mechanical/R-9503",
            "mechanical/R-9501",
            "mechanical/R-4301",
        ),
        formula=_formula,
    )
)
