"""mechanical/F-1312 — breather of a hydraulic tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_WATER, NPL_HUMIDITY, vapour_pressure_water
from ._common import MECHANICS
from ._oil import positive

DES_CASE = Source(
    title="Desiccant breather data sheet (series BD)",
    publisher="Livingston & Haven",
    license_status="method_cited",
    url="https://zoro.com/static/cms/enhanced_pdf/Hyde%20Park%20Partners%20Inc%20dba%20Livingston%20and%20Haven_"
    "Breatherxxdrymicronsxxdcbea3.pdf",
    note="Read for the data such a breather comes with: a rated air flow (35 scfm, 990 L/min, for BD 100 to BD 400) and a "
    "water capacity (0.1 L for BD 100, 0.4 L for BD 400). The sheet gives no sizing rule.",
)

CALC_ID = "mechanical/F-1312"


def _formula(v, ctx):
    ratio = v["area_ratio"]
    draw = v["pump_flow"] * (1.0 - 1.0 / ratio)
    push = v["pump_flow"] * (ratio - 1.0)
    peak = max(draw, push) + v["other_flow"]
    needed = peak * v["flow_reserve"]
    out = {"air_flow_in": draw + v["other_flow"], "air_flow_out": push + v["other_flow"], "needed_air_flow": needed}
    rated = v["rated_air_flow"]
    if rated is not None:
        out["use_of_breather"] = needed / rated
        if needed > rated * (1.0 + 1e-9):
            ctx.warn("breather_too_small", "The tank breathes more air than the breather is rated for.")
    volume, cycles, humidity = v["volume_per_cycle"], v["cycles_per_day"], v["relative_humidity"]
    if volume is not None and cycles is not None:
        air = volume * cycles
        out["air_per_day"] = air
        if humidity is not None:
            pascal = 1e5 * humidity * vapour_pressure_water(v["air_temperature"])
            density = pascal * M_WATER / (GAS_CONSTANT * (v["air_temperature"] + KELVIN)) * 1000.0
            water = density * air / 1000.0
            out["water_per_day"] = water
            if v["water_capacity"] is not None:
                out["breather_life"] = v["water_capacity"] / water
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tank breather: air flow, water drawn in and life of a desiccant breather",
        version="1.0.1",
        summary=(
            "Air flow a hydraulic tank breathes when single-rod cylinders extend and retract, the air flow the "
            "breather must be rated for, and the water the moist air would carry into the tank per day, with the "
            "days a desiccant breather lasts."
        ),
        keywords=(
            "tank breather size",
            "reservoir breather air flow",
            "air through the tank breather",
            "desiccant breather life",
            "air filter hydraulic tank",
            "breather filter selection",
            "water ingress through breather",
            "油箱空气滤清器",
            "空气滤清器 通气量",
            "呼吸器 选型",
            "干燥呼吸器 寿命",
            "油箱 进水 湿空气",
        ),
        inputs=(
            positive("pump_flow", "Oil flow of the pump into the cylinders.", "L/min", "Q"),
            Param(
                "area_ratio",
                "Piston area over ring area of the cylinders, see mechanical/F-3001. 1 for motors and "
                "double-rod cylinders.",
                symbol="φ",
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "other_flow",
                "Further change of the oil volume, for example by accumulators or filling.",
                unit="L/min",
                symbol="Q_x",
                required=False,
                default=0.0,
                default_reason="only the cylinders move the oil level",
                hard_min=0.0,
            ),
            Param(
                "flow_reserve",
                "Factor for a breather that clogs with time.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="no reserve asked for",
                hard_min=1.0,
                hard_max=100.0,
            ),
            positive("rated_air_flow", "Rated air flow of the breather you look at.", "L/min", "Q_r", required=False),
            positive(
                "volume_per_cycle",
                "Oil volume by which the level falls and rises in a cycle: the volume of the rods.",
                "L",
                "V",
                required=False,
            ),
            positive("cycles_per_day", "Cycles per day.", "1", "z", required=False),
            Param(
                "air_temperature",
                "Temperature of the air outside.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="air in a hall",
                hard_min=-45.0,
                hard_max=60.0,
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the air outside. Between 0 and 1, or in percent with the unit %.",
                symbol="φ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "water_capacity", "Water the desiccant takes up, from the data sheet.", "g", "m_w", required=False
            ),
        ),
        outputs=(
            Output("air_flow_in", "Largest air flow into the tank, while the cylinders extend.", "L/min", "Q_i"),
            Output("air_flow_out", "Largest air flow out of the tank, while the cylinders retract.", "L/min", "Q_o"),
            Output("needed_air_flow", "Air flow the breather must be rated for.", "L/min", "Q_n"),
            Output("use_of_breather", "Needed air flow over the rated one.", "1", "x"),
            Output("air_per_day", "Air drawn in per day.", "L", "V_d"),
            Output("water_per_day", "Water vapour in this air.", "g", "m_d"),
            Output("breather_life", "Days until the desiccant is full.", "day", "t"),
        ),
        formulas=(
            "Q_i = Q·(1 − 1/φ) + Q_x",
            "Q_o = Q·(φ − 1) + Q_x",
            "Q_n = k·max(Q_i, Q_o), x = Q_n/Q_r",
            "e = φ_a·6.112 mbar·exp[17.62·T/(243.12 + T)]",
            "V_d = V·z",
            "m_d = V_d·e·M_w/(R·T_K)",
            "t = m_w/m_d",
        ),
        assumptions=(
            (
                "The pump flow goes into the cylinders on both strokes, and the tank is open to the air only "
                "through the breather."
            ),
            ("The desiccant takes all water out of the air that is drawn in."),
        ),
        limitations=(
            ("A burst hose or a fast stop of a large machine can move the level faster than the working cycle."),
            ("Water also comes in along the rods and from coolers; the breather stops only the share from the air."),
            "The relative humidity counts against liquid water, also below 0 °C.",
        ),
        sources=(
            MECHANICS,
            NPL_HUMIDITY,
            DES_CASE,
        ),
        related=(
            "mechanical/F-3001",
            "mechanical/F-8003",
            "mechanical/F-9004",
            "mechanical/F-1308",
        ),
        formula=_formula,
    )
)
