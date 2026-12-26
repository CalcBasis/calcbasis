"""mechanical/X-2402 — reactive distillation in transformed compositions."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2402"


TRANSFORM = own(
    "Compositions that a reaction does not change",
    "One component is taken out with the stoichiometry; the sums that are left stay the same whatever the reaction does.",
)


def _formula(v, ctx):
    rows = v["components"]
    n, k = len(rows), round(v["reference"]) - 1
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    z, nu = [row["fraction"] / whole for row in rows], [row["coefficient"] for row in rows]
    if k >= n or nu[k] == 0.0:
        raise value_error(
            CALC_ID, "the reference must be a component that takes part in the reaction.", "Give the number of its row."
        )
    if min(nu) >= 0.0 or max(nu) <= 0.0:
        raise value_error(
            CALC_ID, "the reaction needs reactants and products.", "Reactants have negative coefficients."
        )
    total = sum(nu)
    # Limits of the extent: a reactant or a product is used up
    high = min(-zi / a for zi, a in zip(z, nu, strict=True) if a < 0.0)
    low = max(-zi / a for zi, a in zip(z, nu, strict=True) if a > 0.0)
    if high - low < 1e-12:
        raise scope_error(
            CALC_ID, "a reactant and a product are both missing: nothing can react.", "Check the fractions."
        )

    def liquid(s):
        return [max(zi + a * s, 1e-300) / (1.0 + total * s) for zi, a in zip(z, nu, strict=True)]

    log = math.log(v["equilibrium_constant"])
    extent = bisect(lambda s: sum(a * math.log(x) for a, x in zip(nu, liquid(s), strict=True) if a) - log, low, high)
    x = liquid(extent)
    lift = [row["volatility"] * xi for row, xi in zip(rows, x, strict=True)]
    y = [w / sum(lift) for w in lift]

    def transformed(w):
        below = nu[k] - total * w[k]
        if abs(below) < 1e-6 * abs(nu[k]):
            raise scope_error(
                CALC_ID, "the coordinates have no value with this reference.", "Take another component as reference."
            )
        return [(nu[k] * wi - a * w[k]) / below for wi, a in zip(w, nu, strict=True)]

    big_x, big_y = transformed(x), transformed(y)
    gap = max(abs(p - q) for p, q in zip(big_x, big_y, strict=True))
    if gap < 0.002:
        ctx.warn(
            "reactive_azeotrope",
            "Vapour and liquid have nearly the same transformed composition: near a reactive azeotrope or a pure point.",
        )
    if min(big_x) < -1e-9 or min(big_y) < -1e-9:
        ctx.warn(
            "negative",
            "A transformed composition is negative. That is allowed, but another reference may be easier to read.",
        )
    out = {"extent": extent, "largest_difference": gap}
    for name, values in (("liquid", x), ("vapor", y), ("transformed_liquid", big_x), ("transformed_vapor", big_y)):
        out.update({f"{name}_{i}": w for i, w in enumerate(values, 1)})
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Reactive distillation: chemical equilibrium and transformed compositions, with a check for a "
            "reactive azeotrope"
        ),
        version="1.0.0",
        summary=(
            "Composition of a boiling liquid in chemical equilibrium, the vapour above it, and both in the "
            "transformed coordinates in which a reactive column can be designed like an ordinary one."
        ),
        keywords=(
            "reactive distillation",
            "transformed composition variables",
            "reactive azeotrope",
            "chemical equilibrium in a distillation column",
            "Barbosa Doherty",
            "反应精馏",
            "变换组成",
            "反应共沸物",
            "反应精馏 化学平衡",
            "反应精馏 组成变换",
        ),
        inputs=(
            Param(
                "components",
                "The components, in the state before the reaction.",
                kind="table",
                min_rows=2,
                max_rows=5,
                fields=(
                    fraction("fraction", "Mole fraction before the reaction.", "z_i"),
                    Param(
                        "coefficient",
                        "Stoichiometric coefficient: negative for reactants, positive for products, 0 for an inert.",
                        symbol="ν_i",
                        hard_min=-10.0,
                        hard_max=10.0,
                    ),
                    positive("volatility", "Relative volatility, against any one component.", "1", "α_i", hard_max=1e6),
                ),
            ),
            positive("equilibrium_constant", "Equilibrium constant of the reaction in mole fractions.", "1", "K_x"),
            Param(
                "reference",
                "Row number of the component that is taken out of the coordinates; it must take part in the reaction.",
                symbol="k",
                whole=True,
                hard_min=1.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("extent", "Extent of the reaction for each mole before it.", "1", "ξ"),
            Output("liquid_1", "Mole fraction of component 1 in the liquid.", "1", "x_1"),
            Output("liquid_2", "Mole fraction of component 2 in the liquid.", "1", "x_2"),
            Output("liquid_3", "Mole fraction of component 3 in the liquid.", "1", "x_3"),
            Output("liquid_4", "Mole fraction of component 4 in the liquid.", "1", "x_4"),
            Output("liquid_5", "Mole fraction of component 5 in the liquid.", "1", "x_5"),
            Output("vapor_1", "Mole fraction of component 1 in the vapour.", "1", "y_1"),
            Output("vapor_2", "Mole fraction of component 2 in the vapour.", "1", "y_2"),
            Output("vapor_3", "Mole fraction of component 3 in the vapour.", "1", "y_3"),
            Output("vapor_4", "Mole fraction of component 4 in the vapour.", "1", "y_4"),
            Output("vapor_5", "Mole fraction of component 5 in the vapour.", "1", "y_5"),
            Output("transformed_liquid_1", "Transformed composition of component 1 in the liquid.", "1", "X_1"),
            Output("transformed_liquid_2", "Transformed composition of component 2 in the liquid.", "1", "X_2"),
            Output("transformed_liquid_3", "Transformed composition of component 3 in the liquid.", "1", "X_3"),
            Output("transformed_liquid_4", "Transformed composition of component 4 in the liquid.", "1", "X_4"),
            Output("transformed_liquid_5", "Transformed composition of component 5 in the liquid.", "1", "X_5"),
            Output("transformed_vapor_1", "Transformed composition of component 1 in the vapour.", "1", "Y_1"),
            Output("transformed_vapor_2", "Transformed composition of component 2 in the vapour.", "1", "Y_2"),
            Output("transformed_vapor_3", "Transformed composition of component 3 in the vapour.", "1", "Y_3"),
            Output("transformed_vapor_4", "Transformed composition of component 4 in the vapour.", "1", "Y_4"),
            Output("transformed_vapor_5", "Transformed composition of component 5 in the vapour.", "1", "Y_5"),
            Output(
                "largest_difference",
                "Largest difference between vapour and liquid in the transformed compositions.",
                "1",
                "δ_X",
            ),
        ),
        formulas=(
            "x_i = (z_i + ν_i·ξ)/(1 + ν_T·ξ), ν_T = Σ ν_i",
            "Π x_i^ν_i = K_x",
            "y_i = α_i·x_i/Σ_j α_j·x_j",
            "X_i = (ν_k·x_i − ν_i·x_k)/(ν_k − ν_T·x_k)",
            "Y_i = (ν_k·y_i − ν_i·y_k)/(ν_k − ν_T·y_k)",
            "δ_X = max |Y_i − X_i|",
        ),
        assumptions=(
            "The reaction in the liquid is so fast that it is always in equilibrium; no reaction in the vapour.",
            "Ideal liquid: equilibrium constant in mole fractions and constant relative volatilities.",
        ),
        limitations=(
            (
                "The transformed composition does not change by the reaction. Balances and lever rules of ordinary "
                "distillation hold with it, and stages can be stepped off in it."
            ),
            (
                "Where Y = X for all components the mixture boils without change although it reacts: a reactive "
                "azeotrope, which no reactive column passes."
            ),
            ("Slow reactions need the volume of liquid on the trays and the rate. This is the limit for a fast one."),
        ),
        sources=(TRANSFORM,),
        related=(
            "mechanical/X-2105",
            "mechanical/X-2303",
            "mechanical/X-2203",
            "mechanical/X-1213",
        ),
        formula=_formula,
    )
)
