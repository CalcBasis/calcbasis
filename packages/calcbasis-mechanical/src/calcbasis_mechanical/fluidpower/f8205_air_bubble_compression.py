"""mechanical/F-8205 — air bubble that is pressed together."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-8205"

BUBBLE = Source(
    title="CalcBasis derivation: adiabatic compression of an ideal gas",
    license_status="own_derivation",
    note="Change of state with a constant exponent; without exchange of heat it is the ratio of the specific heats.",
)


_RISES = Check(
    "pressure_rises",
    "hard",
    "The end pressure must be above the start pressure.",
    lambda v: v["end_pressure"] > v["start_pressure"],
    hint="Check that the two pressures were not swapped.",
)


def _formula(v, ctx):
    atm, power = v["atmospheric_pressure"], v["exponent"]
    if v["start_pressure"] + atm <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the start pressure lies below absolute zero pressure. No result is returned.",
            hint="A vacuum cannot be larger than the atmospheric pressure.",
        )
    ratio = (v["end_pressure"] + atm) / (v["start_pressure"] + atm)
    start = v["oil_temperature"] + 273.15
    warmer = (power - 1.0) / power
    end = start * ratio**warmer
    out = {
        "bubble_temperature": end - 273.15,
        "pressure_ratio": ratio,
        "volume_share": ratio ** (-1.0 / power),
        "diameter_share": ratio ** (-1.0 / (3.0 * power)),
    }
    limit = v["ignition_temperature"]
    if limit is not None:
        if limit <= v["oil_temperature"]:
            ctx.warn(
                "ignition_below_oil_temperature",
                "The ignition temperature lies below that of the oil: check the inputs.",
            )
        try:
            out["ignition_pressure"] = (v["start_pressure"] + atm) * ((limit + 273.15) / start) ** (1.0 / warmer) - atm
        except OverflowError:
            # nearly isothermal compression: no real pressure heats the bubble that far
            pass
        if end - 273.15 >= limit:
            ctx.warn(
                "bubble_can_ignite",
                "The bubble gets hotter than the ignition temperature: the oil mist in it can burn, which chars seals and "
                "darkens the oil.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diesel effect: temperature of an air bubble pressed together in oil",
        version="1.0.1",
        summary=(
            "Temperature an air bubble in hydraulic oil reaches when the pressure rises so fast that no heat "
            "escapes, how small it becomes, and the pressure at which it gets as hot as the ignition temperature "
            "of the oil mist."
        ),
        keywords=(
            "diesel effect hydraulic oil",
            "air bubble compression temperature",
            "micro-dieseling",
            "burnt seals from air",
            "adiabatic compression of air bubble",
            "柴油效应",
            "气泡压缩温升",
            "微燃爆",
            "密封烧焦",
            "油液发黑",
        ),
        inputs=(
            Param(
                "start_pressure",
                "Gauge pressure at which the bubble is taken along, for example in the suction line.",
                unit="bar",
                symbol="p_1",
                required=False,
                default=0.0,
                default_reason="atmospheric pressure",
                hard_min=-0.9,
            ),
            positive("end_pressure", "Gauge pressure after the rise.", "bar", "p_2"),
            Param(
                "oil_temperature",
                "Temperature of oil and bubble before the rise.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
                soft_min=-40.0,
                soft_max=150.0,
                range_reason="usual temperatures of hydraulic oil; check the unit",
            ),
            Param(
                "exponent",
                "Exponent of the change: 1.4 without exchange of heat, less for small or slow bubbles.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="air, no exchange of heat",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.4,
            ),
            Param(
                "ignition_temperature",
                "Ignition temperature of the oil mist, from the safety data sheet.",
                unit="degC",
                symbol="T_Z",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            ATMOSPHERE,
        ),
        checks=(_RISES,),
        outputs=(
            Output("bubble_temperature", "Temperature of the bubble after the rise.", "degC", "T_2"),
            Output("ignition_pressure", "Gauge pressure at which the ignition temperature is reached.", "bar", "p_Z"),
            Output("pressure_ratio", "Ratio of the absolute pressures.", "1", "r_p"),
            Output("volume_share", "Volume left of the bubble.", "1", "x_V"),
            Output("diameter_share", "Diameter left of the bubble.", "1", "x_d"),
        ),
        formulas=(
            "r_p = (p_2 + p_atm)/(p_1 + p_atm)",
            "T_2 = T_1·r_p^((n − 1)/n), absolute temperatures",
            "x_V = r_p^(−1/n), x_d = x_V^(1/3)",
            "p_Z + p_atm = (p_1 + p_atm)·(T_Z/T_1)^(n/(n − 1))",
        ),
        assumptions=(
            ("Dry air as an ideal gas with a constant exponent."),
            ("The whole bubble has one temperature, and no air dissolves."),
        ),
        limitations=(
            ("Very small bubbles lose their heat at once and stay much cooler: this is the upper limit."),
            ("Above some hundred bar air is no longer an ideal gas: read the result as an order of magnitude."),
        ),
        sources=(BUBBLE,),
        related=(
            "mechanical/F-6001",
            "mechanical/F-1204",
            "mechanical/F-7003",
            "mechanical/F-8204",
        ),
        formula=_formula,
    )
)
