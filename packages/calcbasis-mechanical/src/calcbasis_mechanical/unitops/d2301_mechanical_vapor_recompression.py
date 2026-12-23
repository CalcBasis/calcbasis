"""mechanical/D-2301 — power of mechanical vapour recompression."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IF97,
    WATER_HEAT,
    bisect,
    latent_heat,
    positive,
    region1,
    region2,
    scope_error,
    vapour_pressure,
)

CALC_ID = "mechanical/D-2301"


def _formula(v, ctx):
    boiling, rise, target = v["boiling_temperature"], v["boiling_point_rise"], v["condensing_temperature"]
    pure = boiling - rise
    if pure < 0.01:
        raise scope_error(CALC_ID, "the vapour would condense below 0 °C.", "Check the boiling point rise.")
    if target <= boiling:
        raise scope_error(
            CALC_ID, "the compressed vapour must condense hotter than the liquor boils.", "Raise the outlet pressure."
        )
    p1 = vapour_pressure(pure) / 1000.0 * (1.0 - v["suction_loss"])  # MPa
    p2 = vapour_pressure(target) / 1000.0
    start = region2(boiling + 273.15, p1)
    ideal = bisect(lambda k: region2(k, p2)["s"] - start["s"], target + 273.15 - 1.0, 1073.15)
    work = (region2(ideal, p2)["h"] - start["h"]) / v["isentropic_efficiency"]
    after = start["h"] + work
    if region2(1073.15, p2)["h"] < after:
        raise scope_error(
            CALC_ID, "the vapour would leave hotter than 800 °C.", "Compress in stages with a smaller lift."
        )
    hot = bisect(lambda k: region2(k, p2)["h"] - after, target + 273.15 - 1.0, 1073.15) - 273.15
    flow = v["vapor_flow"]
    dew, liquid = region2(target + 273.15, p2)["h"], region1(target + 273.15, p2)["h"]
    spray = v["spray_temperature"]
    if spray is not None and spray >= target:
        raise scope_error(CALC_ID, "the spray water is hotter than the vapour condenses.", "Use colder water.")
    cold = dew - (liquid if spray is None else liquid - WATER_HEAT * (target - spray))
    water = flow * max(after - dew, 0.0) / cold
    useful = after - liquid
    power = flow * work / 3600.0 / v["drive_efficiency"]
    if p2 / p1 > 2.2:
        ctx.warn("two_stages", "The pressure ratio is above about 2, which usually takes more than one stage or fan.")
    return {
        "shaft_power": flow * work / 3600.0,
        "electric_power": power,
        "specific_energy": 1000.0 * power / flow,
        "pressure_ratio": p2 / p1,
        "suction_pressure": 1000.0 * p1,
        "discharge_pressure": 1000.0 * p2,
        "discharge_temperature": hot,
        "superheat": hot - target,
        "spray_water": water,
        "useful_heat": flow * useful / 3600.0,
        "performance_coefficient": flow * useful / 3600.0 / power,
        "steam_replaced": flow * useful / latent_heat(target),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mechanical vapour recompression: power and discharge temperature",
        version="1.0.0",
        summary=(
            "Power of a compressor or fan that raises the vapour of an evaporator to a pressure where it can heat "
            "the same evaporator, with its superheat, the spray water and the steam it replaces."
        ),
        keywords=(
            "mechanical vapor recompression",
            "MVR evaporator",
            "vapor compressor power",
            "heat pump evaporator",
            "specific energy of evaporation",
            "机械蒸汽再压缩",
            "MVR蒸发器",
            "蒸汽压缩机功率",
            "二次蒸汽压缩",
            "吨水电耗",
        ),
        inputs=(
            positive("vapor_flow", "Vapour drawn from the evaporator.", "kg/h", "G"),
            Param(
                "boiling_temperature",
                "Boiling temperature of the liquor, which is also the temperature of its vapour.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=200.0,
            ),
            Param(
                "boiling_point_rise",
                "Boiling point rise of the liquor.",
                unit="delta_degC",
                symbol="Δt_b",
                required=False,
                default=0.0,
                default_reason="thin liquor",
                hard_min=0.0,
            ),
            Param(
                "condensing_temperature",
                "Temperature at which the compressed vapour condenses in the heater.",
                unit="degC",
                symbol="t_2",
                hard_min=0.01,
                hard_max=250.0,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the compressor.",
                unit="1",
                symbol="η_s",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of the motor, the gear and the drive.",
                unit="1",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="shaft power",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "suction_loss",
                "Pressure lost in the separator and the suction duct, over the suction pressure.",
                unit="1",
                symbol="y_p",
                required=False,
                default=0.0,
                default_reason="no pressure loss",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "spray_temperature",
                "Temperature of the water sprayed in to remove the superheat. Condensate at the condensing temperature if left out.",
                unit="degC",
                symbol="t_w",
                hard_min=0.01,
                hard_max=250.0,
                required=False,
            ),
        ),
        outputs=(
            Output("shaft_power", "Power at the shaft.", "kW", "P_s"),
            Output("electric_power", "Power of the drive.", "kW", "P_e"),
            Output("specific_energy", "Energy per tonne of vapour.", "kW*hour/tonne", "e"),
            Output("pressure_ratio", "Pressure ratio.", "1", "R_p"),
            Output("suction_pressure", "Absolute pressure at the inlet.", "kPa", "p_1"),
            Output("discharge_pressure", "Absolute pressure at the outlet.", "kPa", "p_2"),
            Output("discharge_temperature", "Temperature of the vapour at the outlet.", "degC", "t_d"),
            Output("superheat", "Superheat at the outlet.", "delta_degC", "Δt_u"),
            Output("spray_water", "Water that takes the superheat away.", "kg/h", "m_w"),
            Output("useful_heat", "Heat that the compressed vapour gives when it condenses.", "kW", "q"),
            Output("performance_coefficient", "Heat given per power of the drive.", "1", "R_e"),
            Output("steam_replaced", "Live steam at the condensing temperature with the same heat.", "kg/h", "S"),
        ),
        formulas=(
            "p_1 = p_s(t_1 − Δt_b)·(1 − y_p), p_2 = p_s(t_2), R_p = p_2/p_1",
            "s(t_i, p_2) = s(t_1, p_1)",
            "w = [h(t_i, p_2) − h(t_1, p_1)]/η_s, h(t_d, p_2) = h(t_1, p_1) + w",
            "P_s = G·w/3600, P_e = P_s/η_m, e = 1000·P_e/G",
            "m_w = G·[h(t_d, p_2) − h″(t_2)]/[h″(t_2) − h_w]",
            "q = G·[h(t_d, p_2) − h′(t_2)]/3600, R_e = q/P_e, S = 3600·q/r(t_2)",
        ),
        assumptions=(
            (
                "The vapour leaves the liquor at the boiling temperature of the liquor, superheated by the "
                "boiling point rise."
            ),
            ("Properties of steam from the industrial formulation IAPWS-IF97; no heat is lost in the compressor."),
        ),
        limitations=(
            ("The vapour must be free of drops and foam and hold little air."),
            (
                "The heating surface follows from the difference t_2 − t_1, which is small: compare its cost with "
                "the power."
            ),
        ),
        sources=(IF97,),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2303",
            "mechanical/D-1204",
            "mechanical/D-2009",
        ),
        formula=_formula,
    )
)
