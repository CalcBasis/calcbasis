"""mechanical/Y-9402 — combined and expanded measurement uncertainty."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SPREAD, scope_error

CALC_ID = "mechanical/Y-9402"


def _formula(v, ctx):
    rows = v["contributions"]
    parts = [abs(r["sensitivity"]) * r["amount"] / r["divisor"] for r in rows]
    combined = math.hypot(*parts)
    if combined <= 0.0:
        raise scope_error(CALC_ID, "all contributions are zero.", "Give at least one above zero.")
    shares = [(u / combined) ** 2 for u in parts]
    out = {
        "combined": combined,
        "expanded": v["coverage_factor"] * combined,
        "largest": shares.index(max(shares)) + 1,
        "largest_share": 100.0 * max(shares),
    }
    loss = sum(s**2 / r["freedom"] for s, r in zip(shares, rows, strict=True) if r["freedom"] > 0.0)
    if loss > 0.0:
        out["effective_freedom"] = 1.0 / loss
        if out["effective_freedom"] < 10.0:
            ctx.warn(
                "few_degrees_of_freedom",
                "Below 10 effective degrees of freedom take the coverage factor from Student's t.",
            )
    if v["tolerance"] is not None:
        out["tolerance_ratio"] = v["tolerance"] / (2.0 * out["expanded"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Combined and expanded measurement uncertainty",
        version="1.0.0",
        summary="Standard uncertainty of each contribution from its limits and distribution, the combined and expanded uncertainty, the effective degrees of freedom and the largest contribution.",
        keywords=(
            "measurement uncertainty",
            "GUM",
            "expanded uncertainty",
            "coverage factor",
            "uncertainty budget",
            "测量不确定度",
            "扩展不确定度",
            "合成不确定度",
            "包含因子",
        ),
        inputs=(
            Param(
                "contributions",
                "Contributions, all in one unit after the sensitivity.",
                kind="table",
                fields=(
                    Param("amount", "Half width of the limits, or a standard uncertainty.", symbol="a_i", hard_min=0.0),
                    Param(
                        "divisor",
                        "Divisor of the distribution: 1.7321 rectangular, 2.4495 triangular, 1.4142 arcsine, 1 for a standard uncertainty.",
                        symbol="d_i",
                        required=False,
                        default=1.0,
                        default_reason="a standard uncertainty",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "sensitivity",
                        "Change of the result per change of this input.",
                        symbol="c_i",
                        required=False,
                        default=1.0,
                        default_reason="acts in full",
                    ),
                    Param(
                        "freedom",
                        "Degrees of freedom; 0 stands for endless.",
                        symbol="ν_i",
                        required=False,
                        default=0.0,
                        default_reason="endless",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=40,
            ),
            Param(
                "coverage_factor",
                "Coverage factor.",
                symbol="k",
                required=False,
                default=2.0,
                default_reason="about 95 % for a normal result",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tolerance",
                "Width of the tolerance in the unit of the result.",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("combined", "Combined standard uncertainty.", "1", "u_c"),
            Output("expanded", "Expanded uncertainty.", "1", "U"),
            Output("effective_freedom", "Effective degrees of freedom; left out when endless.", "1", "ν_e"),
            Output("largest", "Number of the largest contribution.", "1", "i_m"),
            Output("largest_share", "Its share of the variance.", "percent", "p_m"),
            Output("tolerance_ratio", "Tolerance over twice the expanded uncertainty.", "1", "r_T"),
        ),
        formulas=(
            "u_i = |c_i|·a_i/d_i, d_i = 1 (standard), √3 (rectangular), √6 (triangular), √2 (arcsine)",
            "u_c = √(Σ u_i²), U = k·u_c",
            "ν_e = u_c⁴/Σ(u_i⁴/ν_i)",
            "r_T = T/(2·U)",
        ),
        assumptions=("The contributions are independent and act on the result in a straight line.",),
        limitations=(
            "Contributions with a common cause must be added first and entered as one.",
            "The coverage of 95 % with a factor of 2 holds when no single rectangular contribution dominates.",
            "An unknown contribution that is left out makes the result too good.",
        ),
        sources=(SPREAD,),
        related=(
            "mechanical/Y-9401",
            "mechanical/Y-9403",
            "mechanical/Q-2303",
        ),
        formula=_formula,
    )
)
