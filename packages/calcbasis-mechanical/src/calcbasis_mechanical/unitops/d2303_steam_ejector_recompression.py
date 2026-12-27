"""mechanical/D-2303 — steam use of thermal vapour recompression."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IF97,
    WATERTAP_EJECTOR,
    boiling_temperature,
    latent_heat,
    positive,
    scope_error,
    vapour_pressure,
)

CALC_ID = "mechanical/D-2303"


def motive_ratio(motive: float, suction: float, discharge: float) -> float:
    """Motive steam per kg of vapour drawn in; pressures in kPa."""
    t = boiling_temperature(CALC_ID, suction)
    pressure_factor = 3e-7 * motive**2 - 0.0009 * motive + 1.6101
    temperature_factor = 2e-8 * t**2 - 0.0006 * t + 1.0047
    ratio = 0.296 * discharge**1.19 / suction**1.04 * (motive / suction) ** 0.015
    return ratio * pressure_factor / temperature_factor


def _formula(v, ctx):
    pm = v["motive_pressure"]
    ps, pd = vapour_pressure(v["suction_temperature"]), vapour_pressure(v["discharge_temperature"])
    if not ps < pd < pm:
        raise scope_error(
            CALC_ID, "the pressures must rise from the suction over the discharge to the motive steam.", "Check them."
        )
    compression = pd / ps
    if compression < 1.89:
        raise scope_error(
            CALC_ID,
            f"the compression ratio is {compression:.3g}, below the 1.89 where the equation starts.",
            "For a smaller lift ask the maker of the ejector.",
        )
    ratio = motive_ratio(pm, ps, pd)
    if ratio > 4.0:
        raise scope_error(
            CALC_ID,
            f"{ratio:.3g} kg of motive steam per kg of vapour lie outside the equation, which ends at 4.",
            "Use a smaller lift, or two ejectors in series.",
        )
    if pm > 1500.0:
        ctx.warn(
            "high_pressure",
            "Above 1500 kPa the fit rises again with the pressure, which a real ejector does not do: the steam use is "
            "too high there. Compare with the result at 1500 kPa.",
        )
    vapor = v["vapor_flow"]
    motive = ratio * vapor
    return {
        "motive_ratio": ratio,
        "motive_steam": motive,
        "discharge_flow": motive + vapor,
        "entrainment_ratio": 1.0 / ratio,
        "compression_ratio": compression,
        "expansion_ratio": pm / ps,
        "suction_pressure": ps,
        "discharge_pressure": pd,
        "steam_saved_share": vapor / (motive + vapor),
        "heating_duty": (motive + vapor) * latent_heat(v["discharge_temperature"]) / 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal vapour recompression: motive steam of a steam ejector",
        version="1.0.1",
        summary=(
            "Motive steam that a steam jet ejector needs to raise part of the vapour of an evaporator to the "
            "pressure of its heater, and the live steam this saves."
        ),
        keywords=(
            "thermal vapor recompression",
            "steam jet ejector",
            "entrainment ratio",
            "TVR evaporator",
            "thermocompressor",
            "motive steam",
            "热力蒸汽再压缩",
            "蒸汽喷射泵",
            "引射系数",
            "热泵蒸发",
            "TVR蒸发器",
            "工作蒸汽",
        ),
        inputs=(
            positive("vapor_flow", "Vapour drawn in by the ejector.", "kg/h", "G_v"),
            Param(
                "motive_pressure",
                "Absolute pressure of the motive steam.",
                unit="kPa",
                symbol="p_m",
                hard_min=100.0,
                hard_max=3500.0,
                range_reason="range of the equation",
            ),
            Param(
                "suction_temperature",
                "Condensing temperature of the vapour drawn in, that is the boiling temperature less the boiling point rise.",
                unit="degC",
                symbol="t_v",
                hard_min=5.0,
                hard_max=150.0,
            ),
            Param(
                "discharge_temperature",
                "Condensing temperature of the mixture in the heater.",
                unit="degC",
                symbol="t_d",
                hard_min=5.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("motive_ratio", "Motive steam per kg of vapour drawn in.", "1", "R_a"),
            Output("motive_steam", "Motive steam.", "kg/h", "G_m"),
            Output("discharge_flow", "Steam to the heater.", "kg/h", "G_d"),
            Output("entrainment_ratio", "Vapour drawn in per kg of motive steam.", "1", "R_v"),
            Output("compression_ratio", "Discharge pressure over suction pressure.", "1", "R_c"),
            Output("expansion_ratio", "Motive pressure over suction pressure.", "1", "R_x"),
            Output("suction_pressure", "Absolute pressure at the suction.", "kPa", "p_v"),
            Output("discharge_pressure", "Absolute pressure at the discharge.", "kPa", "p_d"),
            Output("steam_saved_share", "Share of the heating steam that is recovered vapour.", "1", "y_s"),
            Output("heating_duty", "Heat of the steam to the heater when it condenses.", "kW", "q"),
        ),
        formulas=(
            "p_v = p_s(t_v), p_d = p_s(t_d)",
            "R_a = 0.296·p_d^1.19/p_v^1.04·(p_m/p_v)^0.015·f_p/f_t, pressures in kPa",
            "f_p = 3·10⁻⁷·p_m² − 0.0009·p_m + 1.6101",
            "f_t = 2·10⁻⁸·t_v² − 0.0006·t_v + 1.0047",
            "G_m = R_a·G_v, G_d = G_m + G_v, R_v = 1/R_a",
            "R_c = p_d/p_v, R_x = p_m/p_v, y_s = G_v/G_d, q = G_d·r(t_d)/3600",
        ),
        assumptions=(("Water vapour without air is drawn in, and the motive steam is dry and saturated."),),
        limitations=(
            (
                "The equation is a fit to a chart for ejectors at their design point. An ejector gives much less "
                "at another discharge pressure; the maker must confirm it."
            ),
            (
                "The motive steam ends up in the heater, so the plant makes more condensate than it evaporates "
                "from the liquor of this effect."
            ),
            "The equation covers compression ratios from 1.89 and up to 4 kg of motive steam per kg of vapour. Other cases are refused.",
        ),
        sources=(
            WATERTAP_EJECTOR,
            IF97,
        ),
        related=(
            "mechanical/D-2301",
            "mechanical/D-2106",
            "mechanical/D-2202",
        ),
        formula=_formula,
    )
)
