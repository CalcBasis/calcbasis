"""mechanical/H-8104 — heat in flue gas."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._combustion import (
    AIR_IN,
    DOE_HEATING,
    FUEL,
    GAS,
    NASA_GAS,
    OXYGEN_READING,
    STOICHIOMETRY,
    Combustion,
    excess,
    heat_of,
    mass_of,
    need_warm,
)
from ._common import dew_point, positive, scope_error, temperature

CALC_ID = "mechanical/H-8104"


def _formula(v, ctx):
    fire = Combustion(CALC_ID, v)
    e = fire.excess_from(v)
    flue, air, power = v["flue_temperature"], v["air_temperature"], v["fuel_power"]
    need_warm(CALC_ID, "flue_temperature", flue)
    need_warm(CALC_ID, "air_temperature", air)
    gas = fire.flue(e)
    carried = heat_of(gas, flue)
    share = fire.available(e, flue, air) / fire.lower
    if share <= 0.0:
        ctx.warn("no_heat_left", "The flue gas takes more heat than the fuel and the air bring: check the inputs.")
    per_hour = power * 1000.0 / fire.lower * 3600.0
    moles = sum(gas.values())
    out = {
        "flue_loss": power * carried / fire.lower,
        "flue_loss_share": carried / fire.lower,
        "available_share": share,
        "available_share_higher": share * fire.lower / fire.higher,
        "excess_air_used": e,
        "oxygen_dry": fire.dry_oxygen(e),
        "flue_flow": per_hour * mass_of(gas),
        "flue_volume": per_hour * moles * GAS * 273.15 / 101325.0,
        "lower_heating": fire.lower / fire.mass / 1e6,
        "higher_heating": fire.higher / fire.mass / 1e6,
    }
    if gas["H2O"] > 0.0:
        out["water_dew_point"] = dew_point(CALC_ID, 101325.0 * gas["H2O"] / moles)
    to = v["recovered_to"]
    if to is not None:
        need_warm(CALC_ID, "recovered_to", to)
        if to >= flue:
            raise scope_error(CALC_ID, "recovered_to is not below flue_temperature.", "Check the temperatures.")
        out["recoverable_heat"] = power * (carried - heat_of(gas, to)) / fire.lower
        if "water_dew_point" in out and to < out["water_dew_point"]:
            ctx.warn("condensing", "Water condenses on the way to this temperature: its heat comes on top.")
    if v["target_excess_air"] is not None and share > 0.0:
        out["fuel_saving"] = 1.0 - share * fire.lower / fire.available(v["target_excess_air"], flue, air)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flue gas loss, available heat and heat that can be recovered",
        version="1.0.0",
        summary=(
            "Heat that leaves with the flue gas of a furnace or boiler, the available heat, the heat a recovery "
            "down to a lower temperature brings, and the fuel saved by less excess air, all from the composition "
            "of the fuel."
        ),
        keywords=(
            "flue gas loss calculation",
            "stack loss",
            "available heat natural gas",
            "excess air fuel saving",
            "waste heat recovery flue gas",
            "oxygen in flue gas excess air",
            "烟气热损失",
            "排烟损失",
            "烟气余热回收量",
            "过剩空气系数节能",
            "烟气含氧量",
            "有效热",
        ),
        inputs=(
            *FUEL,
            positive("fuel_power", "Fuel power by the lower heating value.", "kW", "P"),
            temperature("flue_temperature", "Temperature of the flue gas.", "t_g"),
            excess(required=False),
            OXYGEN_READING,
            AIR_IN,
            temperature("recovered_to", "Temperature to which the flue gas could be cooled.", "t_r", required=False),
            excess("target_excess_air", "e_2", "Excess air after tuning the burners", required=False),
        ),
        outputs=(
            Output("flue_loss", "Heat in the flue gas above 25 °C.", "kW", "Q_g"),
            Output("flue_loss_share", "The same over the lower heating value.", "1", "x_g"),
            Output("available_share", "Available heat over the lower heating value.", "1", "η_a"),
            Output("available_share_higher", "Available heat over the higher heating value.", "1", "η_h"),
            Output("recoverable_heat", "Heat given off down to recovered_to.", "kW", "Q_r"),
            Output("fuel_saving", "Share of the fuel saved with the target excess air.", "1", "x_s"),
            Output("excess_air_used", "Excess air.", "1", "e_u"),
            Output("oxygen_dry", "Oxygen in the dry flue gas.", "1", "x_d"),
            Output("flue_flow", "Flue gas.", "kg/h", "m_g"),
            Output("flue_volume", "Flue gas at 0 °C and 101.325 kPa, moist.", "m**3/h", "V_g"),
            Output("water_dew_point", "Dew point of the water in the flue gas at 101.325 kPa.", "degC", "t_d"),
            Output("lower_heating", "Lower heating value of the fuel.", "MJ/kg", "H_u"),
            Output("higher_heating", "Higher heating value of the fuel.", "MJ/kg", "H_o"),
        ),
        formulas=(
            "n_O2 = n_C + n_H/4 + n_S − n_O/2, n_a = (1 + e)·n_O2/0.209476",
            "CO2: n_C, H2O: n_H/2 + n_W, SO2: n_S, O2: e·n_O2, N2 and Ar: of the air and fuel",
            "H_u = ΔH_f(fuel) − n_C·ΔH_f(CO2) − n_H/2·ΔH_f(H2O), H_o = H_u + 44.004 kJ/mol·n_H2O",
            (
                "i_j(t) = R·T·(−a_1/T² + a_2·ln T/T + a_3 + a_4·T/2 + a_5·T²/3 + a_6·T³/4 + a_7·T⁴/5 + b_1/T) − "
                "i_j(25 °C)"
            ),
            "Q_g = P/H_u·Σ n_j·i_j(t_g), Q_r = P/H_u·Σ n_j·(i_j(t_g) − i_j(t_r))",
            "η_a = (H_u + n_a·i_a(t_c) − Σ n_j·i_j(t_g))/H_u, η_h = η_a·H_u/H_o",
            "x_s = 1 − η_a(e)/η_a(e_2), x_d = e·n_O2/Σ n_j,dry",
        ),
        assumptions=(
            "The air is dry and the fuel enters at 25 °C; complete combustion, no soot and no carbon monoxide.",
            "Water stays vapour; the heat recovered is that of cooling alone.",
        ),
        limitations=(
            "Above about 1700 °C the gases split up, which is why the flue temperature ends there.",
            (
                "Below the dew point of the acid, with sulfur in the fuel, the recovery corrodes; below that of water "
                "its heat of condensation is gained in addition, which is not counted."
            ),
            (
                "Air that leaks in behind the furnace raises the oxygen reading: measure where the gas leaves the "
                "furnace."
            ),
        ),
        sources=(
            STOICHIOMETRY,
            NASA_GAS,
            DOE_HEATING,
        ),
        related=(
            "mechanical/H-8103",
            "mechanical/H-8105",
            "mechanical/D-4107",
            "mechanical/H-4202",
        ),
        formula=_formula,
    )
)
