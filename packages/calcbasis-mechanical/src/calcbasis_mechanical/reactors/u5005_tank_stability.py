"""mechanical/U-5005 — stability of a cooled stirred tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, LECTURE_STEADY_STATES, ZERO, nonnegative, own, positive, temperature
from ._thermal import HEAT_OF_REACTION, PROPERTIES, adiabatic_rise

CALC_ID = "mechanical/U-5005"


def _formula(v, ctx):
    x, tau, t = v["conversion"], v["space_time"], v["temperature"] + ZERO
    capacity = v["density"] * v["specific_heat"] * v["volume"]  # kJ/K
    rise = adiabatic_rise(v)
    a = v["order"] * x / (1.0 - x)
    b = rise * x / tau * 1000.0 * v["activation_energy"] / (GAS_CONSTANT * t * t)
    kappa = 0.06 * v["heat_transfer"] / capacity
    inert = 1.0 + v["vessel_heat"] / capacity
    away = 1.0 / tau + kappa
    damping = (1.0 + a) / tau + (away - b) / inert
    stiffness = ((1.0 + a) * away - b) / (tau * inert)
    root = damping * damping / 4.0 - stiffness
    growth = -damping / 2.0 + (math.sqrt(root) if root > 0.0 else 0.0)
    if root > 0.0 and damping > 0.0:
        # Without the loss of digits of a small difference.
        growth = -stiffness / (damping / 2.0 + math.sqrt(root))
    good = damping > 0.0 and stiffness > 0.0
    out = {"stable": 1 if good else 0, "growth": growth}
    if b > 0.0:
        out |= {"slope_ratio": away * (1.0 + a) / b, "dynamic_ratio": ((1.0 + a) * inert / tau + away) / b}
        need = max(b / (1.0 + a), b - (1.0 + a) * inert / tau) - 1.0 / tau
        out["transfer_needed"] = max(need, 0.0) * capacity / 0.06
        if need > 0.0:
            out["difference_allowed"] = rise * x / tau / need
    if root < 0.0:
        out["period"] = 2.0 * math.pi / math.sqrt(-root)
    if stiffness <= 0.0:
        ctx.warn("slope", "The slope condition fails: the reactor ignites or goes out from this state.")
    elif damping <= 0.0:
        ctx.warn("oscillation", "The dynamic condition fails: the temperature swings more and more.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stability of the steady state of a cooled stirred tank reactor",
        version="1.0.0",
        summary=(
            "Slope and dynamic condition for the stability of a steady state of a cooled stirred tank, with the "
            "damping, the period of an oscillation and the least heat transfer for a stable operation."
        ),
        keywords=(
            "CSTR stability",
            "slope condition",
            "dynamic stability",
            "limit cycle reactor",
            "temperature oscillation reactor",
            "eigenvalues steady state",
            "连续釜稳定性",
            "斜率条件",
            "动态条件",
            "温度振荡",
            "热稳定性",
            "稳态判据",
        ),
        inputs=(
            positive("space_time", "Volume over volume flow.", "min", "τ"),
            Param(
                "conversion",
                "Conversion in the steady state.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            temperature("temperature", "Temperature in the steady state.", "t"),
            Param(
                "order",
                "Order of the reaction in A.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            positive("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
            positive("concentration", "Concentration of A in the feed.", "mol/L", "C_A0"),
            HEAT_OF_REACTION,
            *PROPERTIES,
            nonnegative("heat_transfer", "Heat transfer coefficient times area.", "W/K", "U_A"),
            positive("volume", "Volume of the reactor.", "m**3", "V"),
            nonnegative(
                "vessel_heat",
                "Heat capacity of the wall and the internals that follow the temperature.",
                "kJ/K",
                "C_w",
                required=False,
                default=0.0,
                default_reason="neglected, on the safe side for oscillations of a fast reaction but not in every case",
            ),
        ),
        outputs=(
            Output(
                "slope_ratio",
                "Rise of the heat given off over rise of the heat released with the temperature: above 1 needed.",
                "1",
                "S_1",
            ),
            Output("dynamic_ratio", "Damping over self-heating: above 1 needed.", "1", "S_2"),
            Output("stable", "1 if both conditions hold, else 0.", "1", "N_s"),
            Output("growth", "Rate at which a small disturbance grows; it fades if negative.", "1/min", "λ_r"),
            Output("period", "Period of an oscillation, if there is one.", "min", "t_p"),
            Output(
                "transfer_needed",
                "Least heat transfer coefficient times area at which this steady state is stable.",
                "W/K",
                "U_n",
            ),
            Output(
                "difference_allowed",
                "Largest difference between reactor and coolant that this allows for the heat released.",
                "delta_degC",
                "Δ t_k",
            ),
        ),
        formulas=(
            "r = X/τ, a = n·X/(1 − X), b = Δt_ad·r·E_a/(R·T²), Δt_ad = (−ΔH)·C_A0/(ρ·c_p)",
            "κ = U_A/(ρ·c_p·V), m = 1 + C_w/(ρ·c_p·V)",
            "S_1 = (1/τ + κ)·(1 + a)/b > 1, S_2 = [(1 + a)/τ + (1/τ + κ)/m]·m/b > 1",
            "λ² + λ·[(1 + a)/τ + (1/τ + κ − b)/m] + [(1 + a)·(1/τ + κ) − b]/(τ·m) = 0",
        ),
        assumptions=(
            (
                "Small disturbances around the steady state; feed, flow and coolant temperature stay constant. No "
                "controller."
            ),
            "The steady state itself is given: check it with U-5003 or U-5004.",
        ),
        limitations=(
            "A stable state can still be lost by a large disturbance.",
            "A controller can hold an unstable state, but a failure then ends in ignition or extinction.",
            "Coolant that warms up in the jacket follows with a delay, which makes oscillations more likely.",
        ),
        sources=(
            LECTURE_STEADY_STATES,
            own(
                "Linear stability of mole and heat balance",
                "Eigenvalues of the balances linearized at the steady state.",
            ),
        ),
        related=(
            "mechanical/U-5003",
            "mechanical/U-5004",
            "mechanical/U-5012",
        ),
        formula=_formula,
    )
)
