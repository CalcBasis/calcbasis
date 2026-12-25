"""mechanical/Q-5101 — speed run-down after a pump trip and flywheel for it."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SWING

CALC_ID = "mechanical/Q-5101"


def _formula(v, ctx):
    omega = v["speed"] * math.pi / 30.0
    torque = 1000.0 * v["shaft_power"] / omega
    constant = v["inertia"] * omega / torque
    out = {"time_constant": constant, "torque": torque, "kinetic_energy": 0.5 * v["inertia"] * omega**2 / 1000.0}
    if (v["pipe_length"] is None) != (v["wave_speed"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: pipe_length and wave_speed go together.",
            hint="The wave speed follows from mechanical/P-501.",
        )
    wanted = v["wanted_speed_ratio"]
    if v["pipe_length"] is None:
        if wanted is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the inertia for a wanted speed needs pipe_length and wave_speed.",
                hint="They fix the time until the wave returns.",
            )
        return out
    back = 2.0 * v["pipe_length"] / v["wave_speed"]
    left = 1.0 / (1.0 + back / constant)
    out.update(reflection_time=back, speed_ratio=left)
    if left < 0.5:
        ctx.warn(
            "surge_analysis_needed",
            "The pump loses more than half its speed before the wave returns, so the flow stops almost at once: "
            "analyse the water hammer.",
        )
    if wanted is not None:
        needed = back * torque / (omega * (1.0 / wanted - 1.0))
        out.update(needed_inertia=needed, flywheel_inertia=max(0.0, needed - v["inertia"]))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed run-down after a pump trip and flywheel for it",
        version="1.0.0",
        summary="How fast a pump slows down when the power fails, its speed when the pressure wave returns from the end of the pipe, and the inertia of a flywheel that keeps a wanted speed until then.",
        keywords=(
            "pump trip",
            "run-down time",
            "flywheel water hammer",
            "pump inertia",
            "power failure pump",
            "停泵水锤",
            "惰转时间",
            "飞轮",
            "转动惯量",
            "断电停泵",
        ),
        inputs=(
            Param("speed", "Speed before the trip.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shaft_power",
                "Power at the shaft before the trip.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Inertia of pump, liquid in the impeller, coupling and motor together (m·r², not GD²).",
                unit="kg*m**2",
                symbol="J",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_length",
                "Length of the pipe to the point where the wave is reflected.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wave_speed",
                "Speed of the pressure wave.",
                unit="m/s",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_speed_ratio",
                "Share of the speed that shall be left when the wave returns.",
                symbol="r_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999,
            ),
        ),
        outputs=(
            Output("time_constant", "Time in which the speed falls to one half.", "s", "t_c"),
            Output("torque", "Torque before the trip.", "N*m", "M"),
            Output("kinetic_energy", "Energy stored in the rotor.", "kJ", "E"),
            Output("reflection_time", "Time until the wave returns.", "s", "T_r"),
            Output("speed_ratio", "Share of the speed left at that time.", "1", "r_N"),
            Output("needed_inertia", "Inertia for the wanted share.", "kg*m**2", "J_n"),
            Output("flywheel_inertia", "Inertia to add.", "kg*m**2", "J_f"),
        ),
        formulas=(
            "M = P/ω, J·dω/dt = −M·(ω/ω_0)²",
            "ω/ω_0 = 1/(1 + t/t_c), t_c = J·ω/M",
            "T_r = 2·L/a, r_N = 1/(1 + T_r/t_c)",
            "J_n = T_r·M/[ω·(1/r_w − 1)], J_f = J_n − J",
            "E = J·ω²/2",
        ),
        assumptions=(
            "The torque of the liquid falls with the square of the speed.",
            "Friction of bearings and motor is left out.",
        ),
        limitations=(
            "With static head the flow stops while the pump still turns, so this is only a first look and no surge analysis.",
            "A flywheel makes the start longer and heavier for the motor.",
        ),
        sources=(SWING,),
        related=(
            "mechanical/P-501",
            "mechanical/P-502",
            "mechanical/P-503",
            "mechanical/M-7303",
        ),
        formula=_formula,
    )
)
