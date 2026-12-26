"""mechanical/X-6207 — reboiler duty of a glycol regenerator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, temperature, value_error

CALC_ID = "mechanical/X-6207"


BALANCE = own("Heat balance of the still and the reboiler", "Sum of the heat that glycol, water and reflux take up.")


def _formula(v, ctx):
    rise = v["reboiler_temperature"] - v["inlet_temperature"]
    if rise <= 0.0:
        raise value_error(CALC_ID, "the reboiler must be hotter than the inlet.", "Exchange the temperatures.")
    flow, water = v["glycol_flow"] / 3600.0, v["water_removed"] / 3600.0
    warm = flow * v["heat_capacity"]
    parts = {
        "glycol_heat": warm * rise,
        "water_warming": water * v["water_heat_capacity"] * rise,
        "water_evaporation": water * v["water_heat"],
        "reflux_heat": v["reflux_share"] * water * v["water_heat"],
    }
    duty = sum(parts.values()) / (1.0 - v["loss_share"])
    out = {**parts, "loss": v["loss_share"] * duty, "duty": duty, "duty_per_water": duty / water}
    if v["glycol_density"] is not None:
        out["duty_per_glycol"] = duty * v["glycol_density"] / flow / 1000.0
        out["circulation"] = flow / v["glycol_density"] / water * 1000.0
    if v["absorber_temperature"] is not None:
        if v["absorber_temperature"] > v["inlet_temperature"]:
            raise value_error(CALC_ID, "the exchanger warms the rich glycol.", "Check absorber_temperature.")
        gain = v["inlet_temperature"] - v["absorber_temperature"]
        out["recovered"] = (warm + water * v["water_heat_capacity"]) * gain
    if parts["glycol_heat"] > 0.6 * duty:
        ctx.warn(
            "glycol_heat", "More than 60 % of the duty warms glycol: a larger exchanger or less glycol saves heat."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reboiler duty of a glycol regenerator",
        version="1.0.0",
        summary=(
            "Heat to regenerate the glycol of a gas dryer: warming of the glycol, evaporation of the water, "
            "reflux at the top of the still and losses."
        ),
        keywords=(
            "TEG regeneration duty",
            "glycol reboiler duty",
            "triethylene glycol regenerator",
            "glycol dehydration heat",
            "reboiler of a gas dryer",
            "glycol still",
            "甘醇再生",
            "三甘醇再生",
            "甘醇重沸器热负荷",
            "天然气脱水 再生",
            "再生塔热负荷",
            "甘醇循环 热量",
        ),
        inputs=(
            positive("glycol_flow", "Mass flow of the lean glycol.", "kg/h", "m_G"),
            positive("heat_capacity", "Mean specific heat capacity of the glycol.", "kJ/(kg*K)", "c_G"),
            temperature(
                "inlet_temperature",
                "Temperature of the rich glycol at the inlet of the still, behind the exchanger.",
                "t_1",
            ),
            temperature("reboiler_temperature", "Temperature of the reboiler.", "t_2"),
            positive("water_removed", "Water taken up from the gas.", "kg/h", "m_W"),
            positive("water_heat", "Heat of vaporization of the water.", "kJ/kg", "h_W"),
            positive(
                "water_heat_capacity",
                "Specific heat capacity of the water in the glycol.",
                "kJ/(kg*K)",
                "c_W",
                default=4.2,
                default_reason="liquid water",
            ),
            Param(
                "reflux_share",
                "Water condensed at the top of the still and returned, over the water removed.",
                symbol="f_R",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "loss_share",
                "Share of the duty that is lost to the surroundings.",
                unit="1",
                symbol="f_l",
                hard_min=0.0,
                hard_max=0.9,
            ),
            positive(
                "glycol_density", "Density of the glycol, for the duty per volume.", "kg/m**3", "ρ_G", required=False
            ),
            temperature(
                "absorber_temperature",
                "Temperature of the rich glycol before the exchanger, for the heat recovered.",
                "t_A",
                required=False,
            ),
        ),
        outputs=(
            Output("glycol_heat", "Warming of the glycol.", "kW", "Q_G"),
            Output("water_warming", "Warming of the water.", "kW", "Q_1"),
            Output("water_evaporation", "Evaporation of the water.", "kW", "Q_2"),
            Output("reflux_heat", "Evaporation of the reflux.", "kW", "Q_3"),
            Output("loss", "Losses.", "kW", "Q_l"),
            Output("duty", "Duty of the reboiler.", "kW", "Q_R"),
            Output("duty_per_water", "Duty per mass of water.", "kJ/kg", "q_W"),
            Output("duty_per_glycol", "Duty per volume of glycol.", "MJ/m**3", "q_G"),
            Output("circulation", "Volume of glycol per mass of water.", "L/kg", "v_W"),
            Output("recovered", "Heat that the exchanger gives back.", "kW", "Q_E"),
        ),
        formulas=(
            "Q_G = m_G·c_G·(t_2 − t_1)",
            "Q_1 = m_W·c_W·(t_2 − t_1), Q_2 = m_W·h_W",
            "Q_3 = f_R·m_W·h_W",
            "Q_R = (Q_G + Q_1 + Q_2 + Q_3)/(1 − f_l), Q_l = f_l·Q_R",
            "q_W = Q_R/m_W, q_G = Q_R·ρ_G/m_G, v_W = m_G/(ρ_G·m_W)",
            "Q_E = (m_G·c_G + m_W·c_W)·(t_1 − t_A)",
        ),
        assumptions=(
            "Steady operation; the vapour leaves the reboiler as steam.",
            "The heat with which water is bound to the glycol is small and left out.",
        ),
        limitations=(
            "Stripping gas and dissolved hydrocarbons need heat of their own.",
            ("The highest temperature of the reboiler is set by the decay of the glycol; take it from the supplier."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6003",
            "mechanical/X-6004",
            "mechanical/X-1005",
        ),
        formula=_formula,
    )
)
