"""mechanical/F-7101 — heat set free in a hydraulic system and its efficiency."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, efficiency, pressure
from ._heat import ESPOSITO_COOLER
from ._oil import positive

CALC_ID = "mechanical/F-7101"


def _share(name: str, description: str, symbol: str, reason: str) -> Param:
    return Param(
        name,
        description + " Between 0 and 1, or in percent with the unit %.",
        symbol=symbol,
        required=False,
        default=0.0,
        default_reason=reason,
        hard_min=0.0,
        hard_max=1.0,
    )


def _formula(v, ctx):
    hydraulic = v["pressure"] * v["flow"] / 600.0
    shaft = hydraulic / v["pump_efficiency"]
    relief = hydraulic * v["relief_share"]
    passed = hydraulic - relief
    line = passed * v["line_loss_share"]
    actuator = (passed - line) * (1.0 - v["actuator_efficiency"])
    pump = shaft - hydraulic
    heat = pump + relief + line + actuator
    if heat > 0.5 * shaft:
        ctx.warn(
            "mostly_heat",
            f"{100.0 * heat / shaft:.0f} % of the drive power turns into heat. A pump with pressure or flow control, or "
            "unloading it while nothing moves, saves more than a larger cooler.",
        )
    return {
        "heat": heat,
        "useful_power": shaft - heat,
        "system_efficiency": 1.0 - heat / shaft,
        "input_power": shaft,
        "pump_loss": pump,
        "relief_loss": relief,
        "line_loss": line,
        "actuator_loss": actuator,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat generated in a hydraulic system",
        version="1.0.1",
        summary=(
            "Average heat of a hydraulic system: losses of the pump, oil that runs over the relief valve, pressure "
            "losses in valves and lines, and losses of the actuators. It is the heat that the tank and the cooler "
            "have to take away, and it gives the efficiency of the whole system."
        ),
        keywords=(
            "heat generation",
            "heat load",
            "power loss",
            "cooler rating",
            "heat exchanger rating",
            "relief valve loss",
            "system efficiency",
            "power pack",
            "液压系统发热",
            "发热功率",
            "功率损失",
            "溢流损失",
            "系统效率",
            "液压站",
        ),
        inputs=(
            pressure("pressure", "Average pressure at the pump outlet.", "p", hard_min_exclusive=True),
            positive("flow", "Average flow of the pump.", "L/min", "Q"),
            efficiency("pump_efficiency", "Overall efficiency of the pump.", "η_p"),
            _share(
                "relief_share",
                "Share of the oil, or of the time, in which the flow goes over the relief valve.",
                "x_r",
                "no oil over the relief valve",
            ),
            _share(
                "line_loss_share",
                "Pressure lost in valves, filters and lines over the pressure at the pump.",
                "x_l",
                "losses of valves and lines left out",
            ),
            efficiency(
                "actuator_efficiency",
                "Efficiency of the cylinders or motors.",
                "η_a",
                required=False,
                default=1.0,
                default_reason="losses of the actuators left out",
            ),
        ),
        outputs=(
            Output("heat", "Heat set free in the system.", "kW", "P_h"),
            Output("useful_power", "Power that reaches the load.", "kW", "P_u"),
            Output("system_efficiency", "Useful power over drive power.", "1", "η_s"),
            Output("input_power", "Power at the pump shaft.", "kW", "P_in"),
            Output("pump_loss", "Loss of the pump.", "kW", "P_p"),
            Output("relief_loss", "Loss over the relief valve.", "kW", "P_r"),
            Output("line_loss", "Loss in valves and lines.", "kW", "P_l"),
            Output("actuator_loss", "Loss of the actuators.", "kW", "P_a"),
        ),
        formulas=(
            "P_in = p·Q/η_p, P_p = P_in − p·Q",
            "P_r = x_r·p·Q",
            "P_l = x_l·(1 − x_r)·p·Q",
            "P_a = (1 − η_a)·(p·Q − P_r − P_l)",
            "P_h = P_p + P_r + P_l + P_a",
            "P_u = P_in − P_h, η_s = P_u/P_in",
        ),
        assumptions=("All losses end up in the oil. The values are averages over the working cycle.",),
        limitations=(
            "Energy given back by a load that is lowered turns into heat as well and has to be added.",
            "Losses of the electric motor stay outside the oil and are not included.",
        ),
        sources=(ESPOSITO_COOLER, MECHANICS),
        related=("mechanical/F-7105", "mechanical/F-7103", "mechanical/F-1003"),
        formula=_formula,
    )
)
