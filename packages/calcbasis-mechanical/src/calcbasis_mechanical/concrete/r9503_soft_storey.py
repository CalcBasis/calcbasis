"""mechanical/R-9503 — Soft storey of a tall concrete building: stiffness against the storeys above (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9503"


def _formula(v, ctx):
    frame = v["system"] == "frame"
    here = v["shear"] / v["drift"]
    above = v["shear_above"] / v["drift_above"]
    plain = here / above
    result = {"storey_stiffness": here, "stiffness_above": above}
    if frame:
        ratio, limit = plain, 0.7
        more = [v[n] for n in ("shear_second", "drift_second", "shear_third", "drift_third")]
        if any(x is not None for x in more):
            if None in more:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the average needs shear and drift of the second and the third storey above.",
                    hint="Give all four values or none.",
                )
            mean = (above + more[0] / more[1] + more[2] / more[3]) / 3.0
            result["average_ratio"] = here / mean
    else:
        low, high = v["storey_height"], v["height_above"]
        if low is None or high is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a building with walls also needs storey_height and height_above.",
                hint="The ratio is corrected with the two storey heights.",
            )
        ratio = plain * low / high
        limit = 1.1 if low > 1.5 * high * (1.0 + 1e-9) else 0.9
        if v["fixed_base"] == "yes":
            limit = 1.5
    soft = ratio < limit * (1.0 - 1e-9) or result.get("average_ratio", 1.0) < 0.8 * (1.0 - 1e-9)
    factor = 1.25 if soft else 1.0
    if soft:
        ctx.warn(
            "soft_storey", "The storey is softer than JGJ 3 wants. Stiffen it, or raise its earthquake shear by 1.25."
        )
    use = 100.0 * limit / ratio
    if "average_ratio" in result:
        use = max(use, 80.0 / result["average_ratio"])
    result.update(
        {
            "stiffness_ratio": ratio,
            "ratio_limit": limit,
            "utilization": use,
            "shear_factor": factor,
            "raised_shear": factor * v["shear"],
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soft storey of a tall concrete building: stiffness against the storeys above (JGJ 3)",
        version="1.0.0",
        summary="Lateral stiffness of a storey against the storey above and, for frames, against the average of three storeys above, the limits, and the higher earthquake shear of a soft storey, to JGJ 3, 3.5.2 and 3.5.8.",
        keywords=(
            "soft storey",
            "storey stiffness ratio",
            "vertical irregularity",
            "tall building",
            "JGJ 3",
            "侧向刚度比",
            "软弱层",
            "薄弱层",
            "竖向不规则",
        ),
        inputs=(
            Param(
                "system",
                "frame for a frame without walls, walls for buildings with walls or tubes.",
                kind="choice",
                choices=("frame", "walls"),
            ),
            positive("shear", "Earthquake shear force of the storey, characteristic value.", "kN", "V_i"),
            positive("drift", "Its storey drift under these forces.", "mm", "Δ_i"),
            positive("shear_above", "Shear force of the next storey above.", "kN", "V_1"),
            positive("drift_above", "Its storey drift.", "mm", "Δ_1"),
            positive("shear_second", "Shear force of the second storey above, for frames.", "kN", "V_2", False),
            positive("drift_second", "Its storey drift.", "mm", "Δ_2", False),
            positive("shear_third", "Shear force of the third storey above, for frames.", "kN", "V_3", False),
            positive("drift_third", "Its storey drift.", "mm", "Δ_3", False),
            positive("storey_height", "Height of the storey, for buildings with walls.", "m", "h_i", False),
            positive("height_above", "Height of the next storey above.", "m", "h_1", False),
            Param(
                "fixed_base",
                "Is this the lowest storey, on the fixed base? Only counts for buildings with walls.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a storey further up",
            ),
        ),
        outputs=(
            Output("stiffness_ratio", "Stiffness of the storey over that of the next one.", "1", "γ"),
            Output("ratio_limit", "Least ratio.", "1", "γ_l"),
            Output("average_ratio", "Stiffness over the average of three storeys above. At least 0.8.", "1", "γ_3"),
            Output("utilization", "Limit against the ratio, the worse one.", "percent", "η"),
            Output("shear_factor", "Factor for the earthquake shear of the storey.", "1", "k"),
            Output("raised_shear", "Shear force with this factor.", "kN", "V_d"),
            Output("storey_stiffness", "Stiffness of the storey.", "kN/mm", "K_i"),
            Output("stiffness_above", "Stiffness of the next storey.", "kN/mm", "K_1"),
        ),
        formulas=(
            "K = V/Δ",
            "Frame: γ = K_i/K_1 ≥ 0.7, γ_3 = 3·K_i/(K_1 + K_2 + K_3) ≥ 0.8",
            "With walls: γ = K_i/K_1·h_i/h_1 ≥ 0.9",
            "With walls: at least 1.1 if h_i > 1.5·h_1, and at least 1.5 for the lowest storey on a fixed base",
            "k = 1.25 for a soft storey, otherwise 1, V_d = k·V_i",
        ),
        assumptions=("Shear forces and drifts belong to the same load case and direction.",),
        limitations=(
            SCOPE_WALL,
            "A storey that is weak in shear strength (mechanical/R-9504) or where columns or walls end also gets the factor 1.25.",
            "The least earthquake shear of the code must also hold after the factor.",
            "A storey should not be soft and weak at the same time (3.5.7).",
            "Transfer storeys have their own rules in annex E of JGJ 3.",
        ),
        sources=(jgj3("3.5.2, 3.5.8", "Stiffness ratios and the factor for a soft storey."),),
        related=(
            "mechanical/R-9504",
            "mechanical/R-9501",
            "mechanical/R-5301",
        ),
        formula=_formula,
    )
)
