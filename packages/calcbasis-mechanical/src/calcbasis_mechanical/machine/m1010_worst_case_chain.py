"""mechanical/M-1010 — dimension chain (tolerance stack-up) by the worst-case method."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._chain import CHAIN, LINKS, MAX_ALLOWED, MIN_ALLOWED, read_chain

CALC_ID = "mechanical/M-1010"


def _formula(v, ctx):
    chain = read_chain(CALC_ID, v)
    nominal = sum(row["coefficient"] * row["nominal"] for row in v["links"])
    middle = sum(c * m for c, m, _t in chain)
    tolerance = sum(abs(c) * t for c, _m, t in chain)
    largest, smallest = middle + 0.5 * tolerance, middle - 0.5 * tolerance
    out = {
        "closing_max": largest,
        "closing_min": smallest,
        "closing_nominal": nominal,
        "closing_upper_deviation": largest - nominal,
        "closing_lower_deviation": smallest - nominal,
        "closing_tolerance": tolerance,
        "largest_share": max(abs(c) * t for c, _m, t in chain) / tolerance,
    }
    if v["min_allowed"] is not None:
        out["margin_at_min"] = smallest - v["min_allowed"]
    if v["max_allowed"] is not None:
        out["margin_at_max"] = v["max_allowed"] - largest
    if min(out.get("margin_at_min", 0.0), out.get("margin_at_max", 0.0)) < 0.0:
        ctx.warn(
            "outside_allowed_range",
            f"The closing dimension can reach {smallest:.4g} to {largest:.4g} mm, outside the allowed range. "
            "Tighten the tolerances with the largest share, shift a nominal size, or accept a small reject rate "
            "with the statistical method (mechanical/M-1011).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tolerance stack-up of a dimension chain, worst case",
        version="1.0.0",
        summary=(
            "Largest, smallest and nominal value of the closing dimension (gap, protrusion, end play) of a chain "
            "of toleranced dimensions when every part sits at its most unfavourable limit, so that all parts are "
            "interchangeable. Symmetric and one-sided tolerances and dimensions at an angle are handled."
        ),
        keywords=(
            "tolerance stack-up",
            "tolerance stack",
            "tolerance analysis",
            "dimension chain",
            "worst case tolerance",
            "arithmetic tolerance",
            "gap analysis",
            "尺寸链",
            "极值法",
            "完全互换法",
            "封闭环",
            "公差叠加",
            "公差累积",
            "公差分析",
        ),
        inputs=(LINKS, MIN_ALLOWED, MAX_ALLOWED),
        outputs=(
            Output("closing_max", "Largest closing dimension.", "mm", "X_max"),
            Output("closing_min", "Smallest closing dimension.", "mm", "X_min"),
            Output("closing_nominal", "Closing dimension at the nominal sizes.", "mm", "X_0"),
            Output("closing_upper_deviation", "Upper deviation from the nominal closing dimension.", "mm", "ES_0"),
            Output("closing_lower_deviation", "Lower deviation from the nominal closing dimension.", "mm", "EI_0"),
            Output("closing_tolerance", "Tolerance of the closing dimension.", "mm", "T_0"),
            Output("margin_at_min", "Distance to min_allowed; negative when it is not met.", "mm"),
            Output("margin_at_max", "Distance to max_allowed; negative when it is not met.", "mm"),
            Output("largest_share", "Share of the largest single contribution in T_0.", "1", intermediate=True),
        ),
        formulas=(
            "X_0 = Σ c_i·x_i",
            "T_0 = Σ |c_i|·(ES_i − EI_i)",
            "X_max, X_min = Σ c_i·(x_i + (ES_i + EI_i)/2) ± T_0/2",
        ),
        assumptions=("Every part is inside its limits. The chain is linear in the component dimensions.",),
        limitations=(
            "Geometrical tolerances, clearances in joints and elastic deflection count only if they are entered "
            "as rows of their own (nominal 0).",
            "For chains with many links the worst case is very unlikely and leads to tight tolerances.",
        ),
        sources=(CHAIN,),
        related=("mechanical/M-1011", "mechanical/M-1003", "mechanical/M-1014"),
        formula=_formula,
    )
)
