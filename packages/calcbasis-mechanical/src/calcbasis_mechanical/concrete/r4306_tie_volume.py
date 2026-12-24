"""mechanical/R-4306 — Amount of ties by volume at the ends of a frame column (GB/T 50010)."""

from __future__ import annotations

import itertools
import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    STEEL,
    cube,
    gb50010,
)
from ._column import (
    INTENSITY,
)

CALC_ID = "mechanical/R-4306"
STEPS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.05)
# least characteristic value of the ties of Table 11.4.17, for ordinary and crossed ties and for spirals
VALUES = {
    ("one", "ties"): (0.10, 0.11, 0.13, 0.15, 0.17, 0.20, 0.23),
    ("one", "spiral"): (0.08, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21),
    ("two", "ties"): (0.08, 0.09, 0.11, 0.13, 0.15, 0.17, 0.19, 0.22, 0.24),
    ("two", "spiral"): (0.06, 0.07, 0.09, 0.11, 0.13, 0.15, 0.17, 0.20, 0.22),
    ("three", "ties"): (0.06, 0.07, 0.09, 0.11, 0.13, 0.15, 0.17, 0.20, 0.22),
    ("three", "spiral"): (0.05, 0.06, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.20),
}
FLOOR = {"one": 0.8, "two": 0.6, "three": 0.4, "four": 0.4}


def _formula(v, ctx):
    grade, ratio = v["seismic_grade"], v["axial_ratio"]
    row = VALUES["three" if grade == "four" else grade, v["tie_form"]]
    if ratio > STEPS[len(row) - 1] * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for grade {grade} ends at an axial force ratio of {STEPS[len(row) - 1]:g}.",
            hint="Use a larger section or stronger concrete.",
        )
    value = row[0]
    for (x0, y0), (x1, y1) in itertools.pairwise(zip(STEPS, row, strict=False)):
        if x0 < ratio <= x1 * (1.0 + 1e-12):
            value = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    if cube(v["concrete"]) > 60.0:
        value += 0.02 if ratio <= 0.6 else 0.03
        if v["tie_form"] == "ties" and v["crossed"] == "no":
            ctx.warn("cross_the_ties", "Above C60 crossed ties or spirals should be used.")
    floor = FLOOR[grade]
    stout = v["shear_span_ratio"] is not None and v["shear_span_ratio"] <= 2.0
    if v["transfer"] == "yes":
        value += 0.02
        floor = max(floor, 1.5)
    if stout:
        floor = max(floor, 1.5 if grade == "one" and v["intensity_9"] == "yes" else 1.2)
    fyv = STEEL[v["stirrup_steel"]][1]
    fc = max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0])
    by_value = 100.0 * value * fc / fyv
    needed = max(by_value, floor)
    result = {"needed_ratio": needed, "characteristic": value, "ratio_by_value": by_value, "least_ratio": floor}
    d, one = v["tie_diameter"], None
    if d is not None:
        bar = math.pi * d**2 / 4.0
        if v["core_diameter"] is not None:
            if v["core_width"] is not None or v["core_height"] is not None:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: give core_diameter or the sides of the core, not both.",
                    hint="core_diameter is for round hoops and spirals.",
                )
            one = 4.0 * bar / v["core_diameter"]
        elif v["core_width"] is not None and v["legs_width"] is not None:
            wide = v["core_width"]
            high = v["core_height"] if v["core_height"] is not None else wide
            other = v["legs_height"] if v["legs_height"] is not None else v["legs_width"]
            one = bar * (v["legs_width"] * wide + other * high) / (wide * high)
        else:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the ties need core_width with legs_width, or core_diameter.",
                hint="The core is measured between the inner faces of the outer tie.",
            )
        result["largest_spacing"] = 100.0 * one / needed
        if v["spacing"] is not None:
            real = 100.0 * one / v["spacing"]
            result.update({"tie_ratio": real, "utilization": 100.0 * needed / real})
            if real < needed * (1.0 - 1e-9):
                ctx.warn("too_few_ties", "The ties are below the ratio that is needed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Amount of ties by volume at the ends of a frame column (GB/T 50010)",
        version="1.0.0",
        summary="Volume of ties over the volume of the core that a concrete frame column needs at its ends in an earthquake, and the ratio of given ties, to GB/T 50010, 11.4.17.",
        keywords=(
            "volumetric ratio",
            "confinement",
            "ties",
            "spiral",
            "characteristic value of stirrup content",
            "体积配箍率",
            "配箍特征值",
            "箍筋加密区",
            "约束混凝土",
            "复合箍",
            "螺旋箍",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            positive("axial_ratio", "Axial force ratio of the column, from R-4304.", "1", "μ_N"),
            CONCRETE_GRADE,
            Param(
                "stirrup_steel",
                "Grade of the ties. The full strength counts here.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            Param(
                "tie_form",
                "ties: single or crossed rectangular or round ties. spiral: spirals, crossed or in one piece.",
                kind="choice",
                choices=("ties", "spiral"),
                default="ties",
                default_reason="the usual form",
            ),
            Param(
                "crossed",
                "yes: crossed ties with inner ties or cross ties.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the usual ties of a large column",
            ),
            positive("shear_span_ratio", "Shear span ratio of the column. Left out: above 2.", "1", "λ", False),
            Param(
                "transfer",
                "yes: a column that carries a wall above.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary frame column",
            ),
            INTENSITY,
            positive("tie_diameter", "Diameter of the ties, for the spacing and the ratio.", "mm", "d_v", False),
            positive("spacing", "Spacing of the ties, if it is known.", "mm", "s", False),
            positive("core_width", "Width of the core between the inner faces of the outer tie.", "mm", "b_c", False),
            positive("core_height", "Height of the core. Left out: a square.", "mm", "h_c", False),
            positive("legs_width", "Number of legs that run along the width.", "1", "n_1", False),
            positive("legs_height", "Number of legs that run along the height. Left out: the same.", "1", "n_2", False),
            positive("core_diameter", "Diameter of the core inside round hoops or a spiral.", "mm", "d_cor", False),
        ),
        outputs=(
            Output("needed_ratio", "Least ratio of the ties by volume.", "percent", "ρ_v"),
            Output("largest_spacing", "Largest spacing for the given ties.", "mm", "s_max"),
            Output("tie_ratio", "Ratio of the given ties.", "percent", "ρ_r"),
            Output("utilization", "Needed over given ratio.", "percent", "η"),
            Output("characteristic", "Least characteristic value of the ties.", "1", "λ_v"),
            Output("ratio_by_value", "Ratio that belongs to it.", "percent", "ρ_1"),
            Output("least_ratio", "Fixed least ratio.", "percent", "ρ_2"),
        ),
        formulas=(
            "ρ_v = max(ρ_1, ρ_2), ρ_1 = λ_v·f_c/f_yv, f_c at least that of C35",
            "λ_v from Table 11.4.17 with μ_N, linear between the values",
            "above C60: λ_v is 0.02 more for μ_N ≤ 0.6, else 0.03 more; transfer column: 0.02 more",
            "ρ_2 = 0.8, 0.6, 0.4, 0.4 % for grades one to four; transfer column 1.5 %",
            "λ ≤ 2: ρ_2 = 1.2 %, grade one at intensity 9: 1.5 %",
            "ρ_r = A_v·(n_1·b_c + n_2·h_c)/(b_c·h_c·s), round: 4·A_v/(d_cor·s), A_v = π·d_v²/4",
            "s_max: the spacing at which ρ_r = ρ_v, η = ρ_v/ρ_r",
        ),
        assumptions=("Ties hold the core together. The more force on the column, the more ties it needs.",),
        limitations=(
            SCOPE,
            "Parts of ties that overlap count once (11.4.17).",
            "In crossed spirals the ties that are not spirals count with 0.8 of their volume.",
            "Spacing, diameter and length of the dense zone also follow R-4305. Outside the zone half of this ratio is enough.",
        ),
        sources=(
            gb50010("11.4.17, Table 11.4.17", "Characteristic values and least ratios."),
            gb50010("6.6.3, 4.2.3", "Ratio by volume, and full strength of ties that hold the core."),
        ),
        related=(
            "mechanical/R-4304",
            "mechanical/R-4305",
        ),
        formula=_formula,
    )
)
