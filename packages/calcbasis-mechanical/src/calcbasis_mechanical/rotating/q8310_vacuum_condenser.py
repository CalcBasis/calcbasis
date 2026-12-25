"""mechanical/Q-8310 — condenser before a vacuum pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DALTON, IDEAL_GAS, KELVIN, R_GAS, scope_error

CALC_ID = "mechanical/Q-8310"


def _formula(v, ctx):
    gas = v["gas_flow"] / v["gas_molar_mass"]
    vapour = v["vapour_flow"] / v["vapour_molar_mass"]
    first, second, limit = v["inlet_pressure"], v["inlet_pressure"] - v["pressure_drop"], v["outlet_vapour_pressure"]
    if second <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pressure loss takes all of the pressure.", hint="Check the units."
        )
    if v["outlet_temperature"] > v["inlet_temperature"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the condenser must cool the gas.", hint="Check the temperatures.")
    if limit >= second:
        raise scope_error(
            CALC_ID,
            "at this pressure the vapour does not condense at the outlet temperature.",
            "Cool deeper or place the condenser behind a first stage at higher pressure.",
        )
    left = gas * limit / (second - limit)
    if left >= vapour:
        raise scope_error(
            CALC_ID,
            "the gas could carry all of the vapour, so nothing condenses.",
            "Cool deeper or leave the condenser out.",
        )
    condensate = (vapour - left) * v["vapour_molar_mass"]
    sensible = v["vapour_flow"] * v["vapour_heat_capacity"] + v["gas_flow"] * v["gas_heat_capacity"]
    before = (gas + vapour) * R_GAS * (v["inlet_temperature"] + KELVIN) / first
    after = (gas + left) * R_GAS * (v["outlet_temperature"] + KELVIN) / second
    if limit > 0.8 * second:
        ctx.warn(
            "near_limit",
            "The outlet is close to the boiling pressure: a little more warmth floods the pump with vapour.",
        )
    return {
        "condensate": condensate,
        "vapour_left": left * v["vapour_molar_mass"],
        "condensed_share": 1.0 - left / vapour,
        "duty": (condensate * v["heat_of_vaporization"] + sensible * (v["inlet_temperature"] - v["outlet_temperature"]))
        / 3600.0,
        "inlet_volume_flow": before,
        "pump_volume_flow": after,
        "volume_ratio": after / before,
        "inlet_vapour_pressure": first * vapour / (gas + vapour),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Condenser before a vacuum pump",
        version="1.0.0",
        summary="Vapour that a condenser takes out before a vacuum pump, the vapour that stays with the gas, the heat to remove, and how much smaller the volume flow at the pump becomes.",
        keywords=(
            "vacuum condenser",
            "condenser before vacuum pump",
            "vapour load vacuum pump",
            "precondenser",
            "真空冷凝器",
            "真空泵前冷凝器",
            "蒸汽负荷",
            "真空泵减载",
        ),
        inputs=(
            Param(
                "gas_flow",
                "Mass flow of the gas that does not condense, with the air that leaks in.",
                unit="kg/hour",
                symbol="m_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_molar_mass",
                "Molar mass of that gas.",
                unit="g/mol",
                symbol="M_g",
                required=False,
                default=28.96,
                default_reason="air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_flow",
                "Mass flow of the vapour.",
                unit="kg/hour",
                symbol="m_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_molar_mass",
                "Molar mass of the vapour.",
                unit="g/mol",
                symbol="M_v",
                required=False,
                default=18.015,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure before the condenser.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature before the condenser.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_drop",
                "Pressure loss of the condenser.",
                unit="kPa",
                symbol="Δp",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the gas behind the condenser.",
                unit="degC",
                symbol="t_2",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_vapour_pressure",
                "Vapour pressure of the condensate at that temperature.",
                unit="kPa",
                symbol="p_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_of_vaporization",
                "Heat of vaporization.",
                unit="kJ/kg",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_heat_capacity",
                "Specific heat of the vapour.",
                unit="kJ/(kg*K)",
                symbol="c_v",
                required=False,
                default=0.0,
                default_reason="cooling of the vapour not counted",
                hard_min=0.0,
            ),
            Param(
                "gas_heat_capacity",
                "Specific heat of the gas.",
                unit="kJ/(kg*K)",
                symbol="c_g",
                required=False,
                default=0.0,
                default_reason="cooling of the gas not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("condensate", "Vapour that condenses.", "kg/hour", "m_c"),
            Output("vapour_left", "Vapour that goes on to the pump.", "kg/hour", "m_v2"),
            Output("condensed_share", "Condensate over the vapour that enters.", "1", "x"),
            Output("duty", "Heat to remove.", "kW", "Q_c"),
            Output("inlet_volume_flow", "Volume flow before the condenser.", "m**3/h", "V_1"),
            Output("pump_volume_flow", "Volume flow at the pump behind the condenser.", "m**3/h", "V_2"),
            Output("volume_ratio", "That flow over the one before the condenser.", "1", "φ_V"),
            Output("inlet_vapour_pressure", "Partial pressure of the vapour before the condenser.", "kPa", "p_v1"),
        ),
        formulas=(
            "n_g = m_g/M_g, n_v = m_v/M_v, p_v1 = p_1·n_v/(n_g + n_v)",
            "m_v2 = M_v·n_g·p_v/(p_1 − Δp − p_v), m_c = m_v − m_v2",
            "V = (n_g + n_v)·R·T/p",
            "Q_c = m_c·r + (m_v·c_v + m_g·c_g)·(t_1 − t_2)",
        ),
        assumptions=(
            "The gas leaves saturated with vapour at the outlet temperature.",
            "Gas and vapour are ideal and the gas does not dissolve in the condensate.",
            "The condensate leaves at the outlet temperature; its cooling from the dew point is neglected.",
        ),
        limitations=(
            "Several vapours that condense together need their own equilibrium.",
            "The size of the condenser depends on the heat transfer with the gas present and is not covered.",
        ),
        sources=(
            DALTON,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-8301",
            "mechanical/Q-8303",
            "mechanical/D-2309",
            "mechanical/D-4507",
            "mechanical/P-123",
        ),
        formula=_formula,
    )
)
