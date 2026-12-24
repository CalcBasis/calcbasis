"""mechanical/Q-7008 — gas flow at suction, normal and standard conditions."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import IDEAL_GAS, KELVIN, M_WATER, R_GAS, WATER, scope_error

CALC_ID = "mechanical/Q-7008"


# Reference states of dry gas: pressure in kPa, temperature in K.
STATES = {
    "normal": (101.325, 273.15),
    "standard_15c": (101.325, 288.15),
    "standard_20c": (101.325, 293.15),
    "standard_60f": (14.696 * 6.894757293168, 288.70555555555556),
}


def _formula(v, ctx):
    p1, t1 = v["suction_pressure"], v["suction_temperature"]
    water = 0.0
    if v["relative_humidity"] > 0.0:
        if not 0.0 <= t1 <= 350.0:
            raise scope_error(
                CALC_ID, "the humidity is defined here from 0 to 350 °C.", "Leave the humidity out below 0 °C."
            )
        water = v["relative_humidity"] * vapour_pressure(t1)
    dry = p1 - water
    if dry <= 0.0:
        raise scope_error(
            CALC_ID, "the water vapour alone would exceed the suction pressure.", "Lower the humidity or temperature."
        )
    molar = dry / (v["compressibility"] * R_GAS * (t1 + KELVIN))  # kmol of dry gas per m³ at the suction
    if v["basis"] == "actual":
        n = v["flow"] * molar
    else:
        p0, t0 = STATES[v["basis"]]
        n = v["flow"] * p0 / (R_GAS * t0)

    def at(state):
        return n * R_GAS * STATES[state][1] / STATES[state][0]

    return {
        "actual_flow": n / molar,
        "normal_flow": at("normal"),
        "standard_flow_15c": at("standard_15c"),
        "standard_flow_20c": at("standard_20c"),
        "standard_flow_60f": at("standard_60f"),
        "dry_mass_flow": n * v["molar_mass"],
        "water_flow": n * M_WATER * water / dry,
        "vapor_pressure": water,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas flow at suction, normal and standard conditions",
        version="1.0.0",
        summary="Converts a gas flow between the actual humid flow at the compressor suction, normal cubic metres and standard cubic metres of dry gas, with the mass flow and the water vapour that comes along.",
        keywords=(
            "normal cubic metres",
            "standard cubic metres",
            "actual inlet flow",
            "Nm3/h to m3/h",
            "SCFM ACFM",
            "标方换算",
            "标准状态流量",
            "实际进气量",
            "工况流量",
            "湿空气进气",
        ),
        inputs=(
            Param("flow", "Flow to convert.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "basis",
                "What the flow means: actual (humid gas at the suction), normal (dry, 0 °C, 101.325 kPa), standard_15c, standard_20c (dry, 101.325 kPa) or standard_60f (dry, 60 °F, 14.696 psi).",
                kind="choice",
                choices=("actual", "normal", "standard_15c", "standard_20c", "standard_60f"),
            ),
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature at the suction.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the gas at the suction.",
                symbol="φ",
                required=False,
                default=0.0,
                default_reason="dry gas",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "molar_mass",
                "Molar mass of the dry gas.",
                unit="g/mol",
                symbol="M",
                required=False,
                default=28.9647,
                default_reason="dry air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressibility",
                "Compressibility factor at the suction.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("actual_flow", "Humid flow at the suction.", "m**3/h", "Q_1"),
            Output("normal_flow", "Dry gas at 0 °C and 101.325 kPa.", "m**3/h", "Q_n"),
            Output("standard_flow_15c", "Dry gas at 15 °C and 101.325 kPa.", "m**3/h", "Q_15"),
            Output("standard_flow_20c", "Dry gas at 20 °C and 101.325 kPa.", "m**3/h", "Q_20"),
            Output("standard_flow_60f", "Dry gas at 60 °F and 14.696 psi.", "m**3/h", "Q_60"),
            Output("dry_mass_flow", "Mass of dry gas.", "kg/h", "m_g"),
            Output("water_flow", "Water vapour in the gas.", "kg/h", "m_w"),
            Output("vapor_pressure", "Partial pressure of the water vapour.", "kPa", "p_w"),
        ),
        formulas=(
            "p_w = φ·p_s(t_1)",
            "n = (p_1 − p_w)·Q_1/(Z·8.314463·T_1) = p_0·Q_0/(8.314463·T_0)",
            "m_g = n·M",
            "m_w = 18.01528·n·p_w/(p_1 − p_w)",
        ),
        assumptions=(
            "The reference states count dry gas that is ideal there.",
            "The vapour pressure of water is that over pure water.",
        ),
        limitations=(
            "Names such as standard cubic metre have no single meaning. Ask which temperature, pressure and humidity a contract uses.",
        ),
        sources=(
            IDEAL_GAS,
            WATER,
        ),
        related=(
            "mechanical/P-401",
            "mechanical/F-9001",
            "mechanical/Q-7001",
        ),
        formula=_formula,
    )
)
