"""mechanical/X-1502 — solubility of a gas in water at a temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..unitops._common import vapor_pressure
from ._common import R_GAS, ZERO, fraction, own, positive, scope_error

CALC_ID = "mechanical/X-1502"


HENRY = own(
    "Henry's law with the van 't Hoff equation",
    "Definitions of the forms of the Henry constant and their conversion; the temperature dependence follows from a "
    "constant heat of solution. The constant belongs to the user, with its source.",
)
WATER = 55345.0  # mol/m³


def _formula(v, ctx):
    kelvin = v["temperature"] + ZERO
    henry = v["henry_solubility"] * math.exp(
        v["temperature_constant"] * (1.0 / kelvin - 1.0 / (v["reference_temperature"] + ZERO))
    )
    steam = vapor_pressure(v["temperature"]) if v["gas_moisture"] == "saturated" else 0.0
    if steam >= v["pressure"]:
        raise scope_error(CALC_ID, "the water boils at this pressure.", "Raise the pressure or cool the water.")
    partial = v["gas_fraction"] * (v["pressure"] - steam)
    amount = henry * partial * 1000.0
    volatility = WATER / henry  # Pa
    out = {
        "solubility_constant": henry,
        "volatility_constant": volatility / 1e6,
        "dimensionless_constant": 1.0 / (henry * R_GAS * kelvin),
        "partial_pressure": partial,
        "concentration": amount,
        "mole_fraction": amount / WATER,
        "slope": volatility / (v["pressure"] * 1000.0),
    }
    if v["molar_mass"] is not None:
        out["mass_concentration"] = amount * v["molar_mass"]
    if amount / WATER > 0.02:
        ctx.warn("concentrated", "More than 2 % of the liquid is dissolved gas: Henry's law no longer holds well.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solubility of a gas in water from its Henry constant and temperature",
        version="1.0.0",
        summary=(
            "Henry constant of a gas in water at a temperature, in the usual forms, and the amount of gas that "
            "dissolves from a gas mixture at a total pressure."
        ),
        keywords=(
            "Henry's law constant temperature",
            "gas solubility in water",
            "dissolved oxygen saturation",
            "CO2 solubility water",
            "van 't Hoff Henry constant",
            "convert Henry constants",
            "dissolved gas concentration",
            "亨利常数",
            "亨利定律",
            "气体溶解度",
            "溶解氧饱和浓度",
            "二氧化碳溶解度",
            "亨利常数换算",
        ),
        inputs=(
            positive(
                "henry_solubility",
                "Henry constant as solubility at the reference temperature: concentration in the water over partial pressure.",
                "mol/(m**3*Pa)",
                "H_0",
            ),
            Param(
                "temperature_constant",
                "Temperature dependence d ln H/d(1/T) of the solubility; positive for gases that dissolve less when warm.",
                unit="K",
                symbol="C_H",
                hard_min=-20000.0,
                hard_max=20000.0,
            ),
            Param("temperature", "Temperature of the water.", unit="degC", symbol="t", hard_min=0.0, hard_max=100.0),
            Param(
                "reference_temperature",
                "Temperature for which the constant holds.",
                unit="degC",
                symbol="t_0",
                hard_min=0.0,
                hard_max=100.0,
                default=25.0,
                default_reason="usual in tables",
            ),
            fraction(
                "gas_fraction",
                "Mole fraction of the gas in the dry gas mixture, such as 0.2095 for oxygen in air.",
                "y",
            ),
            positive(
                "pressure", "Absolute total pressure.", "kPa", "P", default=101.325, default_reason="normal atmosphere"
            ),
            Param(
                "gas_moisture",
                "saturated: the gas over the water is full of water vapour; dry: the pressure of the water vapour is left out.",
                kind="choice",
                choices=("saturated", "dry"),
                default="saturated",
                default_reason="gas in contact with the water",
            ),
            positive(
                "molar_mass", "Molar mass of the gas, for the concentration by mass.", "g/mol", "M", required=False
            ),
        ),
        outputs=(
            Output("solubility_constant", "Henry constant at the temperature, as solubility.", "mol/(m**3*Pa)", "H_c"),
            Output(
                "volatility_constant",
                "Henry constant as partial pressure over mole fraction in the water.",
                "MPa",
                "K_x",
            ),
            Output(
                "dimensionless_constant",
                "Henry constant as concentration in the gas over that in the water.",
                "1",
                "H_d",
            ),
            Output("partial_pressure", "Partial pressure of the gas.", "kPa", "p_g"),
            Output("concentration", "Dissolved gas at equilibrium.", "mol/m**3", "c"),
            Output("mole_fraction", "Mole fraction of the dissolved gas.", "1", "x"),
            Output("mass_concentration", "Dissolved gas at equilibrium, by mass.", "mg/L", "ρ_g"),
            Output("slope", "Slope of the equilibrium line y = m·x at the total pressure.", "1", "m"),
        ),
        formulas=(
            "H_c = H_0·exp[C_H·(1/T − 1/T_0)], T in K",
            "p_g = y·(P − p_w), p_w = vapour pressure of water at t, or 0 for dry",
            "c = H_c·p_g, ρ_g = c·M",
            "K_x = c_w/H_c, c_w = 55345 mol/m³",
            "H_d = 1/(H_c·R·T)",
            "x = p_g/K_x, m = K_x/P",
        ),
        assumptions=(
            "The amount dissolved is small and grows with the partial pressure (Henry).",
            "The heat of solution does not change over the range of temperature.",
            "c_w is that of water at 25 °C; between 0 and 60 °C the error is below 2 %.",
        ),
        limitations=(
            (
                "Gases that react with water, such as ammonia, carbon dioxide at high pH or sulfur dioxide, dissolve "
                "in larger amounts than the physical constant says."
            ),
            "Salt lowers the solubility.",
            (
                "Tables give Henry constants in several forms, also as the inverse. Check one value against a known "
                "solubility before you go on."
            ),
            "For oxygen and nitrogen the constants fit well only within some 30 K of the reference.",
        ),
        sources=(HENRY,),
        related=(
            "mechanical/X-6303",
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/Q-2110",
        ),
        formula=_formula,
    )
)
