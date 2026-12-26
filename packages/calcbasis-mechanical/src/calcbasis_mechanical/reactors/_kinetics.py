"""Rate laws of one reaction in terms of the conversion X of A.

The rate is s·C_A0·g(X) with a rate factor s in 1/min and a shape g. Everything else follows from g: the time of a
batch or the space time of a tubular reactor from the integral G of dX/g, that of a stirred tank from X/g.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._common import bisect, missing, nonnegative, one_of, positive, scope_error

ORDER = Param(
    "order",
    "Order of the reaction in A, for kinetics = power.",
    unit="1",
    symbol="n",
    hard_min=0.0,
    hard_max=4.0,
    required=False,
)
RATE_CONSTANTS = (
    positive("rate_constant", "Rate constant of a first order or reversible reaction.", "1/min", "k_1", required=False),
    positive("rate_constant_second", "Rate constant of a second order reaction.", "L/(mol*min)", "k_2", required=False),
    positive(
        "initial_rate",
        "Rate of A at the initial or feed composition, for any order. For order 0 this is the rate constant.",
        "mol/(L*min)",
        "r_0",
        required=False,
    ),
)
CONCENTRATION = positive("concentration", "Concentration of A at the start or in the feed.", "mol/L", "C_A0")
KINETICS = (
    Param(
        "kinetics",
        "Rate law: power of the concentration of A, second order in A and B together, or first order both ways.",
        kind="choice",
        choices=("power", "two_reactants", "reversible"),
        default="power",
        default_reason="usual form for one reactant",
    ),
    ORDER,
    *RATE_CONSTANTS,
    CONCENTRATION,
    positive("reactant_ratio", "Moles of B per mole of A in the feed, for two_reactants.", "1", "M_B", required=False),
    positive(
        "reactant_coefficient",
        "Moles of B used per mole of A, for two_reactants.",
        "1",
        "b",
        required=False,
        default=1.0,
        default_reason="one to one",
    ),
    positive("equilibrium_constant", "Equilibrium constant C_B/C_A, for reversible.", "1", "K", required=False),
    nonnegative(
        "product_ratio",
        "Moles of product per mole of A in the feed, for reversible.",
        "1",
        "M_P",
        required=False,
        default=0.0,
        default_reason="feed without product",
    ),
)
RATE_LAWS = (
    "power: r = k·C_A^n, g = (1 − X)^n, s = k·C_A0^(n−1) = r_0/C_A0",
    "two_reactants: r = k_2·C_A·C_B, g = (1 − X)·(M_B − b·X), s = k_2·C_A0",
    "reversible: r = k_1·(C_A − C_B/K), g = 1 − X − (M_P + X)/K, s = k_1",
)
RATE_LAWS_TEX = (
    r"r = k C_A^n, \quad g = (1 - X)^n, \quad s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}} \quad \text{(power)}",
    r"r = k_2 C_A C_B, \quad g = (1 - X)(M_B - b X), \quad s = k_2 C_{A0} \quad \text{(two\_reactants)}",
    r"r = k_1 \left( C_A - \frac{C_B}{K} \right), \quad g = 1 - X - \frac{M_P + X}{K}, \quad s = k_1 "
    r"\quad \text{(reversible)}",
)


class RateLaw:
    """One rate law with its shape g, the integral G and the highest conversion."""

    def __init__(self, calc_id: str, v, kind: str = "power"):
        self.calc_id, self.kind, self.c0 = calc_id, kind, v["concentration"]
        self.limit = 1.0
        given = one_of(calc_id, v, ("rate_constant", "rate_constant_second", "initial_rate"))
        c0 = self.c0
        if kind == "power":
            self.order = v["order"]
            if self.order is None:
                raise missing(calc_id, "a power law needs the order.", "Give order, for example 1.")
            for name, order in (("rate_constant", 1.0), ("rate_constant_second", 2.0)):
                if given == name and self.order != order:
                    raise CalcError(
                        "invalid_value",
                        f"{calc_id}: {name} belongs to order {order:g}, not {self.order:g}.",
                        hint="For another order give initial_rate, the rate at the feed composition.",
                    )
            if given == "rate_constant":
                self.speed = v["rate_constant"]
            elif given == "rate_constant_second":
                self.speed = v["rate_constant_second"] * c0
            else:
                self.speed = v["initial_rate"] / c0
        elif kind == "two_reactants":
            self.ratio, self.b = v["reactant_ratio"], v["reactant_coefficient"]
            if self.ratio is None:
                raise missing(calc_id, "two reactants need reactant_ratio.", "Give moles of B per mole of A.")
            if given == "rate_constant":
                raise CalcError(
                    "invalid_value",
                    f"{calc_id}: rate_constant belongs to a first order reaction.",
                    hint="Give rate_constant_second.",
                )
            self.speed = (
                v["rate_constant_second"] * c0
                if given == "rate_constant_second"
                else v["initial_rate"] / (c0 * self.ratio)
            )
            self.limit = min(1.0, self.ratio / self.b)
        else:
            self.k, self.product = v["equilibrium_constant"], v["product_ratio"]
            if self.k is None:
                raise missing(calc_id, "a reversible reaction needs equilibrium_constant.", "Give K = C_B/C_A.")
            if given != "rate_constant":
                raise CalcError(
                    "invalid_value",
                    f"{calc_id}: a reversible reaction takes rate_constant, that of the forward reaction.",
                    hint="Give rate_constant in 1/min or 1/s.",
                )
            self.speed = v["rate_constant"]
            self.limit = (self.k - self.product) / (1.0 + self.k)
            if self.limit <= 0.0:
                raise scope_error(
                    calc_id, "the feed is at or beyond equilibrium, so A does not react.", "Feed less product."
                )

    def shape(self, x: float) -> float:
        if self.kind == "power":
            return max(1.0 - x, 0.0) ** self.order
        if self.kind == "two_reactants":
            return max(1.0 - x, 0.0) * max(self.ratio - self.b * x, 0.0)
        return max((1.0 + 1.0 / self.k) * (self.limit - x), 0.0)

    def rate(self, x: float) -> float:
        return self.speed * self.c0 * self.shape(x)

    def check(self, x: float, tank: bool = False) -> None:
        """Refuse a conversion that takes endless time."""
        if self.kind == "power":
            if x < 1.0 or self.order == 0.0 or (self.order < 1.0 and not tank):
                return
        elif x < self.limit:
            return
        raise scope_error(
            self.calc_id,
            f"a conversion of {x:.4g} takes endless time; the limit is {self.limit:.4g}.",
            "Ask for a lower conversion.",
        )

    def integral(self, x: float) -> float:
        """G, the integral of dX/g from 0 to x."""
        self.check(x)
        if x == 0.0:
            return 0.0
        if self.kind == "power":
            m = 1.0 - self.order
            if x == 1.0:
                return 1.0 / m
            log = math.log1p(-x)
            return -log if abs(m * log) < 1e-12 else -math.expm1(m * log) / m
        if self.kind == "two_reactants":
            d, z = self.ratio - self.b, x / (self.ratio * (1.0 - x))
            return z if abs(d * z) < 1e-12 else math.log1p(d * z) / d
        return -math.log1p(-x / self.limit) * self.k / (1.0 + self.k)

    def conversion(self, g: float) -> float:
        """Conversion where the integral reaches g."""
        if self.kind == "power":
            m = 1.0 - self.order
            if abs(m * g) < 1e-12:
                return -math.expm1(-g)
            if m * g >= 1.0:
                return 1.0
            return -math.expm1(math.log1p(-m * g) / m)
        if self.kind == "two_reactants":
            d = self.ratio - self.b
            if d * g > 600.0:
                return 1.0
            z = g if abs(d * g) < 1e-12 else math.expm1(d * g) / d
            return min(self.limit, z * self.ratio / (1.0 + z * self.ratio))
        return -self.limit * math.expm1(-g * (1.0 + self.k) / self.k)

    def tank(self, number: float, start: float = 0.0) -> float:
        """Conversion behind a stirred tank with s·τ = number and the conversion start in its feed."""
        if start + number * self.shape(self.limit) >= self.limit and self.shape(self.limit) > 0.0:
            return self.limit
        return bisect(lambda x: x - start - number * self.shape(x), start, self.limit)

    def tank_number(self, x: float, start: float = 0.0) -> float:
        """s·τ of a stirred tank that raises the conversion from start to x."""
        self.check(x, tank=True)
        return (x - start) / self.shape(x)


def rate_law(calc_id: str, v) -> RateLaw:
    return RateLaw(calc_id, v, v["kinetics"])
