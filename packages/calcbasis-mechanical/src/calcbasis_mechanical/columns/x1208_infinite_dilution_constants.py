"""mechanical/X-1208 — constants from infinite dilution."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import bisect, fraction, own, positive

CALC_ID = "mechanical/X-1208"


LIMITS = own(
    "Activity equations at infinite dilution",
    "Limits of the Margules, van Laar and Wilson equations for a vanishing amount of each component.",
)


def _wilson(first, second):
    """Constants whose limits are these two logarithms, one of them at least 0."""

    if max(abs(first), abs(second)) < 1e-9:
        return 1.0, 1.0

    def other(a):
        return 1.0 - math.log(a) - first

    top = math.exp(1.0 - first)
    low = bisect(lambda t: 1.0 - math.log(other(top * math.exp(-t))) - top * math.exp(-t) - second, 700.0, 1e-15)
    a = top * math.exp(-low)
    return a, other(a)


def _formula(v, ctx):
    a, b = math.log(v["gamma_1"]), math.log(v["gamma_2"])
    x, z = v["liquid_fraction"], 1.0 - v["liquid_fraction"]
    out = {
        "margules_12": a,
        "margules_21": b,
        "margules_gamma_1": math.exp(z * z * (a + 2.0 * (b - a) * x)),
        "margules_gamma_2": math.exp(x * x * (b + 2.0 * (a - b) * z)),
    }
    if a * b > 0.0:
        whole = a * x + b * z
        out["van_laar_gamma_1"] = math.exp(a * (b * z / whole) ** 2)
        out["van_laar_gamma_2"] = math.exp(b * (a * x / whole) ** 2)
    if max(a, b) >= 0.0:
        p, q = _wilson(a, b)
        s, t = x + p * z, z + q * x
        both = p / s - q / t
        out.update(wilson_12=p, wilson_21=q)
        out["wilson_gamma_1"] = math.exp(z * both) / s
        out["wilson_gamma_2"] = math.exp(-x * both) / t
    if max(a, b) > 2.0:
        ctx.warn("two_liquids", "Coefficients this large often mean two liquids, which Wilson cannot show.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activity model constants from infinite dilution coefficients",
        version="1.0.0",
        summary=(
            "Constants of the Margules, van Laar and Wilson equations from the two activity coefficients at "
            "infinite dilution, and what the three equations then say at any composition."
        ),
        keywords=(
            "infinite dilution activity coefficient",
            "limiting activity coefficients",
            "Wilson constants from gamma infinity",
            "van Laar constants from infinite dilution",
            "无限稀释活度系数",
            "极限活度系数",
            "由无限稀释活度系数求参数",
            "Wilson 参数 反求",
        ),
        inputs=(
            positive(
                "gamma_1", "Activity coefficient of component 1, infinitely dilute in 2.", "1", "γ_1i", hard_max=1e6
            ),
            positive(
                "gamma_2", "Activity coefficient of component 2, infinitely dilute in 1.", "1", "γ_2i", hard_max=1e6
            ),
            fraction(
                "liquid_fraction",
                "Mole fraction of component 1 at which the equations are compared.",
                "x_1",
                default=0.5,
                default_reason="where they differ much",
            ),
        ),
        outputs=(
            Output("margules_12", "Margules constant, also the van Laar constant of component 1.", "1", "A_12"),
            Output("margules_21", "Margules constant, also the van Laar constant of component 2.", "1", "A_21"),
            Output("wilson_12", "Wilson constant.", "1", "Λ_12"),
            Output("wilson_21", "Wilson constant.", "1", "Λ_21"),
            Output("margules_gamma_1", "Activity coefficient of 1 after Margules.", "1", "γ_M1"),
            Output("margules_gamma_2", "Activity coefficient of 2 after Margules.", "1", "γ_M2"),
            Output("van_laar_gamma_1", "Activity coefficient of 1 after van Laar.", "1", "γ_L1"),
            Output("van_laar_gamma_2", "Activity coefficient of 2 after van Laar.", "1", "γ_L2"),
            Output("wilson_gamma_1", "Activity coefficient of 1 after Wilson.", "1", "γ_W1"),
            Output("wilson_gamma_2", "Activity coefficient of 2 after Wilson.", "1", "γ_W2"),
        ),
        formulas=(
            "A_12 = ln γ_1i, A_21 = ln γ_2i",
            "Wilson: ln γ_1i = 1 − ln Λ_12 − Λ_21, ln γ_2i = 1 − ln Λ_21 − Λ_12",
            "Margules: ln γ_1 = x_2²·[A_12 + 2·(A_21 − A_12)·x_1], and with 1 and 2 exchanged",
            "van Laar: ln γ_1 = A_12·[A_21·x_2/(A_12·x_1 + A_21·x_2)]², and with 1 and 2 exchanged",
            "Wilson: s_1 = x_1 + Λ_12·x_2, s_2 = x_2 + Λ_21·x_1, b = Λ_12/s_1 − Λ_21/s_2",
            "ln γ_1 = −ln s_1 + x_2·b, ln γ_2 = −ln s_2 − x_1·b",
        ),
        assumptions=(
            "Both coefficients hold for the same temperature.",
            "Two constants for each equation, so nothing is left to check them against.",
        ),
        limitations=(
            (
                "The Wilson equation cannot describe two liquids: with very large coefficients look at Margules or "
                "van Laar and check for a second liquid."
            ),
            (
                "Van Laar needs both logarithms with the same sign; Wilson is given when at least one coefficient is "
                "1 or more, because otherwise several sets of constants can fit."
            ),
            "If the three results differ much at the composition of interest, measure there.",
        ),
        sources=(LIMITS,),
        related=(
            "mechanical/X-1201",
            "mechanical/X-1203",
            "mechanical/X-1204",
            "mechanical/X-1207",
        ),
        formula=_formula,
    )
)
