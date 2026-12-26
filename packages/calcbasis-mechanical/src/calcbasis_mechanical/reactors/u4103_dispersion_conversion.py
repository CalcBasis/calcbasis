"""mechanical/U-4103 — conversion of a first order reaction with axial dispersion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MODELS_CHAPTER, bisect, exp_or_zero, one_of, positive

CALC_ID = "mechanical/U-4103"


def _rest(da, pe):
    """Logarithm of the share of A that is left."""
    q = math.sqrt(1.0 + 4.0 * da / pe)
    # Pe·(1 − q)/2, without the loss of digits for q near 1.
    power = -2.0 * da / (1.0 + q)
    below = (1.0 + q) ** 2 - (1.0 - q) ** 2 * exp_or_zero(-pe * q)
    return math.log(4.0 * q / below) + power, q


def _formula(v, ctx):
    pe, k = v["peclet"], v["rate_constant"]
    if one_of(CALC_ID, v, ("space_time", "conversion")) == "space_time":
        tau = v["space_time"]
        da = k * tau
    else:
        goal = math.log1p(-v["conversion"])
        # Between plug flow and one stirred tank.
        da = bisect(lambda x: goal - _rest(x, pe)[0], 0.0, v["conversion"] / (1.0 - v["conversion"]) * (1.0 + 1e-6))
        tau = da / k
    log, q = _rest(da, pe)
    return {
        "conversion_result": -math.expm1(log),
        "space_time_result": tau,
        "damkohler": da,
        "conversion_plug_flow": -math.expm1(-da),
        "conversion_stirred_tank": da / (1.0 + da),
        "volume_factor": da / -log if log < 0.0 else 1.0,
        "q_factor": q,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tubular reactor with axial dispersion: conversion of a first order reaction",
        version="1.0.0",
        summary=(
            "Conversion of a first order reaction in a closed tubular reactor or packed bed with mixing along its "
            "axis, or the space time needed for a conversion, and the extra volume over ideal plug flow."
        ),
        keywords=(
            "dispersion model conversion",
            "Danckwerts equation",
            "axial mixing conversion loss",
            "Peclet number conversion",
            "nonideal tubular reactor",
            "轴向扩散模型转化率",
            "丹克沃茨公式",
            "轴向返混",
            "返混影响",
            "非理想管式反应器",
        ),
        inputs=(
            positive(
                "peclet", "Peclet number of the reactor, u·L/D_a, from a tracer test or a correlation.", "1", "Pe"
            ),
            positive("rate_constant", "Rate constant of the first order reaction.", "1/min", "k_1"),
            positive("space_time", "Space time. Give this or the conversion.", "min", "τ_g", required=False),
            Param(
                "conversion",
                "Wanted conversion.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion.", "1", "X"),
            Output("space_time_result", "Space time.", "min", "τ"),
            Output("damkohler", "Damköhler number.", "1", "Da"),
            Output("conversion_plug_flow", "Conversion with ideal plug flow.", "1", "X_p"),
            Output("conversion_stirred_tank", "Conversion of one ideal stirred tank.", "1", "X_t"),
            Output(
                "volume_factor", "Volume over that of an ideal plug flow reactor for the same conversion.", "1", "R_V"
            ),
            Output("q_factor", "Factor q of the equation.", "1", "q"),
        ),
        formulas=(
            "Da = k_1·τ, q = √(1 + 4·Da/Pe)",
            "X = 1 − 4·q·e^(Pe/2)/[(1 + q)²·e^(Pe·q/2) − (1 − q)²·e^(−Pe·q/2)]",
            "X_p = 1 − e^(−Da), X_t = Da/(1 + Da)",
            "R_V = Da/(−ln(1 − X))",
        ),
        assumptions=("First order reaction, constant temperature and density, ends closed to mixing back.",),
        limitations=(
            "For second order reactions the loss is of the same size but has to be solved numerically.",
            (
                "A tube with laminar flow follows this model only if diffusion evens out the velocity, see "
                "mechanical/U-4104."
            ),
        ),
        sources=(MODELS_CHAPTER,),
        related=(
            "mechanical/U-4102",
            "mechanical/U-4104",
            "mechanical/U-4101",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
