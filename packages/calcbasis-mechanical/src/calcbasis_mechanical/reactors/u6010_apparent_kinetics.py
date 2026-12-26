"""mechanical/U-6010 — order and activation energy under pore diffusion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, one_of, own, positive, scope_error
from ._particles import CURVATURE, DIFFUSION_CHAPTER, FAR, effectiveness, order

CALC_ID = "mechanical/U-6010"


def _slope(shape: str, n: float, phi: float, eta: float) -> float:
    a = CURVATURE[shape]
    if n == 0.0 and phi**2 <= 2.0 * (a + 1):
        return 0.0
    if phi > FAR:
        lead = phi * math.sqrt(2.0 / (n + 1.0))
        return lead / (lead - 2.0 * a / (n + 3.0)) - 2.0
    if phi < 0.01:
        # First term of the series for a small modulus.
        return -2.0 * n * phi**2 / ((a + 1.0) * (a + 3.0))
    w = eta * phi**2 / (a + 1.0)
    return (w * (1.0 - a) + phi**2 - w * w) / (w * (1.0 + (n - 1.0) * w / 2.0)) - 2.0


def _formula(v, ctx):
    n, phi, shape = v["order"], v["modulus"], v["shape"]
    if 0.0 < n < 1.0:
        raise scope_error(CALC_ID, "orders between 0 and 1 are not covered.", "Use 0, or 1 to 3.")
    eta = effectiveness(shape, n, phi)[0]
    slope = _slope(shape, n, phi, eta)
    out = {
        "order_apparent": n + slope * (n - 1.0) / 2.0,
        "effectiveness": eta,
        "sensitivity": slope,
        "size_effect": effectiveness(shape, n, phi / 2.0)[0] / eta,
    }
    kind = one_of(CALC_ID, v, ("activation_energy", "measured_energy"), required=False)
    if kind is not None:
        if kind == "activation_energy":
            true = v["activation_energy"]
            seen = true + slope * (true - v["diffusion_energy"]) / 2.0
        else:
            seen = v["measured_energy"]
            true = (seen + slope * v["diffusion_energy"] / 2.0) / (1.0 + slope / 2.0)
            if true <= 0.0:
                raise scope_error(CALC_ID, "the true activation energy would not be positive.", "Check the energies.")
        out |= {"energy_true": true, "energy_apparent": seen}
    if slope < -0.5:
        ctx.warn("diffusion_rules", "Pore diffusion rules: test with smaller particles to find the true kinetics.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Apparent order and activation energy under pore diffusion",
        version="1.0.0",
        summary=(
            "Order and activation energy that a test with porous catalyst particles shows when diffusion in the "
            "pores slows the reaction, from the true values and the Thiele modulus, or the true activation energy "
            "from the measured one."
        ),
        keywords=(
            "apparent activation energy",
            "falsified kinetics",
            "apparent reaction order",
            "pore diffusion limitation",
            "Thiele modulus",
            "disguised kinetics",
            "表观活化能",
            "表观级数",
            "内扩散",
            "伪动力学",
            "蒂勒模数",
            "真实活化能",
        ),
        inputs=(
            positive(
                "modulus",
                "Thiele modulus with the radius of the particle or half the thickness of the slab (see U-6003).",
                "1",
                "φ",
            ),
            Param(
                "shape",
                "Shape of the particle.",
                kind="choice",
                choices=("slab", "cylinder", "sphere"),
                default="sphere",
                default_reason="usual form",
            ),
            order(),
            positive(
                "activation_energy",
                "True activation energy. Give this or the measured one.",
                "kJ/mol",
                "E_t",
                required=False,
            ),
            positive(
                "measured_energy", "Activation energy measured with the particles.", "kJ/mol", "E_m", required=False
            ),
            nonnegative(
                "diffusion_energy",
                "Activation energy of the diffusion in the pores.",
                "kJ/mol",
                "E_D",
                required=False,
                default=0.0,
                default_reason="neglected; a few kJ/mol for gases, more for liquids",
            ),
        ),
        outputs=(
            Output("order_apparent", "Order that a test shows.", "1", "n_a"),
            Output("energy_apparent", "Activation energy that a test shows.", "kJ/mol", "E_a"),
            Output("energy_true", "True activation energy.", "kJ/mol", "E"),
            Output("effectiveness", "Effectiveness factor.", "1", "η"),
            Output("sensitivity", "Slope of ln η over ln φ: 0 without, −1 with full pore diffusion.", "1", "s_φ"),
            Output("size_effect", "Rate per mass with particles of half the size over the rate now.", "1", "f_h"),
        ),
        formulas=(
            "W = η·φ²/(a + 1), a = 0 (slab), 1 (cylinder), 2 (sphere)",
            "s_φ = d ln η/d ln φ = [W·(1 − a) + φ² − W²]/[W·(1 + (n − 1)·W/2)] − 2",
            "n_a = n + s_φ·(n − 1)/2",
            "E_a = E + s_φ·(E − E_D)/2",
            "f_h = η(φ/2)/η(φ)",
        ),
        assumptions=(
            "Power law of one reactant, one temperature in the particle, no resistance of the film outside.",
            "Rate constant and diffusivity follow the Arrhenius equation.",
        ),
        limitations=(
            "Orders between 0 and 1 are not covered.",
            (
                "With control by the outer film the activation energy falls further, to a few kJ/mol, and the order "
                "becomes 1."
            ),
            (
                "The modulus is that at the conditions of the test. Over a wide range of temperature it changes and "
                "the Arrhenius plot is curved."
            ),
        ),
        sources=(
            DIFFUSION_CHAPTER,
            own(
                "Slope of the effectiveness factor",
                "Every profile in the particle follows from one curve by a change of scale, which gives the slope in closed form.",
            ),
        ),
        related=(
            "mechanical/U-6003",
            "mechanical/U-6008",
            "mechanical/U-2003",
        ),
        formula=_formula,
    )
)
