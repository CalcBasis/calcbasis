"""mechanical/R-6004 — Least ties in a beam-column joint (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-6004"
# least characteristic value and least ratio by volume in percent
LEAST = {"one": (0.12, 0.6), "two": (0.10, 0.5), "three": (0.08, 0.4)}


def _formula(v, ctx):
    grade, d, ties = v["seismic_grade"], v["bar_diameter"], v["tie_diameter"]
    spacing = min((6.0 if grade == "one" else 8.0) * d, 100.0 if grade in ("one", "two") else 150.0)
    small = 10.0 if grade == "one" else 8.0
    result = {"table_spacing": spacing, "least_diameter": small}
    wide = v["core_width"]
    high = v["core_depth"] if v["core_depth"] is not None else wide
    other = v["legs_depth"] if v["legs_depth"] is not None else v["legs_width"]
    one = math.pi * ties**2 / 4.0 * (v["legs_width"] * wide + other * high) / (wide * high)
    stout = v["shear_span_ratio"] is not None and v["shear_span_ratio"] <= 2.0
    needed = 0.0
    if grade in LEAST:
        value, floor = LEAST[grade]
        fc = max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0])
        by_value = 100.0 * value * fc / STEEL[v["tie_steel"]][1]
        needed = max(by_value, floor)
        result.update({"characteristic": value, "ratio_by_value": by_value, "least_ratio": floor})
        if stout:
            if v["column_ratio"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a column with a shear span ratio up to 2 needs column_ratio.",
                    hint="The larger ratio of the ties at the column ends above and below the joint, from R-4306.",
                )
            needed = max(needed, v["column_ratio"])
        result["needed_ratio"] = needed
    allowed = min(spacing, 100.0 * one / needed) if needed > 0.0 else spacing
    result["largest_spacing"] = allowed
    if ties < small:
        ctx.warn("thin_ties", f"The ties must be at least {small:.0f} mm thick.")
    if v["spacing"] is not None:
        result["tie_ratio"] = 100.0 * one / v["spacing"]
        if v["spacing"] > allowed * (1.0 + 1e-9):
            ctx.warn("ties_too_far", f"The ties may be at most {allowed:.4g} mm apart.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least ties in a beam-column joint (GB/T 50010)",
        version="1.0.0",
        summary="Spacing, diameter and volume of the ties in the core of a concrete frame joint in an earthquake, to GB/T 50010, 11.6.8.",
        keywords=(
            "beam-column joint",
            "joint core",
            "frame joint",
            "joint ties",
            "confinement",
            "volumetric ratio",
            "梁柱节点",
            "节点核心区箍筋",
            "体积配箍率",
            "配箍特征值",
            "节点箍筋间距",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            positive("bar_diameter", "Diameter of the thinnest bar along the column.", "mm", "d"),
            CONCRETE_GRADE,
            Param(
                "tie_steel",
                "Grade of the ties. The full strength counts here.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
            positive("core_width", "Width of the core between the inner faces of the outer tie.", "mm", "b_cor"),
            positive("core_depth", "Depth of the core. Left out: a square.", "mm", "h_cor", False),
            positive("legs_width", "Number of legs that run along the width.", "1", "n_1"),
            positive("legs_depth", "Number of legs that run along the depth. Left out: the same.", "1", "n_2", False),
            positive("spacing", "Spacing of the ties, if it is known.", "mm", "s", False),
            positive("shear_span_ratio", "Shear span ratio of the column. Left out: above 2.", "1", "λ", False),
            positive(
                "column_ratio",
                "Larger ratio by volume of the ties at the column ends above and below, for a shear span ratio up to 2.",
                "percent",
                "ρ_c",
                False,
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest spacing of these ties.", "mm", "s_max"),
            Output("table_spacing", "Largest spacing by the table alone.", "mm", "s_t"),
            Output("least_diameter", "Least diameter of the ties.", "mm", "d_min"),
            Output("needed_ratio", "Least ratio by volume. Not for grade four.", "percent", "ρ_v"),
            Output("tie_ratio", "Ratio of the given ties.", "percent", "ρ_r"),
            Output("characteristic", "Least characteristic value.", "1", "λ_v"),
            Output("ratio_by_value", "Ratio that belongs to it.", "percent", "ρ_1"),
            Output("least_ratio", "Fixed least ratio.", "percent", "ρ_2"),
        ),
        formulas=(
            "s_max = min(s_t, spacing at which ρ_r = ρ_v)",
            "s_t = min(6·d, 100 mm) for one, min(8·d, 100 mm) for two, min(8·d, 150 mm) for three and four",
            "d_min = 10 mm for grade one, 8 mm for the others",
            "ρ_v = max(ρ_1, ρ_2), ρ_1 = λ_v·f_c/f_yv, f_c at least that of C35",
            "λ_v = 0.12, 0.10, 0.08 and ρ_2 = 0.6, 0.5, 0.4 % for grades one to three",
            "λ ≤ 2: ρ_v is not below ρ_c",
            "ρ_r = A_v·(n_1·b_cor + n_2·h_cor)/(b_cor·h_cor·s), A_v = π·d_v²/4",
        ),
        assumptions=("The ties hold the core together while the beam bars pull on it back and forth.",),
        limitations=(
            SCOPE,
            "The code gives no ratio by volume for grade four.",
            "Parts of ties that overlap count once.",
            "Without an earthquake, ties up to 250 mm apart are enough in a joint (9.3.9), and the column rules of R-4005 stay.",
            "f_c for concrete below C35 follows 11.4.17, the rule for column ends.",
        ),
        sources=(
            gb50010("11.6.8, Table 11.4.12-2", "Ties in joints."),
            gb50010("6.6.3, 11.4.17", "Ratio by volume, and the strength of the concrete that counts."),
        ),
        related=(
            "mechanical/R-6002",
            "mechanical/R-4305",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)
