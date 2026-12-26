"""mechanical/U-6308 — calcination of limestone."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, bisect, fraction, own, positive, scope_error, temperature
from ._solids import solid_enthalpy, solid_gibbs
from ._thermo import NASA, NASA_R, SPECIES, enthalpy, gibbs

CALC_ID = "mechanical/U-6308"


MASS_STONE, MASS_LIME = 100.0869, 56.0774


def _log_pressure(t: float) -> float:
    return -(solid_gibbs("lime", t) + gibbs("CO2", t) - solid_gibbs("calcium carbonate", t)) / (NASA_R * t)


def _formula(v, ctx):
    t, t0 = v["temperature"] + ZERO, v["inlet_temperature"] + ZERO
    if not 250.0 <= t0 <= 1603.0 or not 250.0 <= t <= 1603.0:
        raise scope_error(
            CALC_ID, "the data of calcite hold from 250 K to 1603 K (1330 °C).", "Check the temperatures."
        )
    heat = solid_enthalpy("lime", t) + enthalpy("CO2", t) - solid_enthalpy("calcium carbonate", t)
    warm = solid_enthalpy("calcium carbonate", t) - solid_enthalpy("calcium carbonate", t0)
    moles = v["purity"] * v["stone_flow"] / MASS_STONE  # kmol/h
    x = v["conversion"]
    out = {
        "equilibrium_pressure": math.exp(_log_pressure(t)),
        "reaction_enthalpy": heat / 1000.0,
        "heat_flow": moles * (warm + x * heat) / 3600.0,
        "heat_calcination": moles * x * heat / 3600.0,
        "lime_flow": moles * x * MASS_LIME,
        "carbon_dioxide_flow": moles * x * SPECIES["CO2"][1],
    }
    if x > 0.0:
        out["heat_per_lime"] = 3600.0 * out["heat_flow"] / out["lime_flow"]
    pressure = v["carbon_dioxide"]
    if pressure is not None:
        need = math.log(pressure)
        if not _log_pressure(500.0) < need < _log_pressure(1603.0):
            raise scope_error(
                CALC_ID, "the temperature for this pressure lies outside of the data.", "Check carbon_dioxide."
            )
        out["decomposition_temperature"] = bisect(lambda s: _log_pressure(s) - need, 500.0, 1603.0) - ZERO
        if out["equilibrium_pressure"] <= pressure and x > 0.0:
            ctx.warn("no_calcination", "The CO2 around the stone is above the equilibrium: lime takes CO2 up here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limestone calcination: equilibrium pressure of carbon dioxide and heat",
        version="1.0.0",
        summary=(
            "Pressure of carbon dioxide at which limestone breaks down at a temperature, the temperature needed "
            "at a given share of carbon dioxide in the gas, and the heat to warm and calcine a flow of stone."
        ),
        keywords=(
            "limestone calcination",
            "calcium carbonate decomposition",
            "lime kiln heat",
            "CO2 equilibrium pressure",
            "calcination temperature",
            "calcium looping",
            "石灰石煅烧",
            "碳酸钙分解",
            "分解温度",
            "二氧化碳平衡分压",
            "石灰窑热耗",
            "煅烧热",
        ),
        inputs=(
            temperature("temperature", "Temperature of the stone.", "t"),
            positive(
                "carbon_dioxide", "Partial pressure of CO2 in the gas around the stone.", "bar", "p_C", required=False
            ),
            temperature(
                "inlet_temperature",
                "Temperature of the stone fed.",
                "t_0",
                required=False,
                default=25.0,
                default_reason="room temperature",
            ),
            positive(
                "stone_flow",
                "Mass flow of the stone.",
                "kg/h",
                "m_s",
                required=False,
                default=1000.0,
                default_reason="for the heat per tonne",
            ),
            Param(
                "purity",
                "Mass share of CaCO3 in the stone; the rest is left out of the heat.",
                unit="1",
                symbol="w_C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="pure",
            ),
            fraction(
                "conversion",
                "Share of the CaCO3 that is calcined.",
                "X",
                required=False,
                default=1.0,
                default_reason="complete",
            ),
        ),
        outputs=(
            Output("equilibrium_pressure", "Equilibrium pressure of CO2 at the temperature.", "bar", "p_e"),
            Output(
                "decomposition_temperature",
                "Lowest temperature for calcination at the partial pressure of CO2.",
                "degC",
                "t_d",
            ),
            Output("reaction_enthalpy", "Heat of calcination at the temperature.", "kJ/mol", "Δ H"),
            Output("heat_flow", "Heat to warm the stone and calcine it.", "kW", "Q"),
            Output("heat_calcination", "Part of it for the reaction at the temperature.", "kW", "Q_r"),
            Output("heat_per_lime", "Heat per mass of CaO formed.", "kJ/kg", "q_l"),
            Output("lime_flow", "Mass flow of CaO formed.", "kg/h", "m_l"),
            Output("carbon_dioxide_flow", "Mass flow of CO2 set free.", "kg/h", "m_c"),
        ),
        formulas=(
            "ln p_e = −ΔG/(R·T), ΔG = G(CaO) + G(CO2) − G(CaCO3), p_e in bar",
            "t_d: p_e(t_d) = p_C",
            "Q = n·[H(CaCO3, T) − H(CaCO3, T_0) + X·ΔH(T)], n = w_C·m_s/M",
        ),
        assumptions=(
            "Pure calcite and lime in equilibrium with an ideal gas.",
            "Lime, carbon dioxide and what is left of the stone leave at the temperature of the stone.",
        ),
        limitations=(
            (
                "Losses of the kiln, moisture, the heat of the combustion gas and the rate are not covered. A real "
                "kiln needs clearly more heat."
            ),
            "Magnesium carbonate in dolomitic stone breaks down at a lower temperature and is not covered.",
            "Thick stones need a higher temperature at the surface, since heat and CO2 must pass the lime layer.",
        ),
        sources=(
            NASA,
            own(
                "Heat and equilibrium of calcination",
                "Enthalpy and Gibbs energy of the three substances from the NASA polynomials.",
            ),
        ),
        related=(
            "mechanical/U-1201",
            "mechanical/U-6301",
            "mechanical/U-1102",
        ),
        formula=_formula,
    )
)
