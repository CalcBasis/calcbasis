"""mechanical/D-2403 — circulation, tubes and surface of a forced circulation evaporator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, IF97, check_solution_temperature, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-2403"


def _formula(v, ctx):
    boiling, steam, rise = v["boiling_temperature"], v["steam_temperature"], v["temperature_rise"]
    check_solution_temperature(CALC_ID, boiling)
    hot = boiling + rise
    if hot >= steam:
        raise scope_error(
            CALC_ID,
            f"the liquor would leave the tubes at {hot:.4g} °C, not below the steam at {steam:.4g} °C.",
            "Allow a smaller rise or take hotter steam.",
        )
    duty, cp = v["heat_duty"], v["specific_heat"]
    mass = 3.6e6 * duty / (cp * rise)
    volume = mass / v["liquid_density"]
    d = v["tube_inner_diameter"] / 1000.0
    tubes = volume / 3600.0 / (v["tube_velocity"] * math.pi / 4.0 * d**2)
    mean = rise / math.log((steam - boiling) / (steam - hot))
    out = {
        "circulation_mass": mass,
        "circulation_volume": volume,
        "outlet_temperature": hot,
        "flash_share": cp * rise / 1000.0 / latent_heat(boiling),
        "tubes_per_pass": max(1, math.ceil(tubes - 1e-9)),
        "log_mean_difference": mean,
    }
    if v["heat_transfer_coefficient"] is not None:
        area = 1000.0 * duty / (v["heat_transfer_coefficient"] * mean)
        out["area"] = area
        out["total_tube_length"] = area / (math.pi * d * out["tubes_per_pass"])
    if rise > 10.0:
        ctx.warn(
            "large_rise", "A rise of more than 10 °C per pass makes a high supersaturation where the liquor flashes."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circulation of a forced circulation evaporator",
        version="1.0.0",
        summary=(
            "Flow that must be pumped through the heater so that the liquor warms by no more than the allowed "
            "rise, with the number of tubes for the chosen velocity, the logarithmic mean temperature difference "
            "and the surface."
        ),
        keywords=(
            "forced circulation evaporator",
            "circulation rate",
            "circulation pump flow",
            "superheat per pass",
            "crystallizing evaporator heater",
            "强制循环蒸发器",
            "循环量",
            "循环泵流量",
            "加热室温升",
            "过热度",
        ),
        inputs=(
            positive("heat_duty", "Heat that passes the heater, for example from mechanical/D-2001.", "kW", "q"),
            positive("specific_heat", "Specific heat of the liquor.", "J/(kg*K)", "c_L"),
            positive("liquid_density", "Density of the liquor.", "kg/m**3", "ρ"),
            positive(
                "temperature_rise",
                "Allowed temperature rise of the liquor in one pass.",
                "delta_degC",
                "Δt_p",
                hard_max=100.0,
            ),
            Param(
                "boiling_temperature",
                "Temperature of the boiling liquor, which enters the heater.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=340.0,
            ),
            Param(
                "steam_temperature",
                "Condensing temperature of the steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.01,
                hard_max=370.0,
            ),
            positive("tube_velocity", "Velocity chosen for the tubes.", "m/s", "u"),
            positive("tube_inner_diameter", "Inner diameter of the tubes.", "mm", "d_i"),
            positive(
                "heat_transfer_coefficient",
                "Overall coefficient based on the inner surface, for the area.",
                "W/(m**2*K)",
                "U",
                required=False,
            ),
        ),
        outputs=(
            Output("circulation_volume", "Flow of the circulation pump.", "m**3/h", "Q_c"),
            Output("circulation_mass", "Mass flow through the heater.", "kg/h", "m_c"),
            Output("outlet_temperature", "Temperature of the liquor after the heater.", "degC", "t_2"),
            Output("flash_share", "Share of the flow that evaporates per pass.", "1", "f_v"),
            Output("tubes_per_pass", "Tubes side by side in one pass, rounded up.", "1", "n_t"),
            Output("log_mean_difference", "Logarithmic mean temperature difference.", "delta_degC", "Δt_m"),
            Output("area", "Inner surface of the tubes.", "m**2", "A"),
            Output("total_tube_length", "Tube length summed over the passes.", "m", "L_t"),
        ),
        formulas=(
            "m_c = 3.6·10⁶·q/(c_L·Δt_p), Q_c = m_c/ρ",
            "t_2 = t_1 + Δt_p, f_v = c_L·Δt_p/(1000·r(t_1))",
            "n_t = Q_c/(3600·u·(π/4)·(d_i/1000)²), rounded up",
            "Δt_m = Δt_p/ln[(t_S − t_1)/(t_S − t_2)]",
            "A = 1000·q/(U·Δt_m), L_t = A/(π·(d_i/1000)·n_t)",
        ),
        assumptions=(
            ("The liquor does not boil in the tubes: all vapour forms after the heater."),
            ("The cooler feed is mixed in without a change of the inlet temperature."),
        ),
        limitations=(
            ("The heater must lie deep enough below the liquid level to keep the hot liquor from boiling."),
            ("The coefficient depends on the velocity: calculate it for the tubes that result."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2001",
            "mechanical/D-3301",
        ),
        formula=_formula,
    )
)
