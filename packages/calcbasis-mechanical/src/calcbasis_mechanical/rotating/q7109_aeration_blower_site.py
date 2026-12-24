"""mechanical/Q-7109 — turbo blower at another altitude, temperature and humidity."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..unitops._common import vapor_pressure
from ._common import (
    ATMOSPHERE,
    ATMOSPHERIC_PRESSURE,
    IDEAL_GAS,
    KELVIN,
    M_AIR,
    M_WATER,
    PSYCHROLIB,
    R_GAS,
    SIMILARITY,
    altitude_input,
    isentropic_exponent,
    scope_error,
    site_pressure,
)

CALC_ID = "mechanical/Q-7109"


def _formula(v, ctx):
    site = site_pressure(CALC_ID, v, ctx)
    inlet = site - v["inlet_loss"]
    t1 = v["inlet_temperature"] + KELVIN
    if v["inlet_temperature"] < -100.0:
        raise scope_error(CALC_ID, "the inlet is colder than any site.", "Check the temperature.")
    water = v["relative_humidity"] * vapor_pressure(v["inlet_temperature"])
    dry = inlet - water
    if dry <= 0.0:
        raise scope_error(CALC_ID, "no pressure is left for the dry air.", "Check inlet loss and atmospheric pressure.")
    kappa = isentropic_exponent(1.4)
    flow = v["dry_air_flow"] * ATMOSPHERE / dry * t1 / KELVIN
    density = (dry * M_AIR + water * M_WATER) / (R_GAS * t1)
    ratio = (site + v["gauge_pressure"]) / inlet
    rise = (ratio**kappa - 1.0) / kappa
    head = inlet / density * rise
    mass = density * flow
    reference = R_GAS * (v["curve_temperature"] + KELVIN) / M_AIR
    if ratio > 3.0:
        ctx.warn(
            "compressor", "Above a ratio of 3 a machine with several stages is usual; one efficiency is too coarse."
        )
    return {
        "inlet_flow": flow,
        "shaft_power": mass / 3600.0 * head / v["isentropic_efficiency"],
        "head": head,
        "pressure_ratio": ratio,
        "curve_pressure_rise": v["curve_pressure"] * ((1.0 + kappa * head / reference) ** (1.0 / kappa) - 1.0),
        "outlet_temperature": t1 * (1.0 + kappa * rise / v["isentropic_efficiency"]) - KELVIN,
        "inlet_density": density,
        "mass_flow": mass,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Turbo blower at another altitude, temperature and humidity",
        version="1.0.0",
        summary="Inlet flow, head and power of a turbo blower that must deliver a given amount of dry air on a hot, humid or high site, and the pressure rise that it must show at the conditions of its curve.",
        keywords=(
            "aeration blower site conditions",
            "blower altitude correction",
            "blower humidity correction",
            "inlet volume from standard flow",
            "离心鼓风机",
            "曝气鼓风机修正",
            "海拔修正",
            "湿度修正",
            "标准状态换算",
        ),
        inputs=(
            Param(
                "dry_air_flow",
                "Dry air needed, as volume at 0 °C and 101.325 kPa.",
                unit="m**3/h",
                symbol="Q_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gauge_pressure",
                "Gauge pressure at the blower outlet.",
                unit="kPa",
                symbol="p_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Air temperature at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the air at the inlet, as 0.6 for 60 %.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            altitude_input("Altitude of the site, to estimate the atmospheric pressure."),
            ATMOSPHERIC_PRESSURE,
            Param(
                "inlet_loss",
                "Pressure loss of filter and inlet duct.",
                unit="kPa",
                symbol="Δp_i",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the blower with its bearings.",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "curve_temperature",
                "Inlet temperature of the maker's curve.",
                unit="degC",
                symbol="t_r",
                required=False,
                default=20.0,
                default_reason="usual for blower curves",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "curve_pressure",
                "Inlet pressure of the maker's curve.",
                unit="kPa",
                symbol="p_r",
                required=False,
                default=101.325,
                default_reason="standard atmosphere",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inlet_flow", "Flow of humid air at the inlet.", "m**3/h", "Q_1"),
            Output("shaft_power", "Power at the shaft.", "kW", "P"),
            Output("head", "Isentropic head.", "kJ/kg", "h_s"),
            Output("pressure_ratio", "Absolute outlet pressure over inlet pressure.", "1", "r"),
            Output(
                "curve_pressure_rise",
                "Pressure rise that the blower must show at the same flow on its curve.",
                "kPa",
                "Δp_r",
            ),
            Output("outlet_temperature", "Air temperature at the outlet.", "degC", "t_2"),
            Output("inlet_density", "Density of the humid air at the inlet.", "kg/m**3", "ρ_1"),
            Output("mass_flow", "Mass flow of humid air.", "kg/hour", "m"),
        ),
        formulas=(
            "p_1 = p_a − Δp_i, p_w = φ·p_s(t_1), r = (p_a + p_e)/p_1",
            "Q_1 = Q_n·(101.325/(p_1 − p_w))·T_1/273.15",
            "ρ_1 = [(p_1 − p_w)·M_a + p_w·M_w]/(R·T_1)",
            "h_s = (p_1/ρ_1)·[r^κ − 1]/κ, κ = 0.4/1.4, P = ρ_1·Q_1·h_s/η_s",
            "Δp_r = p_r·{[1 + κ·h_s·M_a/(R·T_r)]^(1/κ) − 1}",
        ),
        assumptions=(
            "At the same speed and inlet volume the blower gives the same head, whatever the air.",
            "Humid air is an ideal gas with cp/cv = 1.4.",
            "The curve of the maker is for dry air.",
        ),
        limitations=(
            "The change of the Mach number between the two states is not counted.",
            "The need for oxygen and its transfer into the water are inputs from the treatment design.",
        ),
        sources=(
            IDEAL_GAS,
            SIMILARITY,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/Q-7110",
            "mechanical/Q-7001",
            "mechanical/Q-7008",
            "mechanical/Q-8101",
        ),
        formula=_formula,
    )
)
