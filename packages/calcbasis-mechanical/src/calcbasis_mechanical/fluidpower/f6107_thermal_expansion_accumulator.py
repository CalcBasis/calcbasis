"""mechanical/F-6107 — accumulator that takes up the thermal expansion of locked oil."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6107"

IMD_EXPANSION = Source(
    title="Hydraulic accumulator sizing for thermal expansion",
    publisher="Industrial Monitor Direct",
    license_status="method_cited",
    url="https://industrialmonitordirect.com/blogs/knowledgebase/hydraulic-accumulator-sizing-for-thermal-expansion",
    note="Read for the formula with (β − 3·α)·ΔT·V and for its isothermal example: 1 gal from 40 to 100 °F between "
    "150 and 200 psia needs 81.0 in³. The printed isentropic value of the example contains a rounding error.",
)


def _formula(v, ctx):
    rise = v["hot_temperature"] - v["cold_temperature"]
    net = v["oil_expansion"] - 3.0 * v["pipe_expansion"]
    if rise <= 0.0 or net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil must get warmer and expand more than the pipe. No result is returned.",
            hint="Check that the two temperatures or the two coefficients were not swapped.",
        )
    patm, n = v["atmospheric_pressure"], v["polytropic_exponent"]
    p0, p1, p2 = (v[k] + patm for k in ("precharge_pressure", "working_pressure", "maximum_pressure"))
    if not p0 <= p1 < p2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressures must rise from precharge over working to maximum pressure.",
            hint="Set the precharge at or a little below the working pressure of the cold line.",
        )
    extra = v["oil_volume"] * net * rise
    share = (p0 / p1) ** (1.0 / n) - (p0 / p2) ** (1.0 / n)
    out = {"extra_volume": extra, "accumulator_volume": extra / share, "usable_share": share}
    if v["bulk_modulus"] is not None:
        out["pressure_without"] = v["working_pressure"] + 10.0 * v["bulk_modulus"] * net * rise
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator size for thermal expansion of oil in a closed line",
        version="1.0.0",
        summary=(
            "Gas volume of the accumulator that takes up the oil when a closed line warms up, so that the "
            "pressure stays below a limit, and the pressure the line would reach without it."
        ),
        keywords=(
            "thermal expansion accumulator",
            "locked line",
            "trapped oil warms up",
            "expansion compensation",
            "closed circuit temperature",
            "热膨胀补偿",
            "封闭管路升温",
            "蓄能器热补偿",
            "温升压力",
            "油液受热膨胀",
        ),
        inputs=(
            positive("oil_volume", "Oil locked in the line.", "L", "V"),
            Param(
                "cold_temperature",
                "Temperature when the line is closed.",
                unit="degC",
                symbol="T_1",
                hard_min=-100.0,
                hard_max=300.0,
            ),
            Param(
                "hot_temperature",
                "Highest temperature of the oil.",
                unit="degC",
                symbol="T_2",
                hard_min=-100.0,
                hard_max=300.0,
            ),
            pressure("working_pressure", "Gauge pressure when the line is closed.", "p_1"),
            pressure("maximum_pressure", "Highest gauge pressure allowed.", "p_2"),
            pressure("precharge_pressure", "Gauge pressure of the gas without oil.", "p_0"),
            positive(
                "oil_expansion",
                "Volume expansion coefficient of the oil.",
                "1/K",
                "β",
                required=False,
                default=0.0007,
                default_reason="hydraulic oil, the value HAWE gives",
            ),
            Param(
                "pipe_expansion",
                "Linear expansion coefficient of the pipe.",
                unit="1/K",
                symbol="α",
                required=False,
                default=0.000012,
                default_reason="steel",
                hard_min=0.0,
            ),
            Param(
                "polytropic_exponent",
                "Exponent of the gas: 1 for slow warming, 1.4 for a fast change.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="warming takes minutes to hours",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive(
                "bulk_modulus",
                "Bulk modulus of the oil in the line, to see the pressure without an accumulator.",
                "MPa",
                "K",
                required=False,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("accumulator_volume", "Gas volume the accumulator must have.", "L", "V_0"),
            Output("extra_volume", "Oil it has to take up.", "L", "ΔV"),
            Output("pressure_without", "Gauge pressure in the line without an accumulator.", "bar", "p_x"),
            Output("usable_share", "Oil taken up over the gas volume.", "1", "x_V", intermediate=True),
        ),
        formulas=(
            "ΔV = V·(β − 3·α)·(T_2 − T_1)",
            "x_V = [(p_0 + p_atm)/(p_1 + p_atm)]^(1/n) − [(p_0 + p_atm)/(p_2 + p_atm)]^(1/n)",
            "V_0 = ΔV/x_V",
            "p_x = p_1 + K·(β − 3·α)·(T_2 − T_1)",
        ),
        assumptions=(
            ("The gas keeps its temperature; only the oil and the pipe get warmer."),
            ("The pipe can grow freely; its stretching by the pressure is left out."),
        ),
        limitations=(
            (
                "If the accumulator warms up with the line, its own gas pressure rises too: take the precharge at "
                "the hot temperature."
            ),
            ("A small relief valve does the same job where losing a little oil does not matter."),
        ),
        sources=(IMD_EXPANSION,),
        related=(
            "mechanical/F-6102",
            "mechanical/F-6004",
            "mechanical/F-1201",
            "mechanical/F-1203",
        ),
        formula=_formula,
    )
)
