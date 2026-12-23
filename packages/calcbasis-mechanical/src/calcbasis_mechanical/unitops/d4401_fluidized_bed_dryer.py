"""mechanical/D-4401 — bed area and air of a fluidized bed dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    G,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    volume,
)

CALC_ID = "mechanical/D-4401"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "ambient_", pressure)
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if not x2 < x1 < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    t1, tb, tf = v["air_inlet_temperature"], v["bed_temperature"], v["feed_temperature"]
    if not t0 <= t1 or not tb < t1:
        raise scope_error(CALC_ID, "the air must enter hotter than the ambient air and the bed.", "Check the values.")
    lowest, velocity, highest = v["minimum_velocity"], v["bed_velocity"], v["terminal_velocity"]
    if velocity <= lowest:
        raise scope_error(CALC_ID, "at this velocity the bed does not fluidize.", "Raise bed_velocity.")
    if highest is not None and velocity >= highest:
        raise scope_error(CALC_ID, "this velocity blows the particles out.", "Lower bed_velocity.")
    solid = v["feed_rate"] * (1.0 - x1)
    d1, d2 = x1 / (1.0 - x1), x2 / (1.0 - x2)
    water = solid * (d1 - d2)
    vapor = enthalpy(tb, 1.0) - 1.006 * tb - WATER_HEAT * tf
    warm = solid * (v["solid_specific_heat"] / 1000.0 + d2 * WATER_HEAT) * (tb - tf)
    need = (water * vapor + warm) * (1.0 + v["loss_share"])
    if need <= 0.0:
        raise scope_error(CALC_ID, "the hot feed gives more heat than the drying needs.", "Check its temperature.")
    air = need / ((1.006 + 1.86 * w0) * (t1 - tb))
    w2 = w0 + water / air
    if w2 > saturated_humidity(tb, pressure):
        raise scope_error(CALC_ID, "the air would leave oversaturated.", "Use a hotter bed or colder inlet air.")
    gas = air * volume(tb, w2, pressure)  # m³/h
    area = gas / (3600.0 * velocity)
    mass = v["bed_mass_per_area"] * area
    flow = solid * (1.0 + d2)
    if velocity > 10.0 * lowest:
        ctx.warn("vigorous", "More than ten times the minimum velocity: expect large bubbles and much dust.")
    return {
        "bed_area": area,
        "bed_diameter": (4.0 * area / math.pi) ** 0.5,
        "dry_air": air,
        "evaporation": water,
        "outlet_humidity": w2,
        "outlet_relative_humidity": relative_humidity(tb, w2, pressure),
        "outlet_volume_flow": gas,
        "heater_duty": air * (1.006 + 1.86 * w0) * (t1 - t0) / 3600.0,
        "bed_pressure_drop": v["bed_mass_per_area"] * G / 1000.0,
        "holding_time": 60.0 * mass / flow,
        "fluidization_number": velocity / lowest,
        "evaporation_per_area": water / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fluidized bed dryer: bed area and air flow",
        version="1.0.0",
        summary=(
            "Air flow, bed area, pressure drop and mean residence time of a fluidized bed dryer from the heat "
            "balance and the velocity in the bed."
        ),
        keywords=(
            "fluidized bed dryer",
            "fluid bed dryer area",
            "fluidization velocity",
            "bed diameter",
            "residence time",
            "流化床干燥器",
            "沸腾干燥",
            "流化床面积",
            "流化速度",
            "床层直径",
            "停留时间",
        ),
        inputs=(
            *air_inputs("ambient_", "ambient air", "_0"),
            PRESSURE,
            ALTITUDE,
            positive("feed_rate", "Wet feed.", "kg/h", "F_1"),
            share("initial_moisture", "Moisture of the feed, on wet basis.", "x_1"),
            share("final_moisture", "Moisture of the product, on wet basis.", "x_2"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.01, hard_max=150.0
            ),
            Param(
                "air_inlet_temperature",
                "Temperature of the hot air.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=200.0,
            ),
            Param(
                "bed_temperature",
                "Temperature of the bed, at which air and product leave.",
                unit="degC",
                symbol="t_b",
                hard_min=0.01,
                hard_max=150.0,
            ),
            positive(
                "minimum_velocity",
                "Velocity at which the bed begins to fluidize, from mechanical/S-6302.",
                "m/s",
                "u_mf",
            ),
            positive(
                "bed_velocity", "Velocity of the air over the empty bed, at the state of the outlet air.", "m/s", "u"
            ),
            positive(
                "terminal_velocity",
                "Velocity at which the smallest particles to keep are blown out, from mechanical/S-1001.",
                "m/s",
                "u_t",
                required=False,
            ),
            positive("bed_mass_per_area", "Solid held per area of the bed.", "kg/m**2", "m_A"),
            positive(
                "solid_specific_heat",
                "Specific heat of the dry solid.",
                "J/(kg*K)",
                "c_s",
                required=False,
                default=1500.0,
                default_reason="typical of organic solids",
            ),
            Param(
                "loss_share",
                "Heat lost over the heat the drying takes.",
                unit="1",
                symbol="y_q",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("bed_area", "Area of the bed.", "m**2", "A"),
            Output("bed_diameter", "Diameter of a round bed.", "m", "D"),
            Output("dry_air", "Dry air.", "kg/h", "G"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("outlet_humidity", "Water in the air behind the bed, per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity", "Relative humidity of the air behind the bed.", "1", "φ_2"),
            Output("outlet_volume_flow", "Volume flow behind the bed.", "m**3/h", "Q_2"),
            Output("heater_duty", "Heat of the air heater.", "kW", "q"),
            Output("bed_pressure_drop", "Pressure drop of the bed without the distributor.", "kPa", "Δp_b"),
            Output("holding_time", "Mean residence time.", "min", "t_h"),
            Output("fluidization_number", "Velocity over the minimum velocity.", "1", "N_u"),
            Output("evaporation_per_area", "Water evaporated per area and hour.", "kg/(m**2*hour)", "R_A"),
        ),
        formulas=(
            "m_v = F_1·(1 − x_1)·[x_1/(1 − x_1) − x_2/(1 − x_2)]",
            "G·(1.006 + 1.86·W_0)·(t_1 − t_b) = {m_v·(2501 + 1.86·t_b − 4.186·t_F) + G_s·[c_s/1000 + 4.186·x_2/(1 − x_2)]·(t_b − t_F)}·(1 + y_q), G_s = F_1·(1 − x_1)",
            "W_2 = W_0 + m_v/G, Q_2 = G·v(t_b, W_2)",
            "A = Q_2/(3600·u), D = (4·A/π)^0.5, N_u = u/u_mf",
            "Δp_b = 9.80665·m_A/1000, t_h = 60·m_A·A/[F_1 − m_v]",
            "q = G·(1.006 + 1.86·W_0)·(t_1 − t_0)/3600, R_A = m_v/A",
        ),
        assumptions=(
            ("The bed is mixed: air and product leave at the temperature of the bed."),
            (
                "The bed is wide enough to hold the residence time that the drying needs, which must be checked "
                "with a test."
            ),
        ),
        limitations=(
            (
                "The heat balance gives the least area. If the water moves slowly inside the particles the "
                "residence time decides; compare the holding time with mechanical/D-4006."
            ),
            ("In one mixed bed part of the feed leaves early and wetter than the mean."),
        ),
        sources=(
            BALANCE,
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4405",
            "mechanical/S-6302",
            "mechanical/S-6303",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
