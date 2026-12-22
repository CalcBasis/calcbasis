"""mechanical/F-2016 — two pumps for fast approach and slow pressing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import MECHANICS, NPTEL, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-2016"

NPTEL_DOUBLE = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lecture 24",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="1.6 Double-pump hydraulic system",
    url=NPTEL + "Module%203/Lecture%2024.pdf",
    note="Read for the circuit: a large pump at low pressure for the approach, a small one for the work, and an "
    "unloading valve that sends the large flow to the tank.",
)


def _formula(v, ctx):
    fast, slow = v["fast_flow"], v["press_flow"]
    p_fast, p_press, p_switch = v["fast_pressure"], v["press_pressure"], v["unloading_pressure"]
    if slow >= fast or p_fast >= p_press:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the approach needs more flow and less pressure than the pressing. No result is returned.",
            hint="Check that the values of the two phases were not swapped; otherwise one pump is enough.",
        )
    eta = v["pump_efficiency"]
    big = fast - slow
    power = lambda p, q: p * q / 600.0 / eta  # noqa: E731
    out = {
        "large_pump_flow": big,
        "small_pump_flow": slow,
        "fast_power": power(p_fast, fast),
        "press_power": power(p_press, slow) + power(v["idle_pressure"], big),
        "single_pump_power": power(p_press, fast),
    }
    peak = max(out["fast_power"], out["press_power"])
    if p_switch is not None:
        if not p_fast < p_switch < p_press:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the unloading pressure must lie between the two working pressures.",
                hint="It has to be above the pressure of the approach, or the large pump unloads too early.",
            )
        out["switch_power"] = power(p_switch, fast)
        peak = max(peak, out["switch_power"])
    out["motor_power"] = peak
    out["power_saving"] = 1.0 - peak / out["single_pump_power"]
    out["single_pump_waste"] = p_press * big / 600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="High-low double pump: flows, motor power and saving against one pump",
        version="1.0.0",
        summary=(
            "Splits the flow of a press or clamp with fast approach and slow pressing between a large low-pressure pump "
            "and a small high-pressure pump, and compares the motor power with that of one fixed pump that covers both."
        ),
        keywords=(
            "double pump",
            "high-low circuit",
            "hi-lo pump",
            "unloading valve",
            "press hydraulics",
            "rapid approach",
            "energy saving",
            "双泵供油",
            "高低压双泵",
            "双联泵",
            "卸荷阀",
            "双泵回路",
        ),
        inputs=(
            positive("fast_flow", "Flow for the fast approach, from both pumps.", "L/min", "Q_f"),
            pressure("fast_pressure", "Pressure during the approach.", "p_f"),
            positive("press_flow", "Flow for the slow pressing, from the small pump.", "L/min", "Q_s"),
            pressure("press_pressure", "Pressure at the end of the pressing.", "p_s"),
            pressure("unloading_pressure", "Pressure at which the large pump is unloaded.", "p_u", required=False),
            pressure(
                "idle_pressure",
                "Pressure of the large pump while it is unloaded.",
                "p_i",
                required=False,
                default=0.0,
                default_reason="loss of the unloading path left out",
            ),
            efficiency(
                "pump_efficiency",
                "Total efficiency of the pumps.",
                "η_t",
                required=False,
                default=1.0,
                default_reason="loss of the pumps left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("large_pump_flow", "Flow of the low-pressure pump.", "L/min", "Q_1"),
            Output("small_pump_flow", "Flow of the high-pressure pump.", "L/min", "Q_2"),
            Output("motor_power", "Largest shaft power of the two pumps together.", "kW", "P_M"),
            Output("single_pump_power", "Shaft power of one fixed pump for both phases.", "kW", "P_1p"),
            Output("power_saving", "Power saved by the two pumps, as a share.", "1", "x_P"),
            Output("fast_power", "Shaft power during the approach.", "kW", "P_f"),
            Output("press_power", "Shaft power during the pressing.", "kW", "P_s"),
            Output("switch_power", "Shaft power just before the large pump is unloaded.", "kW", "P_u"),
            Output("single_pump_waste", "Heat one fixed pump would make at its relief valve.", "kW", "P_w"),
        ),
        formulas=(
            "Q_1 = Q_f − Q_s, Q_2 = Q_s",
            "P_f = p_f·Q_f/η_t",
            "P_s = (p_s·Q_s + p_i·Q_1)/η_t",
            "P_u = p_u·Q_f/η_t",
            "P_M = max(P_f, P_s, P_u)",
            "P_1p = p_s·Q_f/η_t, x_P = 1 − P_M/P_1p",
            "P_w = p_s·(Q_f − Q_s)",
        ),
        assumptions=("Both pumps sit on one motor and have fixed displacement.",),
        limitations=(
            "Just before the switch both pumps work at the unloading pressure; that point often decides the motor.",
            "A pressure-compensated pump or an accumulator can do the same job.",
        ),
        sources=(NPTEL_DOUBLE, MECHANICS),
        related=("mechanical/F-2005", "mechanical/F-8003", "mechanical/F-8004", "mechanical/F-1003"),
        formula=_formula,
    )
)
