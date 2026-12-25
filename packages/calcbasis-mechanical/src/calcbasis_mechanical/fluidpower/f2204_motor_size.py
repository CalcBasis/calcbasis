"""mechanical/F-2204 — displacement and flow of a hydraulic motor for a load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import CFI_FORMULAS, efficiency, pressure
from ._hydrostatic import ESPOSITO_DRIVES
from ._oil import positive

CALC_ID = "mechanical/F-2204"


def _formula(v, ctx):
    ratio = v["gear_ratio"]
    torque = v["load_torque"] / (ratio * v["gear_efficiency"])
    speed = v["load_speed"] * ratio
    dp, eta_v, eta_hm = v["pressure_difference"], v["volumetric_efficiency"], v["hydromechanical_efficiency"]
    need = 20.0 * math.pi * torque / (dp * eta_hm)
    used = need
    out = {"required_displacement": need, "motor_torque": torque, "motor_speed": speed}
    if v["chosen_displacement"] is not None:
        used = v["chosen_displacement"]
        working = 20.0 * math.pi * torque / (used * eta_hm)
        out["working_pressure"] = working
        if used < need * (1.0 - 1e-9):
            ctx.warn(
                "motor_too_small",
                f"The chosen motor needs {working:.4g} bar for the load, more than the {dp:.4g} bar available.",
            )
    out["flow"] = used * speed / (1000.0 * eta_v)
    out["output_power"] = torque * speed * math.pi / 30000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic motor size for a load torque and speed",
        version="1.0.1",
        summary=(
            "Displacement V_g = 2π·T/(Δp·η_hm) a hydraulic motor needs for a load torque at the pressure available, "
            "with or without a gearbox, and the flow for the wanted speed. With the displacement of a catalogue "
            "motor it returns the pressure the load really needs."
        ),
        keywords=(
            "hydraulic motor sizing",
            "motor selection",
            "motor displacement",
            "load torque",
            "winch",
            "conveyor drive",
            "gearbox",
            "required flow",
            "液压马达选型",
            "马达排量",
            "负载扭矩",
            "卷扬",
            "减速机",
        ),
        inputs=(
            positive("load_torque", "Torque the load needs, behind the gearbox when there is one.", "N*m", "T_L"),
            positive("load_speed", "Speed of the load.", "rpm", "n_L"),
            pressure(
                "pressure_difference",
                "Pressure difference available across the motor, without the back pressure of the return.",
                "Δp",
                hard_min_exclusive=True,
            ),
            efficiency("hydromechanical_efficiency", "Hydromechanical efficiency of the motor, data sheet.", "η_hm"),
            efficiency("volumetric_efficiency", "Volumetric efficiency of the motor, data sheet.", "η_v"),
            positive(
                "gear_ratio",
                "Turns of the motor for one turn of the load.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="motor directly on the load",
            ),
            efficiency(
                "gear_efficiency",
                "Efficiency of the gearbox.",
                "η_g",
                required=False,
                default=1.0,
                default_reason="no gearbox",
            ),
            positive(
                "chosen_displacement",
                "Displacement of the motor taken from a catalogue, per revolution.",
                "cm**3/rev",
                "V_c",
                required=False,
            ),
        ),
        outputs=(
            Output("required_displacement", "Smallest displacement that turns the load.", "cm**3/rev", "V_g"),
            Output("working_pressure", "Pressure difference the load needs with the chosen motor.", "bar", "Δp_c"),
            Output("flow", "Flow into the motor, with the chosen motor when one is given.", "L/min", "Q"),
            Output("output_power", "Power at the motor shaft.", "kW", "P_out"),
            Output("motor_torque", "Torque at the motor shaft.", "N*m", "T"),
            Output("motor_speed", "Speed of the motor.", "rpm", "n"),
        ),
        formulas=(
            "T = T_L/(i·η_g), n = i·n_L",
            "V_g = 2π·T/(Δp·η_hm)",
            "Δp_c = 2π·T/(V_c·η_hm)",
            "Q = V_g·n/η_v, with V_c in place of V_g when a motor is chosen",
            "P_out = 2π·n·T",
        ),
        assumptions=("Steady running: the torque to speed the load up is part of the load torque.",),
        limitations=(
            "The starting torque of a motor is lower than its running torque; check it against the data sheet when the "
            "motor starts under load.",
            "Speed limits, shaft loads and life of the motor are not checked.",
        ),
        sources=(ESPOSITO_DRIVES, CFI_FORMULAS),
        related=("mechanical/F-2202", "mechanical/F-2201", "mechanical/F-2301"),
        formula=_formula,
    )
)
