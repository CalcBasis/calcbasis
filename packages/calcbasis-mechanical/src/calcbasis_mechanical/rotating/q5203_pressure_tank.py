"""mechanical/Q-5203 — pressure tank of a water booster set."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AIR_CUSHION, CYCLES, one_of, scope_error

CALC_ID = "mechanical/Q-5203"


def _formula(v, ctx):
    low, high, pre = v["cut_in_pressure"], v["cut_out_pressure"], v["precharge_pressure"]
    if high <= low:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pump must stop at a higher pressure than it starts.", hint="Swap the two."
        )
    if pre > low:
        raise scope_error(
            CALC_ID,
            "the gas has a higher pressure than the water at the start, so the tank is empty before the pump starts.",
            "Set the gas a little below the cut-in pressure.",
        )
    if pre < 0.7 * low:
        ctx.warn("low_precharge", "The gas is far below the cut-in pressure, so much of the tank is never used.")
    air = v["atmospheric_pressure"]
    share = (pre + air) * (1.0 / (low + air) - 1.0 / (high + air))
    flow = 1000.0 * v["pump_flow"]
    if one_of(CALC_ID, v, ("starts_per_hour", "tank_volume")) == "starts_per_hour":
        water = flow / (4.0 * v["starts_per_hour"])
        volume = water / share
    else:
        volume = v["tank_volume"]
        water = share * volume
    return {
        "volume": volume,
        "drawdown": water,
        "drawdown_share": share,
        "starts": flow / (4.0 * water),
        "shortest_run": 120.0 * water / flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure tank of a water booster set",
        version="1.0.0",
        summary="Volume of a diaphragm or air cushion tank that keeps a booster pump below its allowed starts between two switching pressures, or the starts and the usable water of an existing tank.",
        keywords=(
            "pressure tank sizing",
            "hydropneumatic tank",
            "booster set",
            "drawdown volume",
            "cut-in cut-out pressure",
            "气压罐",
            "恒压供水",
            "稳压罐",
            "调节容积",
            "起停压力",
        ),
        inputs=(
            Param(
                "pump_flow",
                "Flow of the pump at the mean of the two pressures.",
                unit="m**3/h",
                symbol="Q_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cut_in_pressure",
                "Gauge pressure at which the pump starts.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cut_out_pressure",
                "Gauge pressure at which the pump stops.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "precharge_pressure",
                "Gauge pressure of the gas in the empty tank.",
                unit="kPa",
                symbol="p_0",
                hard_min=0.0,
            ),
            Param(
                "starts_per_hour",
                "Allowed starts per hour. Give this or the volume of an existing tank.",
                unit="1/hour",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tank_volume",
                "Total volume of an existing tank.",
                unit="litre",
                symbol="V_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Atmospheric pressure.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume", "Total volume of the tank.", "litre", "V_t"),
            Output("drawdown", "Water given between the two pressures.", "litre", "V_w"),
            Output("drawdown_share", "That water over the volume of the tank.", "1", "y"),
            Output("starts", "Most starts per hour, when the demand is half the flow of the pump.", "1/hour", "Z_m"),
            Output("shortest_run", "Running time of the pump at that demand.", "min", "t_2"),
        ),
        formulas=(
            "y = (p_0 + p_a)/(p_1 + p_a) − (p_0 + p_a)/(p_2 + p_a)",
            "V_w = Q_p/(4·Z), V_t = V_w/y",
            "existing tank: V_w = y·V_e, Z_m = Q_p/(4·V_w)",
            "t_2 = 60·V_w/(Q_p/2)",
        ),
        assumptions=(
            "The gas keeps its temperature.",
            "The flow of the pump is the same at both pressures.",
            "The pump stops as soon as the cut-out pressure is reached.",
        ),
        limitations=(
            "A tank without a diaphragm loses air to the water and needs refilling.",
            "A pump with speed control needs only a small tank against leaks; ask the maker.",
            "The wall of the tank is a matter for the rules on pressure vessels.",
        ),
        sources=(
            AIR_CUSHION,
            CYCLES,
        ),
        related=(
            "mechanical/Q-5001",
            "mechanical/S-7002",
            "mechanical/F-6107",
        ),
        formula=_formula,
    )
)
