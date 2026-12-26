"""mechanical/X-2403 — residue curve with a reaction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2403"


RESIDUE = own(
    "Open evaporation with a reaction in the liquid",
    "Balance of each component over a boiling liquid that also reacts, followed in time and then to its state of rest.",
)


def _solve(matrix: list[list[float]], right: list[float]) -> list[float]:
    """Gaussian elimination with row exchange."""
    n = len(right)
    rows = [[*row, b] for row, b in zip(matrix, right, strict=True)]
    for i in range(n):
        best = max(range(i, n), key=lambda r: abs(rows[r][i]))
        rows[i], rows[best] = rows[best], rows[i]
        for r in range(i + 1, n):
            factor = rows[r][i] / rows[i][i]
            rows[r] = [a - factor * b for a, b in zip(rows[r], rows[i], strict=True)]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (rows[i][n] - sum(rows[i][j] * out[j] for j in range(i + 1, n))) / rows[i][i]
    return out


class _Kettle:
    def __init__(self, nu, alpha, damkohler, back):
        self.nu, self.alpha, self.damkohler, self.back = nu, alpha, damkohler, back
        self.total = sum(nu)

    def reaction(self, x):
        ahead = math.prod(p**-n for p, n in zip(x, self.nu, strict=True) if n < 0)
        return ahead - self.back * math.prod(p**n for p, n in zip(x, self.nu, strict=True) if n > 0)

    def rate(self, x):
        speed, whole = self.damkohler * self.reaction(x), sum(a * p for a, p in zip(self.alpha, x, strict=True))
        return [
            p * (1.0 - a / whole) + speed * (n - self.total * p) for p, a, n in zip(x, self.alpha, self.nu, strict=True)
        ]

    def slopes(self, x):
        """Derivatives of the rate for all mole fractions."""
        n, whole = len(x), sum(a * p for a, p in zip(self.alpha, x, strict=True))

        def part(j, sign):
            """Derivative of the product over reactants (−1) or products (1) for x_j."""
            power = sign * self.nu[j]
            if power <= 0:
                return 0.0
            rest = math.prod(x[i] ** (sign * self.nu[i]) for i in range(n) if i != j and sign * self.nu[i] > 0)
            return power * x[j] ** (power - 1) * rest

        speed = self.damkohler * self.reaction(x)
        change = [self.damkohler * (part(j, -1) - self.back * part(j, 1)) for j in range(n)]
        return [
            [
                (1.0 - self.alpha[i] / whole - speed * self.total if i == j else 0.0)
                + x[i] * self.alpha[i] * self.alpha[j] / whole**2
                + change[j] * (self.nu[i] - self.total * x[i])
                for j in range(n)
            ]
            for i in range(n)
        ]

    def step(self, x, h):
        """One implicit step of Euler, or None if Newton's method does not settle on a sound composition."""
        z = x
        for _ in range(12):
            gap = [a - b - h * f for a, b, f in zip(z, x, self.rate(z), strict=True)]
            matrix = [
                [(1.0 if i == j else 0.0) - h * s for j, s in enumerate(row)] for i, row in enumerate(self.slopes(z))
            ]
            try:
                move = _solve(matrix, gap)
            except ZeroDivisionError:
                return None
            z = [a - d for a, d in zip(z, move, strict=True)]
            if not max(map(abs, z)) < 10.0:
                return None
            if max(map(abs, move)) < 1e-13:
                break
        else:
            return None
        if min(z) < -1e-9:
            return None
        z = [max(a, 0.0) for a in z]
        whole = sum(z)
        return [a / whole for a in z]

    def follow(self, x, end):
        """Composition, ln of the liquid left and the extent at the time end; Runge-Kutta with steps held stable."""
        steps = math.ceil(end * max(50.0, 25.0 * self.damkohler + 2.0 * max(self.alpha) / min(self.alpha)))
        if steps > 60000:
            return None
        h, state = end / steps, [*x, 0.0, 0.0]

        def slope(s):
            point = [max(p, 0.0) for p in s[:-2]]
            speed = self.damkohler * self.reaction(point)
            return [*self.rate(point), speed * self.total - 1.0, speed * math.exp(s[-2])]

        for _ in range(steps):
            k1 = slope(state)
            k2 = slope([a + 0.5 * h * b for a, b in zip(state, k1, strict=True)])
            k3 = slope([a + 0.5 * h * b for a, b in zip(state, k2, strict=True)])
            k4 = slope([a + h * b for a, b in zip(state, k3, strict=True)])
            state = [
                a + h / 6.0 * (b + 2.0 * c + 2.0 * d + e) for a, b, c, d, e in zip(state, k1, k2, k3, k4, strict=True)
            ]
        return [max(p, 0.0) for p in state[:-2]], state[-2], state[-1]

    def rest(self, x):
        """State of rest at the end of the curve, by implicit steps that grow."""
        h = 0.02
        for _ in range(3000):
            z = self.step(x, h)
            if z is None or max(abs(a - b) for a, b in zip(z, x, strict=True)) > 0.05:
                h *= 0.4
                if h < 1e-9:
                    return x, False
                continue
            moved = max(abs(a - b) for a, b in zip(z, x, strict=True)) / h
            x = z
            if moved < 1e-11 and h > 10.0:
                return x, True
            h = min(1.4 * h, 1e3)
        return x, False


def _formula(v, ctx):
    rows = v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    nu = [round(row["coefficient"]) for row in rows]
    if min(nu) >= 0 or max(nu) <= 0:
        raise value_error(
            CALC_ID, "the reaction needs reactants and products.", "Reactants have negative coefficients."
        )
    back = 1.0 / v["equilibrium_constant"] if v["equilibrium_constant"] is not None else 0.0
    if back * v["damkohler"] > 1e4:
        raise scope_error(CALC_ID, "the reaction backwards is too fast to follow.", "Write it the other way round.")
    kettle = _Kettle(nu, [row["volatility"] for row in rows], v["damkohler"], back)
    start = [row["fraction"] / whole for row in rows]
    fast = _Kettle(nu, kettle.alpha, v["damkohler"] * max(1.0, back), back)
    found = kettle.follow(start, v["progress"]) if fast.damkohler <= 100.0 else None
    if found is None:
        raise scope_error(
            CALC_ID,
            "the volatilities or the rates are too far apart to follow the curve.",
            "Leave out the component that stays or leaves at once, or take mechanical/X-2402 for a fast reaction.",
        )
    x, log, extent = found
    end, settled = kettle.rest(x)
    out = {f"liquid_{i}": p for i, p in enumerate(x, 1)}
    out.update({"liquid_left": 100.0 * math.exp(log), "extent": extent})
    out.update({f"end_{i}": p for i, p in enumerate(end, 1)})
    out["end_rate"] = kettle.reaction(end)
    if not settled:
        ctx.warn("slow_end", "The liquid still changed slowly when the count stopped: take the end as an estimate.")
    elif max(end) < 1.0 - 1e-5:
        ctx.warn(
            "reactive_azeotrope",
            "The curve ends at a mixture: boiling and reaction cancel there, a reactive azeotrope.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Residue curve with a slow reaction, and the kinetic azeotrope where it ends",
        version="1.0.0",
        summary=(
            "How a boiling liquid changes while it also reacts at a finite rate, for up to five components, and "
            "the composition at which the change stops: a pure component or a reactive azeotrope."
        ),
        keywords=(
            "kinetic residue curve",
            "reactive residue curve map",
            "reactive azeotrope",
            "kinetic azeotrope",
            "residue curve with reaction",
            "simultaneous reaction and boiling",
            "带反应的残余曲线",
            "反应剩余曲线",
            "反应共沸",
            "反应共沸点判别",
            "动力学控制 残余曲线",
        ),
        inputs=(
            Param(
                "components",
                "The components of the boiling liquid.",
                kind="table",
                min_rows=2,
                max_rows=5,
                fields=(
                    fraction("fraction", "Mole fraction at the start.", "z_i"),
                    Param(
                        "coefficient",
                        "Stoichiometric coefficient: negative for reactants, positive for products, 0 for an inert.",
                        symbol="ν_i",
                        whole=True,
                        hard_min=-4.0,
                        hard_max=4.0,
                    ),
                    positive("volatility", "Relative volatility, against any one component.", "1", "α_i", hard_max=1e4),
                ),
            ),
            Param(
                "damkohler",
                "Rate constant times the liquid over the vapour that leaves, kept constant.",
                symbol="Da",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "equilibrium_constant",
                "Equilibrium constant in mole fractions. Without it the reaction does not run backwards.",
                "1",
                "K_x",
                required=False,
            ),
            positive(
                "progress",
                "How far to follow the curve: vapour that has left over the liquid at that moment, added up.",
                "1",
                "τ",
                hard_max=20.0,
                default=1.0,
                default_reason="63 % boiled away without a change of moles",
            ),
        ),
        outputs=(
            Output("liquid_1", "Mole fraction of component 1 in the liquid that is left.", "1", "x_1"),
            Output("liquid_2", "Mole fraction of component 2 in the liquid that is left.", "1", "x_2"),
            Output("liquid_3", "Mole fraction of component 3 in the liquid that is left.", "1", "x_3"),
            Output("liquid_4", "Mole fraction of component 4 in the liquid that is left.", "1", "x_4"),
            Output("liquid_5", "Mole fraction of component 5 in the liquid that is left.", "1", "x_5"),
            Output("liquid_left", "Liquid that is left over the liquid at the start.", "%", "r_H"),
            Output("extent", "Extent of the reaction for each mole at the start.", "1", "ξ"),
            Output("end_1", "Mole fraction of component 1 where the curve ends.", "1", "e_1"),
            Output("end_2", "Mole fraction of component 2 where the curve ends.", "1", "e_2"),
            Output("end_3", "Mole fraction of component 3 where the curve ends.", "1", "e_3"),
            Output("end_4", "Mole fraction of component 4 where the curve ends.", "1", "e_4"),
            Output("end_5", "Mole fraction of component 5 where the curve ends.", "1", "e_5"),
            Output(
                "end_rate",
                "Reaction term at the end, 0 for a pure component or a liquid in chemical equilibrium.",
                "1",
                "r_e",
            ),
        ),
        formulas=(
            "dx_i/dτ = x_i − y_i + Da·r·(ν_i − ν_T·x_i), ν_T = Σ ν_i",
            "y_i = α_i·x_i/Σ_j α_j·x_j",
            "r = Π x_i^|ν_i| of the reactants − (1/K_x)·Π x_i^ν_i of the products",
            "d ln H/dτ = Da·r·ν_T − 1, r_H = 100·H/H_0",
            "ξ = ∫ Da·r·H/H_0 dτ",
            "e: τ → ∞, dx_i/dτ = 0",
        ),
        assumptions=(
            (
                "The vapour leaves in equilibrium and is taken away. It is produced so that Da stays the same while "
                "the liquid grows less. No reaction in the vapour."
            ),
            ("Ideal liquid: constant relative volatilities, and a rate constant that does not change along the curve."),
        ),
        limitations=(
            (
                "If the curve ends at a mixture that still reacts, this is a kinetic azeotrope: boiling and reaction "
                "cancel. A reactive column cannot give a purer bottom product from this side at the same Da."
            ),
            (
                "Da = 0 gives the plain residue curve. For Da towards infinity the liquid stays in chemical "
                "equilibrium: see mechanical/X-2402."
            ),
            "Another start can lead to another end. Try several points before you rule a product out.",
        ),
        sources=(RESIDUE,),
        related=(
            "mechanical/X-2402",
            "mechanical/X-2303",
            "mechanical/X-2401",
            "mechanical/X-2203",
        ),
        formula=_formula,
    )
)
