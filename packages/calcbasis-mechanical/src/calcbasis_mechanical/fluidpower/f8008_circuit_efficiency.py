"""mechanical/F-8008 — overall efficiency of a hydraulic circuit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import efficiency
from ._oil import positive

CALC_ID = "mechanical/F-8008"

CHAIN = Source(
    title="CalcBasis derivation: power balance along a hydraulic circuit",
    license_status="own_derivation",
    note="Pressure lost on the way and flow led back to the tank multiply with the efficiencies of the machines.",
)


def _formula(v, ctx):
    pump_p, load_p, pump_q, load_q = (v[k] for k in ("pump_pressure", "load_pressure", "pump_flow", "load_flow"))
    if load_p > pump_p or load_q > pump_q:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: pressure and flow at the load cannot be above those of the pump. No result is returned.",
            hint="Check that pump and load values were not swapped.",
        )
    pressure_share, flow_share = load_p / pump_p, load_q / pump_q
    circuit = pressure_share * flow_share
    machines = v["pump_efficiency"] * v["actuator_efficiency"] * v["motor_efficiency"]
    hydraulic = pump_p * pump_q / 600.0
    shaft = hydraulic / v["pump_efficiency"]
    useful = hydraulic * circuit * v["actuator_efficiency"]
    supply = shaft / v["motor_efficiency"]
    return {
        "overall_efficiency": circuit * machines,
        "circuit_efficiency": circuit,
        "useful_power": useful,
        "input_power": supply,
        "pump_loss": shaft - hydraulic,
        "pressure_loss_power": (pump_p - load_p) * load_q / 600.0,
        "flow_loss_power": pump_p * (pump_q - load_q) / 600.0,
        "actuator_loss": hydraulic * circuit - useful,
        "heat_into_oil": shaft - useful,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Overall efficiency of a hydraulic circuit and where the power goes",
        version="1.0.0",
        summary=(
            "Efficiency of a hydraulic circuit from the drive motor to the load, split into the losses of pump, "
            "valves and lines, relief flow and cylinder or motor, with the heat that ends up in the oil."
        ),
        keywords=(
            "circuit efficiency",
            "hydraulic system efficiency",
            "throttling loss",
            "relief valve loss",
            "power balance hydraulic",
            "power losses of valves and pump",
            "回路效率",
            "液压系统总效率",
            "节流损失",
            "溢流损失",
            "功率分配",
        ),
        inputs=(
            positive("pump_pressure", "Pressure at the pump.", "bar", "p_P"),
            positive("pump_flow", "Flow of the pump.", "L/min", "Q_P"),
            Param(
                "load_pressure",
                "Pressure difference the cylinder or motor needs for the load.",
                unit="bar",
                symbol="p_L",
                hard_min=0.0,
            ),
            Param("load_flow", "Flow that reaches the cylinder or motor.", unit="L/min", symbol="Q_L", hard_min=0.0),
            efficiency(
                "pump_efficiency",
                "Overall efficiency of the pump.",
                "η_P",
                required=False,
                default=0.85,
                default_reason="usual for a piston or good gear pump",
            ),
            efficiency(
                "actuator_efficiency",
                "Overall efficiency of the cylinder or motor.",
                "η_A",
                required=False,
                default=0.9,
                default_reason="usual for a cylinder or piston motor",
            ),
            efficiency(
                "motor_efficiency",
                "Efficiency of the electric motor; 1 to stop at the pump shaft.",
                "η_E",
                required=False,
                default=1.0,
                default_reason="counted from the pump shaft",
            ),
        ),
        outputs=(
            Output("overall_efficiency", "Useful power over the power put in.", "1", "η"),
            Output(
                "circuit_efficiency", "Share of the hydraulic power that reaches the cylinder or motor.", "1", "η_C"
            ),
            Output("useful_power", "Power at the load.", "kW", "P_L"),
            Output("input_power", "Power put in.", "kW", "P_1"),
            Output("pump_loss", "Loss of the pump.", "kW", "P_VP"),
            Output("pressure_loss_power", "Loss in valves and lines on the way to the load.", "kW", "P_Vp"),
            Output("flow_loss_power", "Loss of the flow that goes back to the tank.", "kW", "P_VQ"),
            Output("actuator_loss", "Loss of the cylinder or motor.", "kW", "P_VA"),
            Output("heat_into_oil", "All losses behind the pump shaft.", "kW", "P_H"),
        ),
        formulas=(
            "η_C = p_L·Q_L/(p_P·Q_P), η = η_E·η_P·η_C·η_A",
            "P_1 = p_P·Q_P/(η_P·η_E), P_L = η·P_1",
            "P_VP = p_P·Q_P·(1/η_P − 1)",
            "P_Vp = (p_P − p_L)·Q_L",
            "P_VQ = p_P·(Q_P − Q_L)",
            "P_VA = p_L·Q_L·(1 − η_A)",
            "P_H = P_VP + P_Vp + P_VQ + P_VA",
        ),
        assumptions=(
            ("Steady state at one working point."),
            ("The unused flow returns over the relief valve at full pump pressure."),
        ),
        limitations=(
            ("Work out each phase of a cycle by itself and weight the powers with the times, see mechanical/F-8003."),
            ("A part of the pump and motor loss leaves through their housings and does not heat the tank."),
        ),
        sources=(CHAIN,),
        related=(
            "mechanical/F-7101",
            "mechanical/F-8003",
            "mechanical/F-2002",
            "mechanical/F-2013",
        ),
        formula=_formula,
    )
)
