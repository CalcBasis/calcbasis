"""mechanical/X-3203 — point, Murphree and overall efficiency from transfer units."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._billet import HANDBOOK
from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-3203"


POINT = own(
    "Balance of the liquid that flows across a tray with dispersion",
    "Solution of (1/Pe)·x'' − x' − λ·E_P·(x − x_e) = 0 along the tray; the limits are the mixed tray and plug flow.",
)


def _formula(v, ctx):
    s, peclet = v["stripping_factor"], v["peclet"]
    if (v["mixing"] == "partly") != (peclet is not None):
        raise CalcError(
            "missing_input" if peclet is None else "invalid_value",
            f"{CALC_ID}: the Peclet number belongs to a partly mixed tray, and only to that one.",
            hint="Give peclet with mixing = partly, or leave it out.",
        )
    units = 1.0 / (1.0 / v["gas_units"] + s / v["liquid_units"])
    point = -math.expm1(-units)
    if v["mixing"] == "mixed":
        gain = 1.0
    elif v["mixing"] == "plug":
        gain = math.expm1(s * point) / (s * point)
    else:
        # the rationalised root keeps small values exact
        eta = 2.0 * s * point / (1.0 + math.sqrt(1.0 + 4.0 * s * point / peclet))
        both = eta + peclet
        gain = -math.expm1(-both) / (both * (1.0 + both / eta)) + math.expm1(eta) / (eta * (1.0 + eta / both))
    tray = gain * point
    if s * point > 20.0:
        raise scope_error(CALC_ID, "the stripping factor is so large that the liquid is exhausted.", "Check it.")
    overall = tray if abs(s - 1.0) < 1e-9 else math.log1p(tray * (s - 1.0)) / math.log(s)
    if tray > 1.2:
        ctx.warn("high", "Real trays seldom get above 1.2; dead zones and remixing take away the gain.")
    return {
        "overall_units": units,
        "liquid_resistance": units * s / v["liquid_units"],
        "point_efficiency": point,
        "tray_efficiency": tray,
        "mixing_gain": gain,
        "overall_efficiency": overall,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Point efficiency, Murphree efficiency and overall efficiency of a tray from transfer units",
        version="1.0.0",
        summary=(
            "How far a tray gets towards equilibrium: at one point from the transfer units in gas and liquid, for "
            "the whole tray with the mixing of the liquid on it, and for a section of the column."
        ),
        keywords=(
            "point efficiency",
            "Murphree tray efficiency",
            "transfer units on a tray",
            "liquid mixing on a tray",
            "Lewis overall efficiency",
            "Peclet number tray",
            "点效率",
            "板效率",
            "气相传质单元数 塔板",
            "液体混合 塔板",
            "彼克列数",
        ),
        inputs=(
            positive("gas_units", "Transfer units of the gas on the tray.", "1", "N_G", hard_max=1000.0),
            positive("liquid_units", "Transfer units of the liquid on the tray.", "1", "N_L", hard_max=1000.0),
            positive(
                "stripping_factor",
                "Slope of the equilibrium times vapour over liquid, λ = m·V/L.",
                "1",
                "λ",
                hard_max=100.0,
            ),
            Param(
                "mixing",
                "Liquid on the tray: mixed throughout, plug flow without mixing, or partly mixed.",
                kind="choice",
                choices=("mixed", "plug", "partly"),
            ),
            positive(
                "peclet",
                "Peclet number of the liquid across the tray, for a partly mixed one.",
                "1",
                "Pe",
                required=False,
                hard_max=1000.0,
            ),
        ),
        outputs=(
            Output("overall_units", "Overall transfer units of the gas.", "1", "N_OG"),
            Output("liquid_resistance", "Share of the resistance in the liquid.", "1", "s_L"),
            Output("point_efficiency", "Point efficiency.", "1", "E_P"),
            Output("tray_efficiency", "Murphree efficiency of the tray for the vapour.", "1", "E_M"),
            Output("mixing_gain", "Tray over point efficiency.", "1", "g_M"),
            Output("overall_efficiency", "Overall efficiency of a section with constant λ.", "1", "E_O"),
        ),
        formulas=(
            "1/N_OG = 1/N_G + λ/N_L",
            "E_P = 1 − exp(−N_OG)",
            "mixed: E_M = E_P",
            "plug: E_M = [exp(λ·E_P) − 1]/λ",
            "partly: η = (Pe/2)·[(1 + 4·λ·E_P/Pe)^0.5 − 1]",
            "E_M/E_P = [1 − e^(−η − Pe)]/{(η + Pe)·[1 + (η + Pe)/η]} + (e^η − 1)/{η·[1 + η/(η + Pe)]}",
            "E_O = ln[1 + E_M·(λ − 1)]/ln λ",
        ),
        assumptions=(
            "The vapour that enters the tray is mixed, and the point efficiency is the same over the whole tray.",
            "The equilibrium is straight over the tray.",
            "Partly mixed: dispersion along the path of the liquid, no return across the outlet weir.",
        ),
        limitations=(
            "Entrainment and weeping lower the efficiency further.",
            "The transfer units must be known; correlations for them scatter by a third and more.",
            "Wide trays with dead zones at the wall do worse than plug flow promises.",
        ),
        sources=(
            HANDBOOK,
            POINT,
        ),
        related=(
            "mechanical/X-3208",
            "mechanical/X-2008",
            "mechanical/X-5101",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
