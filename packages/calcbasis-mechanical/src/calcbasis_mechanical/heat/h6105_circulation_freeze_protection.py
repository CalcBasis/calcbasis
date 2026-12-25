"""mechanical/H-6105 — circulation or running water against freezing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, fraction, own, positive, scope_error, temperature
from ._ground import AHTT_ICE, HEAT_WATER, LATENT_WATER

CALC_ID = "mechanical/H-6105"


FLOWING = own(
    "Water that cools along a pipe and at rest",
    "Derived from the balance of energy of the water, moving and standing still, down to and at 0 °C.",
)
WATER_DENSITY = 1000.0


def _formula(v, ctx):
    inner, bare, air = v["bore"] / 1000.0, v["pipe_diameter"] / 1000.0, v["ambient_temperature"]
    if inner >= bare:
        raise scope_error(CALC_ID, "the bore is not smaller than the pipe.", "Check the diameters.")
    if air >= 0.0:
        raise scope_error(CALC_ID, "the air is not below 0 °C.", "Nothing can freeze.")
    start, end = v["inlet_temperature"], v["end_temperature"]
    if end >= start:
        raise scope_error(CALC_ID, "the water would have to get warmer on its way.", "Take a lower end_temperature.")
    outer = bare + 2.0 * v["insulation_thickness"] / 1000.0
    resistance = 1.0 / (math.pi * outer * v["coefficient"])
    if outer > bare:
        if v["insulation_conductivity"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: insulation needs insulation_conductivity.", hint="Give it.")
        resistance += math.log(outer / bare) / (2.0 * math.pi * v["insulation_conductivity"])
    loss = 1.0 / resistance
    section = math.pi / 4.0 * inner**2
    flow = loss * v["length"] / (HEAT_WATER * math.log((start - air) / (end - air)))
    water = WATER_DENSITY * section
    out = {
        "needed_flow": flow * 3600.0,
        "heat_loss": flow * HEAT_WATER * (start - end) / 1000.0,
        "velocity": flow / water,
        "loss_per_kelvin": loss,
        "time_to_zero": water * HEAT_WATER / loss * math.log((end - air) / -air) / 3600.0,
        "time_to_ice": v["ice_share"] * water * LATENT_WATER * 1000.0 / (loss * -air) / 3600.0,
    }
    if v["flow"] is not None:
        carried = v["flow"] / 3600.0 * HEAT_WATER
        reached = air + (start - air) * math.exp(-loss * v["length"] / carried)
        out["actual_end"] = reached
        out["actual_heat"] = carried * (start - reached) / 1000.0
        out["safe_length"] = carried / loss * math.log((start - air) / -air)
        if reached < 0.0:
            ctx.warn("freezes", "With this flow the water reaches 0 °C before the end of the pipe.")
    if out["velocity"] > 3.0:
        ctx.warn("fast", "The flow is above 3 m/s: insulate better, start warmer or heat on the way.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circulating water against freezing of a pipe: flow, heat and time without flow",
        version="1.0.0",
        summary=(
            "Flow that keeps water in a cold pipe or loop above a chosen temperature at its end, the heat that "
            "has to be put back, and the time the water can stand still before it reaches 0 °C and before ice "
            "blocks part of the pipe."
        ),
        keywords=(
            "recirculating water main freeze protection",
            "minimum flow to prevent freezing",
            "water circulation loop heat",
            "running water to prevent pipe freezing",
            "bleeding water line winter",
            "time to freeze when flow stops",
            "循环水防冻",
            "管道防冻最小流量",
            "长流水防冻",
            "回水加热防冻",
            "停水冻结时间",
            "给水环路循环量",
        ),
        inputs=(
            positive("length", "Length of pipe that the water passes, out and back for a loop.", "m", "L"),
            positive("bore", "Inner diameter of the pipe.", "mm", "d_i"),
            positive("pipe_diameter", "Outer diameter of the pipe under its insulation.", "mm", "d"),
            Param(
                "insulation_thickness",
                "Thickness of the insulation.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare pipe",
            ),
            positive(
                "insulation_conductivity", "Thermal conductivity of the insulation.", "W/(m*K)", "k_i", required=False
            ),
            coefficient(
                "coefficient",
                "Surface coefficient of convection and radiation outside.",
                "h",
                default=25.0,
                default_reason="wind in winter",
            ),
            temperature("ambient_temperature", "Temperature of the air around the pipe.", "t_a"),
            Param(
                "inlet_temperature",
                "Temperature of the water where it enters.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "end_temperature",
                "Lowest temperature wanted at the end.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=2.0,
                default_reason="leaves some time before ice forms",
            ),
            positive("flow", "Mass flow of a pump to be checked.", "kg/h", "m", required=False),
            fraction(
                "ice_share",
                "Share of the water that may freeze while it stands.",
                "x_i",
                default=0.2,
                default_reason="the pipe is not yet blocked",
            ),
        ),
        outputs=(
            Output("needed_flow", "Flow that keeps the wanted temperature at the end.", "kg/h", "m_n"),
            Output("heat_loss", "Heat lost on the way at this flow, to be put back into a loop.", "kW", "Q"),
            Output("velocity", "Velocity of the water at this flow.", "m/s", "w"),
            Output("loss_per_kelvin", "Heat loss per length and kelvin.", "W/(m*K)", "U_l"),
            Output("time_to_zero", "Time without flow until the water at the end has 0 °C.", "h", "τ_0"),
            Output("time_to_ice", "Further time until the share is frozen.", "h", "τ_i"),
            Output("actual_end", "Temperature at the end with the flow to be checked.", "degC", "t_e"),
            Output("actual_heat", "Heat lost with the flow to be checked.", "kW", "Q_e"),
            Output("safe_length", "Length at which the water would reach 0 °C with that flow.", "m", "L_0"),
        ),
        formulas=(
            "U_l = 1/{ln[(d + 2·s)/d]/(2·π·k_i) + 1/[π·(d + 2·s)·h]}",
            "m_n = U_l·L/{c·ln[(t_1 − t_a)/(t_2 − t_a)]}, Q = m_n·c·(t_1 − t_2), c = 4220 J/(kg·K)",
            "w = 4·m_n/(π·d_i²·1000 kg/m³)",
            "τ_0 = M·c/U_l·ln[(t_2 − t_a)/(0 °C − t_a)], M = 1000 kg/m³·π·d_i²/4",
            "τ_i = x_i·M·333.3 kJ/kg/[U_l·(0 °C − t_a)]",
            "t_e = t_a + (t_1 − t_a)·exp[−U_l·L/(m·c)], Q_e = m·c·(t_1 − t_e)",
            "L_0 = m·c/U_l·ln[(t_1 − t_a)/(0 °C − t_a)]",
        ),
        assumptions=(
            (
                "Steady flow with the wall of the pipe at the temperature of the water; the heat stored in wall and "
                "insulation is left out, on the safe side for the times."
            ),
            "The water stands still as a whole after the flow stops and keeps the end temperature of the design.",
            "The heat of friction and of the pump is left out, on the safe side.",
        ),
        limitations=(
            (
                "If the temperature at the end with the checked flow is below 0 °C, ice forms on the way: the number "
                "then only shows that the flow is too small."
            ),
            "Valves, fittings, supports and dead ends lose more heat and freeze first. Add length for them.",
            "Still water can cool a few degrees below 0 °C and then freeze at once across the pipe.",
            "For a line that runs to waste the heat need not be put back, but the water is lost.",
            (
                "For a buried pipe use the temperature of the ground at its depth and the loss of mechanical/P-812 to "
                "choose the coefficient."
            ),
        ),
        sources=(
            FLOWING,
            AHTT_ICE,
        ),
        related=(
            "mechanical/P-808",
            "mechanical/P-809",
            "mechanical/P-810",
            "mechanical/H-6106",
            "mechanical/H-6102",
        ),
        formula=_formula,
    )
)
