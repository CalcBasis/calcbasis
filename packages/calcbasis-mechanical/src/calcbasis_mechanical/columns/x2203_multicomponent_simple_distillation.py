"""mechanical/X-2203 — simple distillation of many components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2203"


RAYLEIGH = own(
    "Rayleigh equation for each component",
    "The amounts of any two components are linked by a power with the ratio of their volatilities; the sum gives the "
    "amount left.",
)


def _formula(v, ctx):
    rows, share = v["components"], v["distilled_share"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    parts = [(row["fraction"] / whole, row["volatility"]) for row in rows]
    largest = max(a for z, a in parts if z > 0.0)

    def left(log):
        return sum(z * math.exp(-log * a / largest) for z, a in parts)

    high = 1.0
    while left(high) > 1.0 - share:
        high *= 2.0
        if high > 1e12:
            raise scope_error(CALC_ID, "a component hardly boils at all.", "Leave it out and add it to the residue.")
    log = bisect(lambda s: 1.0 - share - left(s), 0.0, high)
    out = {"reference_left": math.exp(-min(log / largest, 700.0))}
    for i, (z, a) in enumerate(parts, 1):
        gone = -math.expm1(-log * a / largest)
        out[f"residue_{i}"] = z * (1.0 - gone) / (1.0 - share)
        out[f"distillate_{i}"] = z * gone / share
        out[f"recovery_{i}"] = gone
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Simple distillation of a mixture of several components (Rayleigh)",
        version="1.0.0",
        summary=(
            "What is left in the still and what is in the receiver after part of a mixture of two to eight "
            "components has been boiled off without trays or reflux."
        ),
        keywords=(
            "multicomponent Rayleigh distillation",
            "differential distillation several components",
            "open still mixture",
            "residue composition batch boiling",
            "多组分 简单蒸馏",
            "瑞利方程 多组分",
            "微分蒸馏",
            "釜残液 组成",
        ),
        inputs=(
            Param(
                "components",
                "The components of the charge.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the charge.", "z_i"),
                    positive("volatility", "Volatility relative to any common reference, constant.", "1", "α_i"),
                ),
            ),
            inner_fraction("distilled_share", "Part of the charge that is boiled off, in moles.", "d"),
        ),
        outputs=(
            Output("reference_left", "Part left of a component with a relative volatility of 1.", "1", "τ"),
            *(
                Output(f"residue_{i}", f"Mole fraction of component {i} in the still.", "1", f"x_{i}")
                for i in range(1, 9)
            ),
            *(
                Output(f"distillate_{i}", f"Mole fraction of component {i} in the receiver.", "1", f"y_{i}")
                for i in range(1, 9)
            ),
            *(
                Output(f"recovery_{i}", f"Part of component {i} that is boiled off.", "1", f"φ_{i}")
                for i in range(1, 9)
            ),
        ),
        formulas=(
            "Σ z_i·τ^(α_i) = 1 − d",
            "φ_i = 1 − τ^(α_i)",
            "x_i = z_i·τ^(α_i)/(1 − d)",
            "y_i = z_i·φ_i/d",
        ),
        assumptions=(
            "The vapour is always in equilibrium with a well mixed still and is taken off at once.",
            "The relative volatilities stay constant while the still gets hotter.",
        ),
        limitations=(
            "A cold head or wall condenses some vapour and separates better than this.",
            "For mixtures far from ideal, follow the curve in small steps with new volatilities.",
        ),
        sources=(RAYLEIGH,),
        related=(
            "mechanical/X-2101",
            "mechanical/X-2201",
            "mechanical/X-2204",
        ),
        formula=_formula,
    )
)
