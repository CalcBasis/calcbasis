"""mechanical/M-7009 — vibratory torque in an elastic coupling between two inertias."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._coupling import inertia, omega
from ._drive import positive
from ._vibration import NEAR

CALC_ID = "mechanical/M-7009"

TWO_MASS = Source(
    title="Forced torsional vibration of two inertias with an elastic, damped coupling",
    license_status="own_derivation",
    note="J_1·φ_1'' = T_i·cos(h·ω·t) − T_C and J_2·φ_2'' = T_C, with a coupling whose damping work per cycle is ψ times "
    "its elastic energy at any frequency (complex stiffness C·(1 + i·ψ/(2π))). Checked against the solution of the linear "
    "system in complex numbers.",
)


def _formula(v, ctx):
    one, two, spring = v["drive_inertia"], v["load_inertia"], v["dynamic_stiffness"]
    order, turn = v["excitation_order"], omega(v["speed"])
    natural = math.sqrt(spring * (one + two) / (one * two))
    ratio = order * turn / natural
    chi = v["relative_damping"] / (2.0 * math.pi)
    gain = math.sqrt((1.0 + chi**2) / ((1.0 - ratio**2) ** 2 + chi**2))
    peak = math.sqrt(1.0 + chi**2) / chi
    share = (two if v["excited_side"] == "drive" else one) / (one + two)
    swing = v["exciting_torque"] * share * gain
    mean = v["mean_torque"]
    out = {
        "natural_frequency": natural / (2.0 * math.pi),
        "resonance_speed": natural * 30.0 / math.pi / order,
        "frequency_ratio": ratio,
        "amplification": gain,
        "resonance_amplification": peak,
        "vibratory_torque": swing,
        "resonance_torque": v["exciting_torque"] * share * peak,
        "maximum_torque": mean + swing,
        "damping_power": v["relative_damping"]
        * swing**2
        / (2.0 * spring * (1.0 + chi**2))
        * order
        * turn
        / (2.0 * math.pi),
    }
    if v["allowable_vibratory_torque"] is not None:
        out["utilization"] = swing / v["allowable_vibratory_torque"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("vibratory_torque_exceeded", "The vibratory torque is above the limit of the coupling.")
    if abs(ratio - 1.0) <= NEAR:
        ctx.warn("near_resonance", "The drive runs within 20 % of the resonance. Change the stiffness or an inertia.")
    if swing > mean * (1.0 + 1e-9):
        ctx.warn(
            "torque_reversal", "The vibratory torque is larger than the mean torque, so the torque changes its sign."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic coupling: torsional resonance and vibratory torque",
        version="1.0.0",
        summary="Resonance speed of a drive with an elastic coupling between two inertias, vibratory torque in the coupling at the "
        "running speed and while passing the resonance, and the heat from damping.",
        keywords=(
            "elastic coupling vibration",
            "torsional resonance",
            "vibratory torque",
            "coupling amplification factor",
            "two-mass system",
            "relative damping",
            "弹性联轴器共振",
            "两质量系统扭转共振",
            "交变扭矩",
            "过共振",
        ),
        inputs=(
            inertia("drive_inertia", "Inertia of the driving side.", "J_1"),
            inertia("load_inertia", "Inertia of the driven side, at the speed of the coupling.", "J_2"),
            positive("dynamic_stiffness", "Dynamic torsional stiffness of the coupling.", "N*m/rad", "C"),
            positive(
                "relative_damping",
                "Relative damping of the coupling: damping work per cycle over elastic energy.",
                None,
                "ψ",
                hard_max=6.0,
            ),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            positive("exciting_torque", "Amplitude of the torque that excites the vibration.", "N*m", "T_i"),
            Param(
                "excitation_order",
                "Excitations per turn, such as firings per turn of an engine.",
                symbol="h",
                default=1.0,
                default_reason="one excitation per turn",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "excited_side",
                "Side on which the exciting torque acts.",
                kind="choice",
                choices=("drive", "load"),
                default="drive",
                default_reason="an engine excites the drive side",
            ),
            Param(
                "mean_torque",
                "Mean torque through the coupling.",
                unit="N*m",
                symbol="T_m",
                default=0.0,
                default_reason="only the vibration is looked at",
                hard_min=0.0,
            ),
            positive(
                "allowable_vibratory_torque",
                "Vibratory torque that the coupling stands for ever.",
                "N*m",
                "T_KW",
                required=False,
            ),
        ),
        outputs=(
            Output("resonance_speed", "Speed at resonance.", "rpm", "n_R"),
            Output("natural_frequency", "Natural frequency of the two inertias against each other.", "Hz", "f_e"),
            Output("frequency_ratio", "Exciting over natural frequency.", "1", "r"),
            Output("amplification", "Amplification of the exciting torque at the running speed.", "1", "V"),
            Output("resonance_amplification", "Amplification at resonance.", "1", "V_R"),
            Output("vibratory_torque", "Amplitude of the vibratory torque in the coupling.", "N*m", "T_W"),
            Output("resonance_torque", "The same if the drive stays at resonance.", "N*m", "T_R"),
            Output("maximum_torque", "Mean plus vibratory torque.", "N*m", "T_max"),
            Output("damping_power", "Heat from damping in the coupling.", "W", "P_W"),
            Output("utilization", "Vibratory torque over its limit.", "1", "u"),
        ),
        formulas=(
            "f_e = √(C·(J_1 + J_2)/(J_1·J_2))/(2π), n_R = 60·f_e/h, r = n/n_R",
            "χ = ψ/(2π), V = √((1 + χ²)/((1 − r²)² + χ²)), V_R = √(1 + χ²)/χ",
            "excited on the drive side: T_W = T_i·V·J_2/(J_1 + J_2)",
            "excited on the load side: T_W = T_i·V·J_1/(J_1 + J_2)",
            "T_max = T_m + T_W, T_R as T_W with V_R, u = T_W/T_KW",
            "P_W = ψ·T_W²/(2·C·(1 + χ²))·h·n/60",
        ),
        assumptions=(
            "Both sides are rigid and the coupling is linear.",
            "The vibration is steady. A quick run through the resonance gives less than T_R.",
        ),
        limitations=(
            "Rubber gets softer when it is warm and stiffer under load. Repeat the check with the lowest and the highest stiffness.",
            "Backlash and torque reversal are not covered.",
        ),
        sources=(TWO_MASS,),
        related=("mechanical/M-2109", "mechanical/M-2110", "mechanical/M-7001"),
        formula=_formula,
    )
)
