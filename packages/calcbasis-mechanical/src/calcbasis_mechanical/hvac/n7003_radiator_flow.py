"""mechanical/N-7003 — water flow and return temperature of a radiator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GBT_13754, WATER, bisect, degrees, excess_temperature, one_of, own, scope_error

CALC_ID = "mechanical/N-7003"


def _formula(v, ctx):
    tf, room = v["flow_temperature"], v["room_temperature"]
    known = one_of(CALC_ID, v, ("water_flow", "heat_wanted"))
    if tf <= room:
        raise scope_error(CALC_ID, "the water is not warmer than the room.", "The radiator would give no heat.")

    def output(tr):
        return v["rated_output"] * (excess_temperature(tf, tr, room, v["mean"]) / v["rated_excess"]) ** v["exponent"]

    largest = output(tf)
    if known == "water_flow":
        capacity = v["water_flow"] / 3600.0 * WATER
        tr = bisect(lambda t: output(t) - capacity * (tf - t), room, tf)
    else:
        if v["heat_wanted"] >= largest:
            raise scope_error(
                CALC_ID, "no flow gives so much heat.", "Take a larger radiator or a higher flow temperature."
            )
        if v["heat_wanted"] <= output(room + 1e-9 * (tf - room)):
            raise scope_error(
                CALC_ID, "the return would be as cold as the room.", "Use the logarithmic mean for so little heat."
            )
        tr = bisect(lambda t: output(t) - v["heat_wanted"], room, tf)
    heat = output(tr) if known == "water_flow" else v["heat_wanted"]
    flow = v["water_flow"] if known == "water_flow" else 3600.0 * heat / (WATER * (tf - tr))
    return {
        "output": heat,
        "return_temperature": tr,
        "flow": flow,
        "excess": excess_temperature(tf, tr, room, v["mean"]),
        "largest_output": largest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radiator: water flow and return temperature",
        version="1.0.0",
        summary=(
            "Return temperature and heat of a radiator for a given water flow, or the flow that gives a wanted "
            "heat, from its characteristic equation and the heat balance of the water."
        ),
        keywords=(
            "radiator flow rate",
            "radiator return temperature",
            "radiator balancing",
            "thermostatic valve flow",
            "heating water flow per radiator",
            "散热器流量",
            "回水温度",
            "散热器热平衡",
            "暖气片水流量",
        ),
        inputs=(
            Param(
                "rated_output",
                "Heat of the radiator at its rating.",
                unit="W",
                symbol="Q_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_excess",
                "Excess temperature of the rating: 44.5 K after GB/T 13754-2017.",
                unit="delta_degC",
                symbol="ΔT_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exponent",
                "Exponent of the characteristic equation of the radiator.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                hard_max=2.0,
                soft_min=1.1,
                soft_max=1.5,
                range_reason="most radiators",
            ),
            degrees("flow_temperature", "Temperature of the water entering the radiator.", "t_f", 0.0, 200.0),
            degrees("room_temperature", "Temperature of the room.", "t_n", -20.0, 50.0),
            Param(
                "water_flow",
                "Mass flow of the water. Give this or the heat.",
                unit="kg/h",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "heat_wanted",
                "Heat that the radiator should give.",
                unit="W",
                symbol="Q_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "mean",
                "Excess temperature from the arithmetic or the logarithmic mean.",
                kind="choice",
                choices=("arithmetic", "logarithmic"),
                default="logarithmic",
                default_reason="right also for small flows",
            ),
        ),
        outputs=(
            Output("output", "Heat of the radiator.", "W", "Q"),
            Output("return_temperature", "Temperature of the water leaving it.", "degC", "t_r"),
            Output("flow", "Mass flow of the water.", "kg/h", "G_w"),
            Output("excess", "Excess temperature of the water over the room.", "delta_degC", "ΔT"),
            Output("largest_output", "Heat at an endless flow.", "W", "Q_max"),
        ),
        formulas=(
            "Q = Q_N·(ΔT/ΔT_N)^n",
            "Q = (G_w/3600)·4187·(t_f − t_r)",
            "ΔT = (t_f − t_r)/ln[(t_f − t_n)/(t_r − t_n)], or ΔT = (t_f + t_r)/2 − t_n",
            "Q_max = Q_N·[(t_f − t_n)/ΔT_N]^n",
        ),
        assumptions=(
            "Water has 4187 J/(kg·K).",
            "The exponent does not depend on the flow.",
        ),
        limitations=(
            "At very small flows the water spreads unevenly and the radiator gives less than calculated.",
            "Doubling the flow adds little heat, because the return temperature rises with it.",
        ),
        sources=(
            GBT_13754,
            own("Heat balance of the water", "The heat given off is the flow times the drop of temperature."),
        ),
        related=(
            "mechanical/N-7001",
            "mechanical/N-7002",
            "mechanical/N-7008",
        ),
        formula=_formula,
    )
)
