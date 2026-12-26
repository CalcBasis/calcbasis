"""mechanical/U-5101 — adiabatic tubular reactor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, LECTURE_EQUILIBRIUM, ZERO, bisect, one_of, positive, scope_error, temperature
from ._equilibrium import vant_hoff
from ._thermal import HOT_KINETICS, HotRate, gauss, highest, march

CALC_ID = "mechanical/U-5101"


def _formula(v, ctx):
    rate = HotRate(CALC_ID, v)
    t0 = v["feed_temperature"] + ZERO
    gas, k_ref, heat = v["phase"] == "gas", v["equilibrium_constant"], 1000.0 * v["reaction_enthalpy"]
    if not gas and v["expansion"] != 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: a liquid does not expand.", hint="Set phase to gas.")
    if k_ref is not None and rate.order != 1.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the reversible reaction is first order.", hint="Set order to 1.")
    if t0 + min(rate.rise, 0.0) <= 0.0:
        raise scope_error(CALC_ID, "the stream would cool below absolute zero.", "Heat the feed.")

    def driving(x):
        """Rate over s(T)·C_A0."""
        t = t0 + rate.rise * x
        swell = (1.0 + v["expansion"] * x) * t / t0 if gas else 1.0
        if k_ref is None:
            return ((1.0 - x) / swell) ** rate.order
        log = min(max(vant_hoff(math.log(k_ref), rate.t_ref, heat, 0.0, t), -600.0), 600.0)
        return (1.0 - x - x * math.exp(-log)) / swell

    def speed(x):
        return max(rate.speed(t0 + rate.rise * x) * driving(x), 0.0)

    limit = 1.0 if k_ref is None else bisect(lambda x: -driving(x), 0.0, 1.0)

    # w = −ln(1 − X/limit) keeps the approach to equilibrium smooth.
    def slowness(w):
        x = -limit * math.expm1(-w)
        r = speed(x)
        return limit * math.exp(-w) / r if r > 0.0 else math.inf

    if one_of(CALC_ID, v, ("conversion", "volume")) == "conversion":
        x = v["conversion"]
        if x >= limit:
            raise scope_error(
                CALC_ID, f"the equilibrium stops the reaction at a conversion of {limit:.4g}.", "Ask for less, or cool."
            )
        tau = gauss(slowness, 0.0, -math.log1p(-x / limit), 2000)
        if math.isinf(tau):
            raise scope_error(CALC_ID, "the reaction does not run at this temperature.", "Heat the feed.")
    else:
        tau = 60.0 * v["volume"] / v["flow"]
        end = march(slowness, -math.log(1e-4), tau)
        if end is None:
            raise scope_error(CALC_ID, "the volume is far larger than the reaction needs.", "Give a smaller volume.")
        x = -limit * math.expm1(-end)
    out = {
        "volume_result": v["flow"] * tau / 60.0,
        "conversion_result": x,
        "outlet_temperature": t0 + rate.rise * x - ZERO,
        "space_time": tau,
        "rise_full": rate.rise,
        "fastest_conversion": highest(speed, 0.0, x),
        "volume_tank": v["flow"] * x / speed(x) / 60.0,
    }
    if k_ref is not None:
        out["conversion_equilibrium"] = limit
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic tubular reactor or fixed bed: volume and temperature",
        version="1.0.0",
        summary=(
            "Volume of an adiabatic plug flow reactor or fixed bed for a wanted conversion, or conversion in a "
            "given volume, with the temperature that follows the conversion, for liquids and gases, also with a "
            "reversible reaction."
        ),
        keywords=(
            "adiabatic plug flow reactor",
            "adiabatic fixed bed volume",
            "adiabatic PFR",
            "reactor volume with temperature change",
            "exothermic reversible plug flow",
            "绝热管式反应器",
            "绝热固定床",
            "平推流反应器",
            "反应器体积",
            "可逆放热反应",
        ),
        inputs=(
            Param(
                "phase",
                "Liquid of constant density, or gas at constant pressure that expands with temperature and moles.",
                kind="choice",
                choices=("liquid", "gas"),
                default="liquid",
                default_reason="constant density",
            ),
            *HOT_KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            temperature("feed_temperature", "Temperature of the feed.", "t_0"),
            Param(
                "expansion",
                "Relative change of the volume by the moles at complete conversion, for a gas.",
                unit="1",
                symbol="ε",
                hard_min=-0.99,
                hard_max=10.0,
                required=False,
                default=0.0,
                default_reason="same number of moles",
            ),
            positive(
                "equilibrium_constant",
                "Equilibrium constant C_P/C_A at the reference temperature, for a first order reaction A ⇌ P.",
                "1",
                "K_R",
                required=False,
            ),
            Param(
                "conversion",
                "Wanted conversion. Give this or the volume.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
            positive("volume", "Volume of the reactor or the bed.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("volume_result", "Volume of the reactor.", "m**3", "V"),
            Output("conversion_result", "Conversion at the outlet.", "1", "X"),
            Output("outlet_temperature", "Temperature at the outlet.", "degC", "t"),
            Output("space_time", "Volume over the feed flow.", "min", "τ"),
            Output("rise_full", "Adiabatic rise at complete conversion.", "delta_degC", "Δ t_ad"),
            Output("conversion_equilibrium", "Conversion at the adiabatic equilibrium.", "1", "X_e"),
            Output("fastest_conversion", "Conversion at which the reaction is fastest.", "1", "X_m"),
            Output("volume_tank", "Volume of a stirred tank for the same conversion.", "m**3", "V_T"),
        ),
        formulas=(
            "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0",
            "Δt_ad = 1000·(−ΔH)·C_A0/(ρ·c_p), T = T_0 + X·Δt_ad",
            "c = (1 − X)/v, v = (1 + ε·X)·T/T_0 for a gas, v = 1 for a liquid",
            "g = c^n, or (1 − X − X/K)/v with ln(K/K_R) = (ΔH/R)·(1/T_R − 1/T)",
            "τ = ∫dX/[s(T)·g] from 0 to X, V = q·τ/60, V_T = q·X/[60·s(T)·g(X)]",
        ),
        assumptions=(
            "Plug flow, no loss of heat, no back-mixing, constant heat capacity of the stream per mass.",
            "For a fixed bed the rate counts per volume of the bed and contains the diffusion in the pellets.",
        ),
        limitations=(
            "The pressure is constant; a large pressure drop lowers the rate of a gas reaction.",
            (
                "A tube that starts cold can stay cold for most of its length: small errors of the activation energy "
                "then change the volume very much."
            ),
        ),
        sources=(
            LECTURE_EQUILIBRIUM,
            DESIGN_EQUATIONS,
        ),
        related=(
            "mechanical/U-3202",
            "mechanical/U-5002",
            "mechanical/U-5103",
            "mechanical/U-1205",
        ),
        formula=_formula,
    )
)
