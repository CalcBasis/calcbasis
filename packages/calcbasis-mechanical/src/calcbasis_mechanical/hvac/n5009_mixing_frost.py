"""mechanical/N-5009 — mixed air in winter: frost, fog and preheating."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    condensation_temperature,
    enthalpy,
    humidity_from,
    own,
    relative_humidity,
    scope_error,
)

CALC_ID = "mechanical/N-5009"


def _temperature(h: float, w: float) -> float:
    return (h - 2501.0 * w) / (1.006 + 1.86 * w)


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    tr, wr = humidity_from(CALC_ID, v, "return_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    share_o, least = v["fresh_share"], v["least_temperature"]
    if to >= tr:
        raise scope_error(CALC_ID, "the fresh air is not colder than the return air.", "This is the winter case.")
    if tr < least:
        raise scope_error(CALC_ID, "the return air is colder than the least temperature.", "Check least_temperature.")
    hr, ho = enthalpy(tr, wr), enthalpy(to, wo)

    def mixed(x: float) -> float:
        return _temperature(x * ho + (1.0 - x) * hr, x * wo + (1.0 - x) * wr)

    tm, wm = mixed(share_o), share_o * wo + (1.0 - share_o) * wr
    humid = relative_humidity(tm, wm, pressure)
    dew = condensation_temperature(pressure * wm / (MOLAR_RATIO + wm)) if wm > 0.0 else tm
    fog = humid > 1.0 + 1e-6
    final = max(tm, least, dew if fog else tm)
    out = {
        "mixed_temperature": tm,
        "mixed_humidity": wm,
        "mixed_relative_humidity": humid,
        "final_temperature": final,
        "preheat_temperature": to,
        "preheat": 0.0,
        "largest_share": 1.0 if to >= least else bisect(lambda x: least - mixed(x), 0.0, 1.0),
    }
    if fog:
        ctx.warn("fog", "The mixture is above saturation: fog forms and wets the filter.")
    if tm < least:
        ctx.warn("too_cold", "The mixture is colder than the least temperature. Preheat the fresh air.")
    if to < 0.0:
        ctx.warn("layers", "Fresh air below 0 °C may reach the coil in layers. Keep the frost protection.")
    if final > tm and share_o > 0.0:
        heated = (enthalpy(final, wm) - (1.0 - share_o) * hr) / share_o
        out["preheat_temperature"] = _temperature(heated, wo)
        out["preheat"] = share_o * v["supply_flow"] * (heated - ho)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mixing fresh and return air in winter: frost, fog and preheat",
        version="1.0.0",
        summary=(
            "Temperature of the mixture of cold fresh air and return air, whether it is too cold for the coils or "
            "forms fog, the largest share of fresh air without preheating, and the preheat that avoids both."
        ),
        keywords=(
            "mixed air temperature winter",
            "freeze protection",
            "preheat coil",
            "fog in mixing box",
            "minimum mixed air temperature",
            "coil freezing",
            "混合风温度",
            "新风预热",
            "防冻",
            "混合结露",
            "预热量",
            "冬季新回风混合",
        ),
        inputs=(
            *air_inputs("return_", "return air", "_r"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            Param(
                "supply_flow",
                "Mass flow of the mixture (dry air).",
                unit="kg/s",
                symbol="m_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("fresh_share", "Share of the fresh air.", symbol="x_o", hard_min=0.0, hard_max=1.0),
            Param(
                "least_temperature",
                "Lowest temperature of the mixture that is accepted.",
                unit="degC",
                symbol="t_l",
                hard_min=-20.0,
                hard_max=30.0,
                default=5.0,
                default_reason="5 K above freezing",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("mixed_temperature", "Temperature of the mixture without preheating.", "degC", "t_m"),
            Output("mixed_humidity", "Water in the mixture.", "1", "W_m"),
            Output(
                "mixed_relative_humidity",
                "Relative humidity of the mixture without preheating; more than 1 means fog.",
                "1",
                "φ_m",
            ),
            Output("largest_share", "Largest share of fresh air without preheating.", "1", "x_m"),
            Output("preheat_temperature", "Temperature to which the fresh air must be heated.", "degC", "t_p"),
            Output("preheat", "Heat for the fresh air.", "kW", "Q_p"),
            Output("final_temperature", "Temperature of the mixture with preheating.", "degC", "t_f"),
        ),
        formulas=(
            "h_m = x_o·h_o + (1 − x_o)·h_r, W_m = x_o·W_o + (1 − x_o)·W_r",
            "t_m = (h_m − 2501·W_m)/(1.006 + 1.86·W_m)",
            "φ_m = φ(t_m, W_m)",
            "t_f = max(t_m, t_l, t(φ = 1, W_m))",
            "h_p = [h(t_f, W_m) − (1 − x_o)·h_r]/x_o, t_p = (h_p − 2501·W_o)/(1.006 + 1.86·W_o)",
            "Q_p = x_o·m_s·(h_p − h_o)",
            "x_m: t_m(x_m) = t_l",
        ),
        assumptions=(
            "Both air streams mix fully. Heat of the fan is left out.",
            "The preheater adds no water.",
        ),
        limitations=(
            (
                "In real mixing boxes the streams stay apart. Air below 0 °C can reach a coil although the mean is "
                "warm enough, so keep a frost thermostat and water flow."
            ),
            "Fog that settles wets filters. The largest share looks at the temperature only, not at fog.",
            "The heat to warm the mixture up to the supply air comes on top: see mechanical/N-5007.",
        ),
        sources=(
            PSYCHROLIB,
            own(
                "Mixing of two air streams",
                "Balance of heat and water; the mixture must be warm enough and not above saturation.",
            ),
        ),
        related=(
            "mechanical/N-5007",
            "mechanical/N-5202",
            "mechanical/N-5102",
        ),
        formula=_formula,
    )
)
