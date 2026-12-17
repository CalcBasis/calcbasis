"""mechanical/V-9018 — transient heating or cooling of a body by the lumped capacitance method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9018"

LUMPED = Source(
    title="Lumped capacitance method of transient conduction (heat transfer textbooks, e.g. Incropera and "
    "DeWitt, Fundamentals of Heat and Mass Transfer, chapter 5)",
    license_status="public_domain_theory",
    note="A body whose internal resistance is small beside the surface resistance (Biot number h·L_c/k below "
    "about 0.1, with L_c = volume/surface) stays nearly uniform in temperature and follows "
    "(T − T∞)/(T_0 − T∞) = exp(−t/τ), τ = ρ·c·L_c/h. Textbook result, restated from memory of the standard "
    "derivation (energy balance on the body).",
)


def _formula(v, ctx):
    h, lc = v["heat_transfer_coefficient"], v["characteristic_length"] / 1000.0
    biot = h * lc / v["conductivity"]
    tau = v["density"] * v["specific_heat"] * lc / h  # s
    t0, t_inf = v["initial_temperature"], v["ambient_temperature"]
    time, target = v["time"], v["target_temperature"]
    if (time is None) == (target is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give either the time or the target temperature.",
            hint="With time the temperature is returned; with target_temperature the time to reach it.",
        )
    out = {"time_constant": tau, "biot_number": biot}
    if time is not None:
        ratio = math.exp(-time / tau)
        out["temperature"] = t_inf + (t0 - t_inf) * ratio
        out["temperature_ratio"] = ratio
    else:
        if t0 == t_inf:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the body starts at the ambient temperature, so it never changes.",
                hint="Check the two temperatures.",
            )
        ratio = (target - t_inf) / (t0 - t_inf)
        if not 0.0 < ratio <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the target temperature ({target:g} °C) does not lie "
                f"between the initial ({t0:g} °C) and the ambient temperature ({t_inf:g} °C), which is approached "
                "but never reached.",
                hint="Choose a target strictly between the two.",
            )
        out["time_to_target"] = -tau * math.log(ratio)
        out["temperature_ratio"] = ratio
    if biot > 0.1:
        ctx.warn(
            "biot_above_limit",
            f"The Biot number is {biot:.3g}, above 0.1: the inside of the body lags its surface and this method "
            "overestimates how fast the centre responds.",
        )
    return out


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _temp(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, required=required, hard_min=-273.15, hard_max=3000.0)


register(
    Calculation(
        id=CALC_ID,
        name="Transient heating or cooling by the lumped capacitance method",
        version="1.0.0",
        summary=(
            "Temperature of a metal part, wall or small body after a given time in a fluid at another "
            "temperature, or the time to reach a temperature, with the time constant and the Biot number that "
            "tells whether the body can be treated as uniform."
        ),
        keywords=(
            "lumped capacitance",
            "transient conduction",
            "time constant",
            "Biot number",
            "heat-up time",
            "cool-down time",
            "非稳态导热",
            "集总参数法",
            "时间常数",
            "毕渥数",
            "升温时间",
        ),
        inputs=(
            _positive(
                "characteristic_length",
                "Volume over heated surface area: the thickness of a wall heated on one side, half the "
                "thickness of a plate heated on both, a quarter of the diameter of a long cylinder, a sixth of "
                "the diameter of a sphere.",
                "mm",
                "L_c",
            ),
            _positive("heat_transfer_coefficient", "Coefficient between the surface and the fluid.", "W/(m**2*K)", "h"),
            _positive("conductivity", "Thermal conductivity of the body.", "W/(m*K)", "k"),
            _positive("density", "Density of the body.", "kg/m**3", "ρ"),
            _positive("specific_heat", "Specific heat of the body.", "J/(kg*K)", "c"),
            _temp("initial_temperature", "Uniform temperature of the body at the start.", "T_0"),
            _temp("ambient_temperature", "Temperature of the fluid, constant.", "T_∞"),
            Param("time", "Time after the start (optional).", unit="s", symbol="t", required=False, hard_min=0.0),
            _temp("target_temperature", "Temperature to reach (optional, instead of the time).", "T_t", required=False),
        ),
        outputs=(
            Output("temperature", "Temperature of the body at the time given.", "degC", "T"),
            Output("time_to_target", "Time to reach the target temperature.", "s", "t_t"),
            Output("time_constant", "Time for 63.2 % of the change.", "s", "τ"),
            Output("biot_number", "Internal over surface resistance; the method needs 0.1 or less.", "1", "Bi"),
            Output("temperature_ratio", "Remaining fraction of the initial difference.", "1", "θ", intermediate=True),
        ),
        formulas=(
            "Bi = h·L_c/k, τ = ρ·c·L_c/h",
            "T = T_∞ + (T_0 − T_∞)·exp(−t/τ)",
            "t_t = −τ·ln((T_t − T_∞)/(T_0 − T_∞))",
        ),
        assumptions=("Uniform temperature in the body; constant properties, coefficient and fluid temperature.",),
        limitations=(
            "Above a Biot number of about 0.1 use a one-dimensional solution (series or charts), which is not "
            "included here.",
            "Radiation can be included only as an equivalent constant coefficient.",
        ),
        sources=(LUMPED,),
        related=("mechanical/V-9602", "mechanical/V-7015", "mechanical/V-9016"),
        formula=_formula,
    )
)
