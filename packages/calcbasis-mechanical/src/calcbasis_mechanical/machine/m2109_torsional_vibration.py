"""mechanical/M-2109 — torsional natural frequencies of two and three inertias on a shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._vibration import NEAR, OPERATING_SPEED, rpm

CALC_ID = "mechanical/M-2109"

MOTION = Source(
    title="Free torsional vibration of two and three inertias in a row",
    license_status="own_derivation",
    note="Equations of motion J_i·φ_i'' = −Σ k·(φ_i − φ_j) for a free chain. Besides the rigid rotation, two "
    "inertias have ω² = k_1·(J_1 + J_2)/(J_1·J_2); three have ω⁴ − p·ω² + q = 0 with p = k_1/J_1 + (k_1 + k_2)/J_2 + "
    "k_2/J_3 and q = k_1·k_2·(J_1 + J_2 + J_3)/(J_1·J_2·J_3).",
)


def _formula(v, ctx):
    j1, j2, j3 = v["inertia_1"], v["inertia_2"], v["inertia_3"]
    k1, k2 = v["stiffness_1"], v["stiffness_2"]
    if (j3 is None) != (k2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a third inertia needs both inertia_3 and stiffness_2.",
            hint="Leave both out for a system of two inertias.",
        )
    if j3 is None:
        squares = [k1 * (j1 + j2) / (j1 * j2)]
    else:
        p = k1 / j1 + (k1 + k2) / j2 + k2 / j3
        q = k1 * k2 * (j1 + j2 + j3) / (j1 * j2 * j3)
        high = 0.5 * p + math.sqrt(max(0.25 * p * p - q, 0.0))
        squares = [q / high, high]
    order = v["excitation_order"]
    omegas = [math.sqrt(x) for x in squares]
    speeds = [rpm(x) / order for x in omegas]
    out = {
        "first_natural_frequency": omegas[0] / (2.0 * math.pi),
        "first_resonance_speed": speeds[0],
        "amplitude_ratio_2": 1.0 - squares[0] * j1 / k1,
    }
    if j3 is None:
        out["node_position"] = j2 / (j1 + j2)
    else:
        out["second_natural_frequency"] = omegas[1] / (2.0 * math.pi)
        out["second_resonance_speed"] = speeds[1]
        out["amplitude_ratio_3"] = -(j1 + j2 * out["amplitude_ratio_2"]) / j3
    speed = v["operating_speed"]
    if speed is not None:
        nearest = min(speeds, key=lambda value: abs(speed / value - 1.0))
        out["speed_ratio"] = speed / nearest
        if abs(speed / nearest - 1.0) <= NEAR:
            ctx.warn(
                "near_resonance",
                f"The operating speed is within 20 % of the resonance at {nearest:.4g} rpm for excitation order "
                f"{order:g}.",
            )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(
        name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Torsional natural frequencies of a shaft with two or three inertias",
        version="1.0.0",
        summary=(
            "Torsional natural frequencies of a drive train reduced to two or three rotating inertias joined by "
            "elastic shafts or couplings, the speeds at which a given excitation order meets them, the mode shape "
            "and the node."
        ),
        keywords=(
            "torsional vibration",
            "torsional natural frequency",
            "torsional critical speed",
            "two-mass system",
            "three-mass system",
            "drive train",
            "elastic coupling",
            "excitation order",
            "扭振",
            "扭转振动",
            "扭振固有频率",
            "双质量系统",
            "联轴器扭转刚度",
            "扭转临界转速",
        ),
        inputs=(
            _positive("inertia_1", "Moment of inertia of the first rotor, for example the motor.", "kg*m**2", "J_1"),
            _positive("inertia_2", "Moment of inertia of the second rotor.", "kg*m**2", "J_2"),
            _positive(
                "stiffness_1",
                "Torsional stiffness between rotors 1 and 2; for a stepped shaft from mechanical/M-2103.",
                "N*m/rad",
                "k_1",
            ),
            _positive("inertia_3", "Moment of inertia of a third rotor (optional).", "kg*m**2", "J_3", False),
            _positive("stiffness_2", "Torsional stiffness between rotors 2 and 3.", "N*m/rad", "k_2", False),
            Param(
                "excitation_order",
                "Excitations per revolution: 1 for unbalance torque, the number of teeth, blades or firings.",
                symbol="h",
                default=1.0,
                default_reason="one excitation per revolution",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("first_natural_frequency", "First torsional natural frequency.", "Hz", "f_1"),
            Output("second_natural_frequency", "Second natural frequency (three inertias).", "Hz", "f_2"),
            Output("first_resonance_speed", "Speed at which order h meets f_1.", "rpm", "n_1"),
            Output("second_resonance_speed", "Speed at which order h meets f_2.", "rpm", "n_2"),
            Output("speed_ratio", "Operating speed over the nearest resonance speed.", "1", "n/n_r"),
            Output("amplitude_ratio_2", "Amplitude of rotor 2 over rotor 1 in the first mode.", "1", "φ_2/φ_1"),
            Output("amplitude_ratio_3", "Amplitude of rotor 3 over rotor 1 in the first mode.", "1", "φ_3/φ_1"),
            Output(
                "node_position",
                "Place of the node as a share of the flexibility between the rotors, from rotor 1 (two inertias).",
                "1",
                "x_n",
            ),
        ),
        formulas=(
            "ω² = k_1·(J_1 + J_2)/(J_1·J_2) (two inertias)",
            "ω⁴ − p·ω² + q = 0 (three inertias)",
            "p = k_1/J_1 + (k_1 + k_2)/J_2 + k_2/J_3",
            "q = k_1·k_2·(J_1 + J_2 + J_3)/(J_1·J_2·J_3)",
            "f = ω/(2π), n = 60·f/h",
            "φ_2/φ_1 = 1 − ω_1²·J_1/k_1",
            "x_n = J_2/(J_1 + J_2)",
        ),
        assumptions=(
            "The shafts have no mass and the rotors are rigid; both ends of the train are free to turn.",
            "Linear stiffness, no damping, no backlash.",
        ),
        limitations=(
            "With a gear between the rotors refer inertia and stiffness to one shaft with the speed ratio squared.",
            "Rubber couplings stiffen with load and frequency; use their dynamic stiffness.",
            "Amplitudes and stresses at resonance are not calculated.",
        ),
        sources=(MOTION,),
        related=("mechanical/M-2103", "mechanical/M-2005"),
        formula=_formula,
    )
)
