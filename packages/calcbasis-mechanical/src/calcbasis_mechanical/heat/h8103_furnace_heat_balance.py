"""mechanical/H-8103 — heat balance of a fuel fired furnace."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._combustion import (
    AIR_IN,
    AIR_MOLAR,
    DOE_HEATING,
    FUEL,
    NASA_GAS,
    OXYGEN_READING,
    STOICHIOMETRY,
    Combustion,
    excess,
    mass_of,
    need_warm,
)
from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-8103"


def _formula(v, ctx):
    fire = Combustion(CALC_ID, v)
    e = fire.excess_from(v)
    flue, air = v["flue_temperature"], v["air_temperature"]
    need_warm(CALC_ID, "flue_temperature", flue)
    need_warm(CALC_ID, "air_temperature", air)
    left = fire.available(e, flue, air)
    if left <= 0.0:
        raise scope_error(
            CALC_ID, "the flue gas takes all the heat of the fuel.", "Less excess air or preheated air is needed."
        )
    share = left / fire.lower
    losses = v["wall_loss"] + v["opening_loss"] + v["cooling_loss"] + v["other_loss"]
    power = (v["useful_heat"] + losses) / share
    fuel = power * 1000.0 / fire.lower * 3600.0  # units of fuel per hour
    out = {
        "fuel_power": power,
        "fuel_flow": fuel * fire.mass,
        "efficiency_lower": v["useful_heat"] / power,
        "efficiency_higher": v["useful_heat"] / power * fire.lower / fire.higher,
        "flue_loss": power * (1.0 - share),
        "available_share": share,
        "losses": losses,
        "excess_air_used": e,
        "air_flow": fuel * fire.air(e) * AIR_MOLAR / 1000.0,
        "flue_flow": fuel * mass_of(fire.flue(e)),
    }
    if v["load_flow"] is not None:
        out["specific_heat_use"] = power * 3.6 / v["load_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat balance of a fired furnace: fuel needed and efficiency",
        version="1.0.0",
        summary=(
            "Fuel that a furnace, oven or heater needs for its load and its losses through walls, openings, "
            "cooling water and conveyors, with the flue gas loss from the composition of the fuel, the excess air "
            "and the temperatures, and the efficiency."
        ),
        keywords=(
            "furnace heat balance",
            "furnace efficiency calculation",
            "furnace fuel consumption",
            "available heat furnace",
            "process heating efficiency",
            "炉子热平衡",
            "加热炉热效率",
            "炉子燃料消耗量",
            "工业炉热平衡计算",
            "单位热耗",
        ),
        inputs=(
            *FUEL,
            positive("useful_heat", "Heat that the load takes up.", "kW", "Q_u"),
            Param(
                "wall_loss",
                "Heat loss through the walls, from mechanical/H-8001.",
                unit="kW",
                symbol="Q_w",
                hard_min=0.0,
                default=0.0,
                default_reason="not given",
            ),
            Param(
                "opening_loss",
                "Heat loss through openings, from mechanical/H-8101 and H-8102.",
                unit="kW",
                symbol="Q_o",
                hard_min=0.0,
                default=0.0,
                default_reason="not given",
            ),
            Param(
                "cooling_loss",
                "Heat to cooling water, from mechanical/H-8106.",
                unit="kW",
                symbol="Q_c",
                hard_min=0.0,
                default=0.0,
                default_reason="not given",
            ),
            Param(
                "other_loss",
                "Other losses: conveyors, trays, atmosphere, heat stored in the lining per time.",
                unit="kW",
                symbol="Q_r",
                hard_min=0.0,
                default=0.0,
                default_reason="not given",
            ),
            temperature("flue_temperature", "Temperature of the flue gas as it leaves the furnace.", "t_g"),
            excess(required=False),
            OXYGEN_READING,
            AIR_IN,
            positive("load_flow", "Mass of the load per time.", "kg/h", "m_u", required=False),
        ),
        outputs=(
            Output("fuel_power", "Fuel power by the lower heating value.", "kW", "P"),
            Output("fuel_flow", "Fuel by mass.", "kg/h", "m_f"),
            Output("efficiency_lower", "Useful heat over the lower heating value.", "1", "η_u"),
            Output("efficiency_higher", "Useful heat over the higher heating value.", "1", "η_o"),
            Output("flue_loss", "Heat in the flue gas above 25 °C, without that of the preheated air.", "kW", "Q_g"),
            Output("available_share", "Heat left in the furnace over the lower heating value.", "1", "η_a"),
            Output("losses", "Losses without the flue gas.", "kW", "Q_l"),
            Output("excess_air_used", "Excess air.", "1", "e_u"),
            Output("air_flow", "Combustion air.", "kg/h", "m_a"),
            Output("flue_flow", "Flue gas.", "kg/h", "m_g"),
            Output("specific_heat_use", "Fuel heat per mass of load.", "MJ/kg", "e_f"),
        ),
        formulas=(
            "H_a = H_u + n_a·i_a(t_c) − Σ n_j·i_j(t_g), i: enthalpy above 25 °C",
            "n_j, H_u: as in mechanical/H-8104",
            "Q_l = Q_w + Q_o + Q_c + Q_r, P = (Q_u + Q_l)·H_u/H_a, η_a = H_a/H_u",
            "η_u = Q_u/P, η_o = η_u·H_u/H_o, m_f = P/H_u",
            "Q_g = P·(1 − η_a), e_f = P/m_u",
        ),
        assumptions=(
            "Steady running. The reference is 25 °C: give all heats above that.",
            "The air is dry and the fuel enters at 25 °C; complete combustion, no soot and no carbon monoxide.",
        ),
        limitations=(
            "Above about 1700 °C the gases split up, which is why the flue temperature ends there.",
            (
                "With preheated air the flue gas leaves the furnace at t_g and the heat of the air returns: the loss "
                "at the stack is smaller, see mechanical/H-8105."
            ),
            (
                "A furnace that heats and cools needs the heat stored in its lining spread over the run: see "
                "mechanical/H-8007."
            ),
        ),
        sources=(
            STOICHIOMETRY,
            NASA_GAS,
            DOE_HEATING,
        ),
        related=(
            "mechanical/H-8104",
            "mechanical/H-8105",
            "mechanical/H-8001",
            "mechanical/H-8101",
            "mechanical/H-8106",
        ),
        formula=_formula,
    )
)
