"""mechanical/D-2309 — vapour and gas that a vacuum pump draws from a condenser."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import BALANCE, IF97, positive, scope_error

CALC_ID = "mechanical/D-2309"

GAS_CONSTANT = 8.314463
WATER_MOLAR_MASS = 18.015


def _formula(v, ctx):
    total, t = v["absolute_pressure"], v["vent_temperature"]
    vapor = vapour_pressure(t)
    if vapor >= total:
        raise scope_error(
            CALC_ID,
            f"water of {t:.4g} °C has a vapour pressure of {vapor:.4g} kPa, not below the total {total:.4g} kPa.",
            "Cool the vent further: the condenser must lie below the boiling point.",
        )
    gas = v["gas_flow"] / v["gas_molar_mass"]
    water = gas * vapor / (total - vapor)
    share = vapor / total
    if share > 0.8:
        ctx.warn(
            "mostly_vapor", "More than 80 % of the vent is water vapour: a slightly colder vent saves much pump size."
        )
    return {
        "vapor_flow": water * WATER_MOLAR_MASS,
        "total_flow": v["gas_flow"] + water * WATER_MOLAR_MASS,
        "suction_volume": (gas + water) * GAS_CONSTANT * (t + 273.15) / total,
        "vapor_pressure": vapor,
        "vapor_share": share,
        "gas_partial_pressure": total - vapor,
        "mean_molar_mass": (v["gas_flow"] + water * WATER_MOLAR_MASS) / (gas + water),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vent load of a vacuum condenser",
        version="1.0.0",
        summary=(
            "Water vapour that leaves a condenser together with the air that leaks in, and the volume flow that "
            "the vacuum pump or steam jet must draw at the pressure and temperature of the vent."
        ),
        keywords=(
            "vacuum pump load",
            "noncondensable gas",
            "vent condenser",
            "air leakage vacuum",
            "suction volume",
            "vapour carried with air",
            "不凝气",
            "抽气量",
            "真空泵吸气量",
            "夹带水蒸气",
            "真空系统漏气",
        ),
        inputs=(
            positive("gas_flow", "Air and other gases that do not condense, mainly leakage.", "kg/h", "m_g"),
            positive("absolute_pressure", "Absolute pressure at the vent of the condenser.", "kPa", "p"),
            Param(
                "vent_temperature",
                "Temperature of the gas at the vent.",
                unit="degC",
                symbol="t_v",
                hard_min=0.0,
                hard_max=200.0,
            ),
            positive(
                "gas_molar_mass",
                "Mean molar mass of the gas.",
                "g/mol",
                "M_g",
                required=False,
                default=28.965,
                default_reason="dry air",
            ),
        ),
        outputs=(
            Output("suction_volume", "Volume flow at the vent that the pump must draw.", "m**3/h", "Q_v"),
            Output("vapor_flow", "Water vapour carried along.", "kg/h", "m_v"),
            Output("total_flow", "Mass flow of gas and vapour.", "kg/h", "m_t"),
            Output("vapor_pressure", "Vapour pressure of water at the vent.", "kPa", "p_v"),
            Output("vapor_share", "Share of vapour by volume.", "1", "y_v"),
            Output("gas_partial_pressure", "Partial pressure of the gas.", "kPa", "p_g"),
            Output("mean_molar_mass", "Mean molar mass of the vent gas.", "g/mol", "M_m"),
        ),
        formulas=(
            "p_v = p_sat(t_v), p_g = p − p_v, y_v = p_v/p",
            "n_g = m_g/M_g, n_v = n_g·p_v/p_g",
            "m_v = 18.015·n_v, m_t = m_g + m_v",
            "Q_v = (n_g + n_v)·8.314463·(t_v + 273.15)/p",
            "M_m = m_t/(n_g + n_v)",
        ),
        assumptions=(("The gas leaves saturated with water vapour, and both behave as ideal gases."),),
        limitations=(
            ("The leakage must be known, from a pressure rise test or a rule for the size of the plant."),
            ("For a salt solution the vapour pressure is lower than for water."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2307",
            "mechanical/D-2308",
        ),
        formula=_formula,
    )
)
