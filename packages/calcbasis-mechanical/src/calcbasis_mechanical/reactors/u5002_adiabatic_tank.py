"""mechanical/U-5002 — adiabatic stirred tank reactor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_EQUILIBRIUM, LECTURE_STEADY_STATES, ZERO, one_of, positive, scope_error, temperature
from ._thermal import HOT_KINETICS, CooledTank, HotRate

CALC_ID = "mechanical/U-5002"


def _formula(v, ctx):
    rate = HotRate(CALC_ID, v)
    t0 = v["feed_temperature"] + ZERO
    given = one_of(CALC_ID, v, ("conversion", "volume"))
    if given == "conversion":
        x = v["conversion"]
        t = t0 + x * rate.rise
        if t <= 0.0:
            raise scope_error(CALC_ID, "the feed is too cold for this heat uptake.", "Heat the feed.")
        speed = rate.speed(t)
        if speed <= 0.0:
            raise scope_error(CALC_ID, "the reaction does not run at this temperature.", "Heat the feed.")
        tau = x / (speed * rate.law.shape(x))
    else:
        tau = 60.0 * v["volume"] / v["flow"]
    states = CooledTank(rate, tau, 0.0, t0).states(t0)
    if given == "volume":
        if not states:
            raise scope_error(CALC_ID, "no steady state was found.", "Check the data.")
        x, t, _ = states[-1]
    out = {
        "conversion_result": x,
        "temperature_result": t - ZERO,
        "volume_result": v["flow"] * tau / 60.0,
        "space_time": tau,
        "rise_full": rate.rise,
        "heat_released": -v["reaction_enthalpy"] * v["concentration"] * v["flow"] * x / 3.6,
        "steady_states": len(states),
    }
    if any(not stable and abs(y - x) < 1e-6 * x for y, _, stable in states):
        ctx.warn("unstable", "This steady state is unstable: without control the tank runs cold or hot by itself.")
    if len(states) > 1:
        out["conversion_cold"] = states[0][0]
        out["temperature_cold"] = states[0][1] - ZERO
        ctx.warn("several_steady_states", "The tank can also run cold or unstable. See mechanical/U-5004.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic stirred tank reactor: temperature, conversion and volume",
        version="1.0.0",
        summary=(
            "Operating temperature and volume of a continuous stirred tank without cooling for a wanted "
            "conversion, or conversion and temperature of a given volume with a warning if a cold steady state "
            "exists as well."
        ),
        keywords=(
            "adiabatic CSTR",
            "stirred tank energy balance",
            "operating temperature CSTR",
            "continuous stirred tank exothermic",
            "绝热连续釜",
            "全混流反应器",
            "操作温度",
            "热量衡算",
            "放热反应连续釜",
        ),
        inputs=(
            *HOT_KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            temperature("feed_temperature", "Temperature of the feed.", "t_0"),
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
            positive("volume", "Volume of the mixture.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("conversion_result", "Conversion of A; in the hot state if there are several.", "1", "X"),
            Output("temperature_result", "Temperature of the tank.", "degC", "t"),
            Output("volume_result", "Volume of the mixture.", "m**3", "V"),
            Output("space_time", "Space time.", "min", "τ"),
            Output("rise_full", "Adiabatic rise at complete conversion.", "delta_degC", "Δ t_ad"),
            Output("heat_released", "Heat released by the reaction.", "kW", "Q_r"),
            Output("steady_states", "Number of steady states with this volume.", "1", "N_s"),
            Output("conversion_cold", "Conversion in the cold steady state, if there are several.", "1", "X_c"),
            Output("temperature_cold", "Temperature in the cold steady state.", "degC", "t_l"),
        ),
        formulas=(
            "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0",
            "g = (1 − X)^n, Δt_ad = 1000·(−ΔH)·C_A0/(ρ·c_p)",
            "t = t_0 + X·Δt_ad",
            "τ = X/[s(T)·g(X)], V = q·τ/60",
            "Q_r = −ΔH·C_A0·q·X/3.6",
        ),
        assumptions=(
            (
                "One reaction of A with a power law, constant density and specific heat capacity, heat of reaction "
                "independent of the temperature."
            ),
            "The tank is ideally mixed and has no cooling and no losses.",
        ),
        limitations=(
            (
                "Which steady state is reached depends on the start-up. A cold start ends in the cold state if there "
                "is one."
            ),
            (
                "If the temperature lies above the boiling point, the pressure must hold the liquid or the feed must "
                "be colder."
            ),
        ),
        sources=(
            LECTURE_EQUILIBRIUM,
            LECTURE_STEADY_STATES,
        ),
        related=(
            "mechanical/U-3002",
            "mechanical/U-5003",
            "mechanical/U-5004",
            "mechanical/U-5101",
        ),
        formula=_formula,
    )
)
