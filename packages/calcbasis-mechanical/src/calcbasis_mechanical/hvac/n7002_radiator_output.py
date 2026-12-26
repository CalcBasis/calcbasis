"""mechanical/N-7002 — output of a radiator at other temperatures."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GBT_13754, degrees, excess_temperature, scope_error

CALC_ID = "mechanical/N-7002"


def _formula(v, ctx):
    tf, tr, room = v["flow_temperature"], v["return_temperature"], v["room_temperature"]
    if not tf >= tr > room:
        raise scope_error(CALC_ID, "flow, return and room temperature have to fall in this order.", "Check them.")
    excess = excess_temperature(tf, tr, room, v["mean"])
    factor = (excess / v["rated_excess"]) ** v["exponent"]
    out = {"excess": excess, "factor": factor, "output": factor * v["rated_output"]}
    if v["heat_needed"] is not None:
        out["needed_rating"] = v["heat_needed"] / factor
        out["cover"] = out["output"] / v["heat_needed"]
        if out["cover"] < 1.0 - 1e-9:
            ctx.warn("too_small", "The radiator gives less heat than the room needs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiator output at other water temperatures",
        version="1.0.0",
        summary=(
            "Heat of a radiator at flow, return and room temperatures other than those of its rating, from the "
            "power law of its characteristic equation, and the rating it needs for a given heat."
        ),
        keywords=(
            "radiator output correction",
            "radiator exponent",
            "excess temperature",
            "radiator low temperature heating",
            "heat pump radiators",
            "delta T 50 conversion",
            "散热器散热量修正",
            "过余温度",
            "非标准工况散热量",
            "低温供暖散热器",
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
            degrees("return_temperature", "Temperature of the water leaving it.", "t_r", 0.0, 200.0),
            degrees("room_temperature", "Temperature of the room.", "t_n", -20.0, 50.0),
            Param(
                "mean",
                "Excess temperature from the arithmetic or the logarithmic mean.",
                kind="choice",
                choices=("arithmetic", "logarithmic"),
                default="arithmetic",
                default_reason="as in the rating",
            ),
            Param(
                "heat_needed",
                "Heat that the room needs.",
                unit="W",
                symbol="Q_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("excess", "Excess temperature of the water over the room.", "delta_degC", "ΔT"),
            Output("factor", "Output over the rated output.", "1", "f_Q"),
            Output("output", "Heat of the radiator.", "W", "Q"),
            Output("needed_rating", "Rated output that gives the needed heat.", "W", "Q_Nn"),
            Output("cover", "Heat over the heat needed.", "1", "u_Q"),
        ),
        formulas=(
            "ΔT = (t_f + t_r)/2 − t_n (arithmetic)",
            "ΔT = (t_f − t_r)/ln[(t_f − t_n)/(t_r − t_n)] (logarithmic)",
            "f_Q = (ΔT/ΔT_N)^n",
            "Q = f_Q·Q_N",
            "Q_Nn = Q_n/f_Q, u_Q = Q/Q_n",
        ),
        assumptions=(
            "The exponent holds from the rating to the temperatures asked for.",
            "The flow is near that of the rating.",
        ),
        limitations=(
            "With a large drop of temperature the arithmetic mean gives too much heat: use the logarithmic one.",
            ("Ratings of other standards use another excess temperature: enter the one that belongs to the rating."),
            "Casings, paint and connections change the output, see mechanical/N-7001.",
        ),
        sources=(GBT_13754,),
        related=(
            "mechanical/N-7001",
            "mechanical/N-7003",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
