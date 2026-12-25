"""mechanical/Q-1103 — pump efficiency by the thermodynamic method."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p123_steam_properties import region1, saturation_pressure
from ._common import BALANCE, KELVIN, STEAM_TABLES, G, bisect, scope_error

CALC_ID = "mechanical/Q-1103"


def _formula(v, ctx):
    p1, p2 = v["inlet_pressure"], v["outlet_pressure"]
    start = v["inlet_temperature"] + KELVIN
    end = start + v["temperature_rise"]
    if p2 <= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure must be above the inlet pressure.",
            hint="Give absolute pressures.",
        )
    if end < KELVIN + 0.01:
        raise scope_error(CALC_ID, "the outlet would be below the freezing point.", "Check the temperatures.")
    if p1 / 1000.0 < saturation_pressure(start) or p2 / 1000.0 < saturation_pressure(end):
        raise scope_error(CALC_ID, "the water would boil at this pressure.", "Give absolute pressures.")
    a, b = region1(start, p1 / 1000.0), region1(end, p2 / 1000.0)
    outer = ((v["outlet_velocity"] ** 2 - v["inlet_velocity"] ** 2) / 2.0 + G * v["height_difference"]) / 1000.0
    useful = 0.5 * (a["v"] + b["v"]) * (p2 - p1) + outer  # kJ/kg
    taken = b["h"] - a["h"] + outer + v["heat_loss"]
    if useful <= 0.0 or taken <= 0.0 or useful > taken * 1.02:
        raise scope_error(
            CALC_ID,
            "these values give an efficiency above one or below zero.",
            "The temperature rise must be exact to a few thousandths of a kelvin.",
        )
    efficiency = useful / taken
    if efficiency > 1.0:
        ctx.warn(
            "above_one",
            "The efficiency is a little above one, so the error of the temperature rise is larger than the losses.",
        )

    def excess(rise):
        return region1(start + rise, p2 / 1000.0)["h"] - a["h"] + outer - useful

    out = {
        "efficiency": efficiency,
        "hydraulic_energy": useful,
        "mechanical_energy": taken,
        "head": 1000.0 * useful / G,
        "rise_without_loss": bisect(excess, -5.0 if start > KELVIN + 5.1 else KELVIN - start + 0.01, 50.0),
    }
    if v["temperature_uncertainty"] is not None:
        out["efficiency_uncertainty"] = efficiency * b["cp"] * v["temperature_uncertainty"] / taken
        if out["efficiency_uncertainty"] > 0.03:
            ctx.warn(
                "uncertain",
                "The efficiency is uncertain by more than 3 points: use better thermometers or another method.",
            )
    if v["shaft_power"] is not None:
        out["flow"] = 3600.0 * v["shaft_power"] * v["mechanical_efficiency"] * a["v"] / taken
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump efficiency by the thermodynamic method",
        version="1.0.0",
        summary="Hydraulic efficiency of a water pump from the pressures and the small rise of the temperature between inlet and outlet, without a flow meter, with the effect of the uncertainty of the temperature and the flow from the measured power.",
        keywords=(
            "thermodynamic method",
            "pump efficiency temperature rise",
            "efficiency test without flow meter",
            "热力法",
            "泵效率测试",
            "温差法",
            "进出口温差",
        ),
        inputs=(
            Param(
                "inlet_pressure",
                "Absolute pressure at the inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the outlet.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the water at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=200.0,
            ),
            Param(
                "temperature_rise",
                "Temperature at the outlet less that at the inlet.",
                unit="K",
                symbol="ΔT",
                hard_min=-5.0,
                hard_max=50.0,
            ),
            Param(
                "height_difference",
                "Height of the outlet gauge over the inlet gauge.",
                unit="m",
                symbol="Δz",
                required=False,
                default=0.0,
                default_reason="gauges at one height",
            ),
            Param(
                "inlet_velocity",
                "Velocity at the inlet.",
                unit="m/s",
                symbol="c_1",
                required=False,
                default=0.0,
                default_reason="equal pipes",
                hard_min=0.0,
            ),
            Param(
                "outlet_velocity",
                "Velocity at the outlet.",
                unit="m/s",
                symbol="c_2",
                required=False,
                default=0.0,
                default_reason="equal pipes",
                hard_min=0.0,
            ),
            Param(
                "heat_loss",
                "Heat that the casing gives to the room, per mass of water.",
                unit="kJ/kg",
                symbol="q_v",
                required=False,
                default=0.0,
                default_reason="insulated or large pump",
            ),
            Param(
                "temperature_uncertainty",
                "Uncertainty of the temperature rise.",
                unit="K",
                symbol="u_T",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shaft_power",
                "Measured shaft power, for the flow.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mechanical_efficiency",
                "Efficiency of bearings and seals.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="losses of bearings and seals neglected",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("efficiency", "Hydraulic efficiency.", "1", "η"),
            Output("hydraulic_energy", "Useful energy given to each kg.", "kJ/kg", "e_h"),
            Output("mechanical_energy", "Energy that each kg takes from the impeller.", "kJ/kg", "e_m"),
            Output("head", "Total head.", "m", "H"),
            Output("rise_without_loss", "Rise of the temperature in a pump without losses.", "K", "ΔT_s"),
            Output(
                "efficiency_uncertainty", "Uncertainty of the efficiency from that of the temperature rise.", "1", "u_η"
            ),
            Output("flow", "Flow from the measured power.", "m**3/h", "Q"),
        ),
        formulas=(
            "e_h = v_m·(p_2 − p_1) + (c_2² − c_1²)/2 + g·Δz",
            "e_m = h(p_2, t_1 + ΔT) − h(p_1, t_1) + (c_2² − c_1²)/2 + g·Δz + q_v",
            "η = e_h/e_m, H = e_h/g, Q = P·η_m·v_1/e_m",
            "u_η = η·c_p·u_T/e_m",
        ),
        assumptions=(
            "The state is steady: water, casing and pipes no longer change their temperature.",
            "The temperature is the mean over the section of the pipe.",
            "The volume between the two states is the mean of both ends.",
        ),
        limitations=(
            "Only for water without much gas or salt.",
            "Below a head of about 100 m the rise is so small that the errors of the thermometers rule the result.",
        ),
        sources=(
            BALANCE,
            STEAM_TABLES,
        ),
        related=(
            "mechanical/P-344",
            "mechanical/Q-1105",
            "mechanical/P-338",
            "mechanical/Q-2303",
        ),
        formula=_formula,
    )
)
