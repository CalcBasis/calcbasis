"""mechanical/U-3207 — reactor with laminar flow."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RTD_CHAPTER, bisect, one_of, own, positive, scope_error
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw
from ._thermal import gauss

CALC_ID = "mechanical/U-3207"


def _batch(n: float, x: float) -> float:
    """Conversion of a batch at the dimensionless time x = s·t."""
    if n == 1.0:
        return -math.expm1(-x)
    base = 1.0 + (n - 1.0) * x
    return 1.0 if base <= 0.0 else -math.expm1(-math.log(base) / (n - 1.0))


def _laminar(n: float, x: float) -> float:
    """Mean conversion at the dimensionless space time x; with u = w² = (τ/(2·t))² all layers weigh the same."""
    if n < 1.0:
        # Layers that react to the end: t above 1/((1 − n)·s).
        edge = min((1.0 - n) * x / 2.0, 1.0)
        return edge**2 + gauss(lambda w: 2.0 * w * _batch(n, x / (2.0 * w)), edge, 1.0)
    return gauss(lambda w: 2.0 * w * _batch(n, x / (2.0 * w)), 0.0, 1.0)


def _formula(v, ctx):
    law = RateLaw(CALC_ID, v)
    n, s = law.order, law.speed
    if one_of(CALC_ID, v, ("conversion", "space_time")) == "space_time":
        x = s * v["space_time"]
    else:
        goal = v["conversion"]
        top = 1.0
        while _laminar(n, top) < goal:
            top *= 4.0
            if top > 1e9:
                raise scope_error(CALC_ID, "the conversion is out of reach.", "Lower the conversion.")
        x = bisect(lambda y: _laminar(n, y) - goal, 0.0, top, 60)
    mean = _laminar(n, x)
    out = {
        "conversion_result": mean,
        "space_time_result": x / s,
        "conversion_plug": _batch(n, x),
        "conversion_stirred": bisect(lambda z: z - x * (1.0 - z) ** n, 0.0, 1.0),
        "conversion_centre": _batch(n, x / 2.0),
    }
    if v["flow"] is not None:
        out["volume"] = v["flow"] * x / s / 60.0
    if mean < 1.0 - 1e-12:
        rest = -math.log1p(-mean)
        plug = rest if n == 1.0 else math.expm1((n - 1.0) * rest) / (n - 1.0)
        out["volume_ratio"] = x / plug
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tubular reactor with laminar flow: conversion and volume",
        version="1.0.0",
        summary=(
            "Mean conversion in a tube with laminar flow without diffusion, where the liquid in the middle runs "
            "twice as fast as the mean, or the volume for a conversion, compared with plug flow and a stirred "
            "tank."
        ),
        keywords=(
            "laminar flow reactor",
            "LFR conversion",
            "parabolic velocity profile reactor",
            "viscous flow reactor",
            "层流反应器",
            "层流管式反应器",
            "速度分布",
            "转化率",
            "高粘度反应",
        ),
        inputs=(
            ORDER,
            *RATE_CONSTANTS,
            CONCENTRATION,
            Param(
                "conversion",
                "Wanted mean conversion. Give this or the space time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999,
                required=False,
            ),
            positive("space_time", "Volume over volume flow.", "min", "τ_g", required=False),
            positive("flow", "Volume flow, for the volume.", "m**3/h", "q", required=False),
        ),
        outputs=(
            Output("conversion_result", "Mean conversion.", "1", "X"),
            Output("space_time_result", "Space time.", "min", "τ"),
            Output("conversion_plug", "Conversion with plug flow and the same space time.", "1", "X_p"),
            Output("conversion_stirred", "Conversion in a stirred tank with the same space time.", "1", "X_s"),
            Output("conversion_centre", "Conversion of the liquid on the axis.", "1", "X_c"),
            Output("volume", "Volume.", "m**3", "V"),
            Output("volume_ratio", "Volume over that with plug flow for the same conversion.", "1", "f_V"),
        ),
        formulas=(
            "s = k·C_A0^(n−1) = r_0/C_A0",
            "X(t) = 1 − [1 + (n − 1)·s·t]^(−1/(n−1)), 1 − exp(−s·t) for n = 1",
            "X = ∫X(t)·τ²/(2·t³) dt from τ/2 to infinity",
            "X_p = X(τ), X_c = X(τ/2), V = q·τ/60",
        ),
        assumptions=(
            (
                "Parabolic velocity over the whole length, constant density and temperature, no exchange between the "
                "layers of the flow."
            ),
        ),
        limitations=(
            (
                "Diffusion across the tube makes the reactor better than here; in thin tubes with thin liquids it can "
                "come close to plug flow, see U-4104."
            ),
            "The Reynolds number must be below about 2100.",
            "If the viscosity rises with the conversion, the wall layer nearly stands still.",
        ),
        sources=(
            RTD_CHAPTER,
            own("Mean over the layers of the flow", "Each layer reacts like a batch for its own time."),
        ),
        related=(
            "mechanical/U-3201",
            "mechanical/U-4003",
            "mechanical/U-4104",
        ),
        formula=_formula,
    )
)
