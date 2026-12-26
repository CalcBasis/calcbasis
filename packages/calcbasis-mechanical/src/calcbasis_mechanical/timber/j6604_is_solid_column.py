"""mechanical/J-6604 — solid timber column (IS 883)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_E, IS_FCP, IS_FORCE, IS_LENGTH, IS_SCOPE, is883, is_column_stress, scope_error

CALC_ID = "mechanical/J-6604"


def _formula(v, ctx):
    small = v["least_side"]
    side = small
    if v["large_end"] is not None:
        if v["large_end"] < small:
            raise scope_error(CALC_ID, "large_end is below least_side.", "Give the small end as least_side.")
        side = min(small + (v["large_end"] - small) / 3.0, 1.5 * small)
    if v["shape"] == "circle":
        area = math.pi * small**2 / 4.0
        side *= 0.886
    else:
        other = v["other_side"] or small
        if other < small:
            raise scope_error(CALC_ID, "other_side is below least_side.", "Give the smaller side as least_side.")
        area = small * other
    ratio = 1000.0 * v["length"] / side
    if ratio > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "S/d may not pass 50.", "Use a larger section, or brace the column.")
    allowed, limit, kind = is_column_stress(ratio, v["compressive_strength"], v["modulus"])
    stress = 1000.0 * v["force"] / area
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "utilization": stress / allowed,
        "permissible_stress": allowed,
        "capacity": allowed * area / 1000.0,
        "stress": stress,
        "slenderness": ratio,
        "slenderness_limit": limit,
        "column_class": {"short": 1, "intermediate": 2, "long": 3}[kind],
        "counted_side": side,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solid timber column (IS 883)",
        version="1.0.0",
        summary="Permissible load of a short, intermediate or long solid column, square, rectangular, round or tapered, from its slenderness.",
        keywords=(
            "column",
            "post",
            "pole",
            "buckling",
            "slenderness",
            "木柱",
            "稳定",
            "长细比",
            "圆木柱",
            "变截面",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "shape",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn post",
            ),
            IS_LENGTH,
            Param(
                "least_side",
                "Least side, or diameter. At the small end of a tapered column.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_side",
                "Other side of a rectangle. Without it the column is square.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_end",
                "Least side or diameter at the large end of a tapered column.",
                unit="mm",
                symbol="d_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            IS_FCP,
            IS_E,
            IS_FORCE,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("permissible_stress", "Permissible stress.", "MPa", "f_c"),
            Output("capacity", "Permissible load.", "kN", "N_p"),
            Output("stress", "Stress in the column.", "MPa", "f_ac"),
            Output("slenderness", "Length over the least side that counts.", "1", "S/d"),
            Output("slenderness_limit", "Limit between intermediate and long columns.", "1", "K_8"),
            Output("column_class", "1: short. 2: intermediate. 3: long.", "1", "class"),
            Output("counted_side", "Least side that counts for the slenderness.", "mm", "d_s"),
        ),
        formulas=(
            "S/d ≤ 11: f_c = f_cp",
            "S/d ≤ K_8: f_c = f_cp·(1 - 1/3·(S/(K_8·d))⁴)",
            "S/d > K_8: f_c = 0.329·E/(S/d)² ≤ 2/3·f_cp",
            "K_8 = 0.584·√(E/f_cp)",
            "circle: d = 0.886 times the diameter",
            "tapered: d = d_1 + (d_l - d_1)/3 ≤ 1.5·d_1",
        ),
        assumptions=(
            "Hinged ends. For other ends give the effective length.",
            "The gross section counts. For a tapered column the area of the small end counts, which is on the safe side.",
        ),
        limitations=(
            IS_SCOPE,
            "Just above the limit K the printed equation for long columns gives up to 0.96 f_cp, more than the 0.67 f_cp of an intermediate column. The stress is held at 0.67 f_cp there, so that it never rises with the length. The Indian handbook SP 33 prints 0.702 in place of 0.584; there both equations meet.",
            "No notches. Holes need a check of the stress around them.",
        ),
        sources=(
            is883(
                "4, 7.6, 7.6.1.1 to 7.6.1.6",
                "Classes, constants and stresses of solid columns. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-5201",
            "mechanical/J-6605",
            "mechanical/J-6606",
            "mechanical/J-6607",
        ),
        formula=_formula,
    )
)
