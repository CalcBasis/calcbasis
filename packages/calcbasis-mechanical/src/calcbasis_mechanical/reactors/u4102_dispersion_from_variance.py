"""mechanical/U-4102 — Peclet number from the variance of a tracer curve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MODELS_CHAPTER, bisect, own, positive, scope_error

CALC_ID = "mechanical/U-4102"


def _closed(pe):
    """Relative variance of a closed vessel."""
    if pe < 1e-3:
        return 1.0 - pe / 3.0 + pe * pe / 12.0
    return 2.0 / pe - 2.0 / pe**2 * -math.expm1(-pe)


def _formula(v, ctx):
    spread = v["variance"] / v["mean_time"] ** 2
    if v["vessel"] == "closed":
        if spread >= 1.0 - 1e-9:
            raise scope_error(
                CALC_ID,
                "the spread is that of a stirred tank or wider, which no dispersion gives.",
                "Look for dead volume.",
            )
        low, high = 1e-9, 2.0 / spread + 10.0
        pe = bisect(lambda x: spread - _closed(x), low, high)
        tau = v["mean_time"]
    else:
        if spread >= 2.0 - 1e-9:
            raise scope_error(CALC_ID, "the spread is wider than any dispersion gives.", "Look for dead volume.")
        pe = (1.0 + math.sqrt(1.0 + 4.0 * spread)) / spread - 2.0
        tau = v["mean_time"] / (1.0 + 2.0 / pe)
    if pe < 3.0:
        ctx.warn(
            "strong_mixing", "The mixing is so strong that the dispersion model hardly fits. Compare tanks in series."
        )
    out = {"peclet": pe, "relative_variance": spread, "space_time": tau, "tanks": 1.0 / spread}
    if v["length"] is not None:
        u = v["length"] / (60.0 * tau)
        out |= {"velocity": u, "dispersion": u * v["length"] / pe}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial dispersion from a tracer curve: Peclet number",
        version="1.0.0",
        summary=(
            "Peclet number of the dispersion model from the mean and the variance of a tracer curve, for a "
            "reactor with plug flow outside its ends (closed) or with the same flow before and behind (open), and "
            "the dispersion coefficient."
        ),
        keywords=(
            "axial dispersion model",
            "Peclet number from variance",
            "Bodenstein number",
            "dispersion coefficient tracer",
            "closed vessel dispersion",
            "open vessel dispersion",
            "轴向扩散模型",
            "佩克莱数",
            "彼克列数",
            "轴向扩散系数",
            "闭式边界",
            "开式边界",
        ),
        inputs=(
            positive("mean_time", "Mean of the tracer curve.", "min", "t_m"),
            positive("variance", "Variance of the tracer curve.", "min**2", "σ_2"),
            Param(
                "vessel",
                "Closed: no mixing back across inlet and outlet. Open: tracer is put in and measured inside a longer stretch of the same flow.",
                kind="choice",
                choices=("closed", "open"),
                default="closed",
                default_reason="usual reactor between narrow pipes",
            ),
            positive("length", "Length of the reactor between the two measuring points.", "m", "L", required=False),
        ),
        outputs=(
            Output("peclet", "Peclet number of the reactor, u·L/D_a.", "1", "Pe"),
            Output("relative_variance", "Variance over the square of the mean.", "1", "s_r"),
            Output("space_time", "Space time, volume over flow.", "min", "τ"),
            Output("tanks", "Number of stirred tanks with the same spread.", "1", "N"),
            Output("velocity", "Mean velocity.", "m/s", "u"),
            Output("dispersion", "Coefficient of axial dispersion.", "m**2/s", "D_a"),
        ),
        formulas=(
            "s_r = σ_2/t_m²",
            "closed: s_r = 2/Pe − (2/Pe²)·(1 − e^(−Pe)), τ = t_m",
            "open: s_r = (2·Pe + 8)/(Pe + 2)², τ = t_m/(1 + 2/Pe)",
            "u = L/(60·τ), D_a = u·L/Pe, N = 1/s_r",
        ),
        assumptions=("The mixing along the reactor acts like diffusion with one coefficient over the whole length.",),
        limitations=(
            (
                "The model describes small deviations from plug flow. Below a Peclet number of about 3 the shape of "
                "the curve hardly fits it any more."
            ),
            "For open ends the mean of the curve is longer than volume over flow.",
        ),
        sources=(
            MODELS_CHAPTER,
            own(
                "Relative variance of the open vessel",
                "The mean and the variance of the source are joined to a relation without the space time.",
            ),
        ),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4103",
            "mechanical/U-4104",
        ),
        formula=_formula,
    )
)
