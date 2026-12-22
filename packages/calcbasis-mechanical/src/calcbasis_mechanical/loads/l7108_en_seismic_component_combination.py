"""mechanical/L-7108 — combination of the seismic components, EN 1998-1 4.3.3.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7108"


def _formula(v, ctx):
    parts = [abs(v["effect_x"]), abs(v["effect_y"])]
    if v["effect_z"] is not None:
        parts.append(abs(v["effect_z"]))
    total = sum(parts)
    if total == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: every component is zero; there is nothing to combine.",
            hint="Give the action effect of at least one component.",
        )
    combined = [p + 0.3 * (total - p) for p in parts]
    out = {
        "srss_effect": math.sqrt(sum(p * p for p in parts)),
        "percentage_effect": max(combined),
        "combination_x": combined[0],
        "combination_y": combined[1],
    }
    if len(combined) == 3:
        out["combination_z"] = combined[2]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Combination of horizontal and vertical seismic effects (EN 1998-1)",
        version="1.0.0",
        summary="Combined action effect of the two horizontal components and the vertical component of an earthquake by EN 1998-1 4.3.3.5: the square root of the sum of squares, or 100 % of one with 30 % of the others.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "30 % rule",
            "100-30 rule",
            "directional combination",
            "SRSS",
            "orthogonal effects",
            "欧标地震分量组合",
            "双向地震组合 0.3",
            "百分之三十规则",
        ),
        inputs=(
            Param(
                "effect_x",
                "Action effect from the component along x, for example a column force.",
                unit="kN",
                symbol="E_Edx",
            ),
            Param("effect_y", "The same action effect from the component along y.", unit="kN", symbol="E_Edy"),
            Param(
                "effect_z",
                "The same action effect from the vertical component, where it must be considered.",
                unit="kN",
                symbol="E_Edz",
                required=False,
            ),
        ),
        outputs=(
            Output("srss_effect", "Square root of the sum of squares, 4.3.3.5.1(2).", "kN", "E_SRSS"),
            Output("percentage_effect", "Largest of the 30 % combinations, 4.3.3.5.1(3).", "kN", "E_30"),
            Output("combination_x", "Full x component with 30 % of the others.", "kN", "E_x+"),
            Output("combination_y", "Full y component with 30 % of the others.", "kN", "E_y+"),
            Output("combination_z", "Full vertical component with 30 % of the others.", "kN", "E_z+"),
        ),
        formulas=(
            "E_SRSS = √(E_Edx² + E_Edy² + E_Edz²)",
            "E_30 = max(E_Edx + 0.3 E_Edy + 0.3 E_Edz, 0.3 E_Edx + E_Edy + 0.3 E_Edz, 0.3 E_Edx + 0.3 E_Edy + E_Edz)",
        ),
        assumptions=(
            "Each component is taken with its most unfavourable sign.",
            "The code offers the two rules as alternatives; use one for the whole design.",
        ),
        limitations=(
            "For a check with several simultaneous effects, such as N with M, combine each effect in the same combination.",
            "Regular buildings whose only primary seismic elements are walls or bracing in the two main directions need no horizontal combination (4.3.3.5.1(8)).",
        ),
        sources=(
            en1998_1(
                "4.3.3.5.1(2), (3), (5), (8), expressions (4.18) and (4.19); 4.3.3.5.2(4), expressions (4.20) to (4.22)",
                "Factor 0.30.",
            ),
        ),
        related=(
            "mechanical/L-7005",
            "mechanical/L-7104",
            "mechanical/L-9010",
        ),
        formula=_formula,
    )
)
