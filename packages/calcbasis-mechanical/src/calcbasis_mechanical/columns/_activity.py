"""Activity coefficients of a mixture of two components from two constants."""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import own, value_error

MODELS = ("margules", "van_laar", "wilson")
ACTIVITY = own(
    "Activity coefficients from an excess Gibbs energy with two constants",
    "Margules, van Laar and Wilson are definitions of the excess Gibbs energy; the coefficients are derived from it by "
    "differentiation. The constants belong to the user, with their source.",
)
MODEL = Param(
    "model",
    "Equation for the excess Gibbs energy. The constants are A_12 = ln γ_1 and A_21 = ln γ_2 at infinite dilution for "
    "margules and van_laar, and Λ_12 and Λ_21 for wilson.",
    kind="choice",
    choices=MODELS,
)
CONSTANTS = (
    Param("constant_12", "First constant of the model: A_12 or Λ_12.", symbol="A_12", hard_min=-20.0, hard_max=20.0),
    Param("constant_21", "Second constant of the model: A_21 or Λ_21.", symbol="A_21", hard_min=-20.0, hard_max=20.0),
)


def check_constants(calc_id: str, model: str, a12: float, a21: float) -> None:
    if model == "wilson" and min(a12, a21) <= 0.0:
        raise value_error(calc_id, "the constants of Wilson are positive.", "Enter Λ_12 and Λ_21, not the energies.")
    if model == "van_laar" and a12 * a21 <= 0.0 and (a12, a21) != (0.0, 0.0):
        raise value_error(
            calc_id, "the constants of van Laar need the same sign.", "Use the Margules equation for such a mixture."
        )


def log_gammas(model: str, a12: float, a21: float, x1: float) -> tuple[float, float]:
    x2 = 1.0 - x1
    if model == "margules":
        return x2**2 * (a12 + 2.0 * (a21 - a12) * x1), x1**2 * (a21 + 2.0 * (a12 - a21) * x2)
    if model == "van_laar":
        both = a12 * x1 + a21 * x2
        return (a12 * (a21 * x2 / both) ** 2, a21 * (a12 * x1 / both) ** 2) if both else (0.0, 0.0)
    s1, s2 = x1 + a12 * x2, x2 + a21 * x1
    pull = a12 / s1 - a21 / s2
    return x2 * pull - math.log(s1), -x1 * pull - math.log(s2)


def splits(model: str, a12: float, a21: float) -> bool:
    """Whether the model gives two liquids at any composition: d(ln x_1·γ_1)/dx_1 < 0."""
    h = 1e-5
    for i in range(1, 200):
        x = i / 200.0
        rise = (log_gammas(model, a12, a21, x + h)[0] - log_gammas(model, a12, a21, x - h)[0]) / (2.0 * h)
        if 1.0 / x + rise < 0.0:
            return True
    return False
