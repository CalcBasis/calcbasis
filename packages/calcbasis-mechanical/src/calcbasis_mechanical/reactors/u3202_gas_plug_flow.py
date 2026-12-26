"""mechanical/U-3202 — tubular gas reactor with a change of moles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    DESIGN_EQUATIONS,
    LECTURE_STOICHIOMETRY,
    RATE_INTEGRAL,
    bisect,
    fraction,
    one_of,
    positive,
    scope_error,
)
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw

CALC_ID = "mechanical/U-3202"


PIECES = 400


def _integral(f, top):
    """Integral of f(X) from 0 to top over u = −ln(1 − X), by Simpson's rule."""
    if top <= 0.0:
        return 0.0
    end = -math.log1p(-top)
    h = end / PIECES
    total = 0.0
    for i in range(PIECES + 1):
        rest = math.exp(-i * h)
        total += (1.0 if i in (0, PIECES) else 4.0 if i % 2 else 2.0) * f(1.0 - rest, rest) * rest
    return total * h / 3.0


def _formula(v, ctx):
    law, flow = RateLaw(CALC_ID, v), v["flow"]
    n, e = law.order, v["feed_fraction"] * v["mole_change"]

    def number(x):
        return _integral(lambda a, rest: ((1.0 + e * a) / rest) ** n, x)

    if one_of(CALC_ID, v, ("conversion", "volume")) == "conversion":
        x = v["conversion"]
        if x > 1.0 - 1e-9:
            raise scope_error(CALC_ID, "full conversion cannot be set as a target here.", "Ask for 0.9999 or less.")
        tau = number(x) / law.speed
        volume = flow * tau / 60.0
    else:
        volume = v["volume"]
        tau = 60.0 * volume / flow
        x = -math.expm1(-bisect(lambda u: number(-math.expm1(-u)) - law.speed * tau, 0.0, 20.0, 60))
        if x > 1.0 - 1e-8:
            raise scope_error(CALC_ID, "A is used up within this volume.", "Take a smaller volume.")
    out = {
        "volume_result": volume,
        "conversion_result": x,
        "space_time": tau,
        "residence_time": _integral(lambda a, rest: (1.0 + e * a) ** (n - 1.0) / rest**n, x) / law.speed,
        "expansion": e,
        "flow_out": flow * (1.0 + e * x),
        "concentration_out": law.c0 * (1.0 - x) / (1.0 + e * x),
        "volume_no_change": flow * law.integral(x) / law.speed / 60.0,
        "stirred_tank_volume": flow * x * ((1.0 + e * x) / (1.0 - x)) ** n / law.speed / 60.0,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tubular gas reactor with a change of the moles",
        version="1.0.0",
        summary=(
            "Volume or conversion of an ideal tubular reactor for a gas reaction of any order in A whose moles "
            "grow or shrink, with the inert gas in the feed, the true residence time and the error if the change "
            "is ignored."
        ),
        keywords=(
            "gas phase PFR",
            "variable density plug flow reactor",
            "mole change epsilon reactor",
            "cracking reactor volume",
            "expansion factor tubular reactor",
            "气相管式反应器",
            "变摩尔数反应",
            "变容过程",
            "膨胀因子",
            "裂解反应器体积",
        ),
        inputs=(
            ORDER,
            *RATE_CONSTANTS,
            CONCENTRATION,
            positive("flow", "Volume flow of the feed at the conditions of the reactor inlet.", "m**3/h", "q"),
            Param(
                "feed_fraction",
                "Mole fraction of A in the whole feed, inert gas included.",
                unit="1",
                symbol="y_A0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mole_change",
                "Change of the moles per mole of A: 1 for A → B + C, −0.5 for 2 A → B.",
                unit="1",
                symbol="δ",
                hard_min=-1.0,
                hard_max=20.0,
            ),
            fraction("conversion", "Wanted conversion of A. Give this or the volume.", "X_g", required=False),
            positive("volume", "Volume of the reactor.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("volume_result", "Volume of the reactor.", "m**3", "V"),
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("space_time", "Space time at the conditions of the inlet.", "min", "τ"),
            Output("residence_time", "True mean residence time, with the change of the flow.", "min", "t_r"),
            Output("expansion", "Relative change of the flow at full conversion.", "1", "ε"),
            Output("flow_out", "Volume flow at the outlet.", "m**3/h", "q_e"),
            Output("concentration_out", "Concentration of A at the outlet.", "mol/L", "C_A"),
            Output("volume_no_change", "Volume if the change of the moles is ignored.", "m**3", "V_n"),
            Output("stirred_tank_volume", "Volume of one stirred tank for the same conversion.", "m**3", "V_t"),
        ),
        formulas=(
            "ε = y_A0·δ, s = k·C_A0^(n−1) = r_0/C_A0",
            "C_A = C_A0·(1 − X)/(1 + ε·X), q_e = q·(1 + ε·X)",
            "τ = (1/s)·∫[(1 + ε·X)/(1 − X)]^n dX, V = q·τ/60",
            "n = 1: τ = [(1 + ε)·ln(1/(1 − X)) − ε·X]/s",
            "t_r = (1/s)·∫(1 + ε·X)^(n−1)/(1 − X)^n dX",
            "V_t = q·X·(1 + ε·X)^n/[60·s·(1 − X)^n]",
        ),
        assumptions=("Plug flow, constant temperature, no pressure drop, ideal gas, one irreversible reaction.",),
        limitations=(
            "With a pressure drop or a catalyst use mechanical/U-3206.",
            "Crackers heat the gas along the tube; the rate constant is then not one number.",
        ),
        sources=(
            DESIGN_EQUATIONS,
            LECTURE_STOICHIOMETRY,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-1003",
            "mechanical/U-3201",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
