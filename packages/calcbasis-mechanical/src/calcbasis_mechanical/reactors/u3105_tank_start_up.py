"""mechanical/U-3105 — start-up of a stirred tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LECTURE_HOT_BATCH, exp_or_zero, missing, nonnegative, own, positive

CALC_ID = "mechanical/U-3105"


def _formula(v, ctx):
    if v["space_time"] is not None:
        if v["volume"] is not None or v["flow"] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: too many inputs.", hint="Give space_time or volume and flow.")
        tau = v["space_time"]
    elif v["volume"] is None or v["flow"] is None:
        raise missing(CALC_ID, "the space time is missing.", "Give space_time, or volume and flow.")
    else:
        tau = 60.0 * v["volume"] / v["flow"]
    speed = 1.0 + v["rate_constant"] * tau
    steady = v["concentration"] / speed
    settle = -tau * math.log1p(-v["approach"]) / speed
    out = {
        "settling_time": settle,
        "steady_concentration": steady,
        "steady_conversion": v["rate_constant"] * tau / speed,
        "space_time_used": tau,
        "turnovers": settle / tau,
    }
    if v["time"] is not None:
        fade = exp_or_zero(-speed * v["time"] / tau)
        out["concentration_time"] = steady + (v["start_concentration"] - steady) * fade
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Start-up of a stirred tank reactor: time to steady state",
        version="1.0.0",
        summary=(
            "Time until a full stirred tank with a first order reaction comes close to its steady state after the "
            "feed starts or changes, and the concentration after a given time."
        ),
        keywords=(
            "CSTR start-up time",
            "time to steady state",
            "transient stirred tank",
            "feed step change",
            "连续釜开车",
            "达到稳态时间",
            "非稳态",
            "开车时间",
            "切换进料",
        ),
        inputs=(
            nonnegative("rate_constant", "First order rate constant; 0 for mixing without a reaction.", "1/min", "k_1"),
            nonnegative("concentration", "Concentration of A in the feed.", "mol/L", "C_A0"),
            nonnegative(
                "start_concentration",
                "Concentration of A in the tank at the start.",
                "mol/L",
                "C_s",
                required=False,
                default=0.0,
                default_reason="tank filled with solvent",
            ),
            positive(
                "space_time", "Volume over volume flow. Give this, or volume and flow.", "min", "τ_g", required=False
            ),
            positive("volume", "Volume of the liquid.", "m**3", "V", required=False),
            positive("flow", "Volume flow.", "m**3/h", "q", required=False),
            Param(
                "approach",
                "Share of the way from the start to the steady state.",
                unit="1",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
                default=0.99,
                default_reason="usual measure for the steady state",
            ),
            nonnegative("time", "Time for which the concentration is wanted.", "min", "t_g", required=False),
        ),
        outputs=(
            Output("settling_time", "Time for this share of the way.", "min", "t_f"),
            Output("steady_concentration", "Concentration in the steady state.", "mol/L", "C_e"),
            Output("steady_conversion", "Conversion in the steady state.", "1", "X_e"),
            Output("concentration_time", "Concentration after the given time.", "mol/L", "C_t"),
            Output("space_time_used", "Space time.", "min", "τ"),
            Output("turnovers", "Tank volumes of feed until then.", "1", "N_V"),
        ),
        formulas=(
            "τ = τ_g, or 60·V/q",
            "C_e = C_A0/(1 + k_1·τ), X_e = k_1·τ/(1 + k_1·τ)",
            "C_t = C_e + (C_s − C_e)·exp[−(1 + k_1·τ)·t/τ]",
            "t_f = −τ·ln(1 − f_a)/(1 + k_1·τ), N_V = t_f/τ",
        ),
        assumptions=("The tank is full from the start, ideally mixed, with constant flow and temperature.",),
        limitations=(
            "A heat balance makes the way to the steady state longer and can overshoot.",
            "A product that only forms from A reaches its steady state later, after about 4 to 5 space times.",
        ),
        sources=(
            LECTURE_HOT_BATCH,
            own("Unsteady mole balance of the stirred tank", "Linear equation of first order, solved in closed form."),
        ),
        related=(
            "mechanical/U-3101",
            "mechanical/U-3102",
        ),
        formula=_formula,
    )
)
