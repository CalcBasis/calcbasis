"""mechanical/Q-8104 — oil injection and discharge temperature of a screw compressor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import BALANCE, STEAM_IN_GAS, WATER, one_of, ordered, scope_error
from .q7010_intercooler_condensate import dew_point

CALC_ID = "mechanical/Q-8104"


def _formula(v, ctx):
    power, t1, oil_in = v["shaft_power"], v["suction_temperature"], v["oil_temperature"]
    gas = v["gas_flow"] / 3600.0 * v["gas_specific_heat"]  # kW/K
    per_flow = v["oil_density"] * v["oil_specific_heat"] / 60000.0  # kW/K for each litre per minute
    if one_of(CALC_ID, v, ("discharge_temperature", "oil_flow")) == "discharge_temperature":
        t2 = v["discharge_temperature"]
        if t2 <= oil_in:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the oil must be colder than the discharge.", hint="It takes up the heat."
            )
        rest = power - gas * (t2 - t1)
        if rest <= 0.0:
            raise scope_error(
                CALC_ID, "the gas alone takes the whole power below this temperature.", "No oil is needed for cooling."
            )
        flow = rest / (per_flow * (t2 - oil_in))
    else:
        flow = v["oil_flow"]
        t2 = (power + gas * t1 + per_flow * flow * oil_in) / (gas + per_flow * flow)
    oil_heat = per_flow * flow * (t2 - oil_in)
    out = {
        "oil_flow_result": flow,
        "discharge_result": t2,
        "oil_heat": oil_heat,
        "gas_heat": gas * (t2 - t1),
        "oil_share": oil_heat / power,
        "mass_ratio": flow * v["oil_density"] * 0.06 / v["gas_flow"],
    }
    if t2 > 110.0:
        ctx.warn("hot_oil", f"At {t2:.4g} °C mineral oil ages fast; check the limit of the oil and of the machine.")
    check = [v[n] for n in ("relative_humidity", "suction_pressure", "discharge_pressure")]
    if all(x is not None for x in check):
        humidity, low, high = check
        ordered(CALC_ID, low, high)
        partial = humidity * vapour_pressure(t1) * high / low
        if vapour_pressure(0.0) < partial < vapour_pressure(370.0):
            out["dew_point"] = dew_point(partial)
            if t2 <= out["dew_point"]:
                ctx.warn("water_in_oil", "Water condenses at the discharge and collects in the oil. Run it hotter.")
    elif any(x is not None for x in check):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of condensation needs relative_humidity, suction_pressure and discharge_pressure.",
            hint="Give all three or none.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil injection and discharge temperature of a screw compressor",
        version="1.0.0",
        summary="Oil flow that keeps an oil-injected screw compressor at a wanted discharge temperature, or the temperature that a given oil flow leaves, with the load of the oil cooler and a check that no water condenses in the oil.",
        keywords=(
            "oil injected screw compressor",
            "oil flow",
            "discharge temperature",
            "oil cooler load",
            "condensation in oil",
            "喷油螺杆",
            "喷油量",
            "排气温度",
            "油冷却器负荷",
            "油中析水",
        ),
        inputs=(
            Param("shaft_power", "Power at the shaft.", unit="kW", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "gas_flow", "Mass flow of the gas.", unit="kg/hour", symbol="m_g", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "suction_temperature",
                "Temperature of the gas drawn in.",
                unit="degC",
                symbol="t_1",
                hard_max=80.0,
                hard_min=0.0,
            ),
            Param(
                "oil_temperature",
                "Temperature of the injected oil.",
                unit="degC",
                symbol="t_o",
                hard_max=150.0,
                hard_min=0.0,
            ),
            Param(
                "discharge_temperature",
                "Wanted temperature of gas and oil at the discharge. Give this or the oil flow.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_max=200.0,
                hard_min=0.0,
            ),
            Param(
                "oil_flow",
                "Volume flow of the oil.",
                unit="litre/min",
                symbol="Q_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_density",
                "Density of the oil.",
                unit="kg/m**3",
                symbol="ρ_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_specific_heat",
                "Specific heat of the oil.",
                unit="kJ/(kg*K)",
                symbol="c_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_specific_heat",
                "Specific heat of the gas at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                required=False,
                default=1.006,
                default_reason="dry air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the gas drawn in, for the check of condensation.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "suction_pressure",
                "Absolute suction pressure, for that check.",
                unit="kPa",
                symbol="p_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute discharge pressure, for that check.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("oil_flow_result", "Flow of the injected oil.", "litre/min", "Q_i"),
            Output("discharge_result", "Temperature of gas and oil at the discharge.", "degC", "t_d"),
            Output("oil_heat", "Heat taken by the oil: load of the oil cooler.", "kW", "q_o"),
            Output("gas_heat", "Heat taken by the gas.", "kW", "q_g"),
            Output("oil_share", "Share of the shaft power that goes into the oil.", "1", "y_o"),
            Output("mass_ratio", "Mass of oil for each mass of gas.", "1", "r_m"),
            Output("dew_point", "Temperature below which water condenses at the discharge.", "degC", "t_dp"),
        ),
        formulas=(
            "P = m_g·c_p·(t_2 − t_1) + m_o·c_o·(t_2 − t_o)",
            "m_o = ρ_o·Q_o",
            "q_o = m_o·c_o·(t_2 − t_o), y_o = q_o/P",
            "p_v(t_dp) = φ·p_v(t_1)·p_2/p_1",
        ),
        assumptions=(
            "Gas and oil leave at the same temperature.",
            "The casing loses no heat and the whole shaft power goes into gas and oil.",
        ),
        limitations=(
            "The heat of condensation and the gas dissolved in the oil are left out.",
            "The oil also seals and lubricates; the maker's least flow holds even when cooling needs less.",
        ),
        sources=(
            BALANCE,
            STEAM_IN_GAS,
            WATER,
        ),
        related=(
            "mechanical/Q-8103",
            "mechanical/Q-7010",
            "mechanical/F-9310",
        ),
        formula=_formula,
    )
)
