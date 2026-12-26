"""mechanical/U-4101 — tanks-in-series model for the conversion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MODELS_CHAPTER, one_of, positive

CALC_ID = "mechanical/U-4101"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("variance", "tanks")) == "variance":
        n = v["mean_time"] ** 2 / v["variance"]
    else:
        n = v["tanks"]
    if n < 1.0 - 1e-9:
        ctx.warn("below_one_tank", "The spread is wider than in one stirred tank: look for a short cut or dead volume.")
    da = v["rate_constant"] * v["mean_time"]
    log = n * math.log1p(da / n)
    return {
        "conversion": -math.expm1(-log),
        "tanks_result": n,
        "damkohler": da,
        "conversion_plug_flow": -math.expm1(-da),
        "conversion_stirred_tank": da / (1.0 + da),
        "volume_factor": da / log,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Real reactor as tanks in series: conversion of a first order reaction",
        version="1.0.0",
        summary=(
            "Turns the mean and the variance of a residence time distribution into an equivalent number of "
            "stirred tanks and gives the conversion of a first order reaction, compared with an ideal tube and "
            "one ideal stirred tank."
        ),
        keywords=(
            "tanks-in-series model",
            "nonideal reactor conversion",
            "equivalent number of tanks",
            "conversion from RTD",
            "first order real reactor",
            "多釜串联模型",
            "非理想反应器转化率",
            "等效级数",
            "方差求级数",
            "实际转化率",
        ),
        inputs=(
            positive("mean_time", "Mean residence time.", "min", "t_m"),
            positive(
                "variance",
                "Variance of the residence times. Give this or the number of tanks.",
                "min**2",
                "σ_2",
                required=False,
            ),
            positive("tanks", "Equivalent number of tanks; need not be whole.", "1", "N_g", required=False),
            positive("rate_constant", "Rate constant of the first order reaction.", "1/min", "k_1"),
        ),
        outputs=(
            Output("conversion", "Conversion with this spread of the residence times.", "1", "X"),
            Output("tanks_result", "Equivalent number of tanks.", "1", "N"),
            Output("damkohler", "Damköhler number, rate constant times mean time.", "1", "Da"),
            Output("conversion_plug_flow", "Conversion of an ideal tubular reactor.", "1", "X_p"),
            Output("conversion_stirred_tank", "Conversion of one ideal stirred tank.", "1", "X_t"),
            Output(
                "volume_factor", "Volume over that of an ideal tubular reactor for the same conversion.", "1", "R_V"
            ),
        ),
        formulas=(
            "N = t_m²/σ_2",
            "Da = k_1·t_m, X = 1 − 1/(1 + Da/N)^N",
            "X_p = 1 − e^(−Da), X_t = Da/(1 + Da)",
            "R_V = Da/(−ln(1 − X))",
        ),
        assumptions=(
            (
                "First order reaction at constant temperature and density. For this order only the spread counts, not "
                "where the mixing takes place."
            ),
        ),
        limitations=(
            (
                "Below one tank the spread is wider than in a stirred tank: there is a short cut or dead volume, and "
                "the model does not describe it."
            ),
            "For other orders calculate the whole numbers of tanks on both sides with mechanical/U-3102.",
        ),
        sources=(MODELS_CHAPTER,),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4103",
            "mechanical/U-3102",
        ),
        formula=_formula,
    )
)
