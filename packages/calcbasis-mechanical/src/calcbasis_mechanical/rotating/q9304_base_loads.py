"""mechanical/Q-9304 — loads of a pump, fan or compressor set on its foundation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, UNBALANCE, G

CALC_ID = "mechanical/Q-9304"


def _formula(v, ctx):
    omega = v["speed"] * math.pi / 30.0
    drive = omega if v["motor_speed"] is None else v["motor_speed"] * math.pi / 30.0
    torque, motor = 1000.0 * v["shaft_power"] / omega, 1000.0 * v["shaft_power"] / drive  # N·m
    weight = (v["machine_mass"] + v["motor_mass"] + v["base_mass"]) * G / 1000.0
    net = v["torque_factor"] * abs(torque - motor)
    if (v["rotor_mass"] is None) != (v["balance_grade"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the unbalance needs rotor_mass and balance_grade.", hint="Give both or none."
        )
    force = 0.0
    if v["rotor_mass"] is not None:
        if v["rotor_mass"] > v["machine_mass"] + v["motor_mass"]:
            raise CalcError("invalid_value", f"{CALC_ID}: the rotors outweigh the machines.", hint="Check the masses.")
        force = v["rotor_mass"] * v["balance_grade"] / 1000.0 * omega / 1000.0
    shift = (net / 1000.0 + force * v["shaft_height"]) / v["foot_spacing"] + 0.5 * force
    least = 0.5 * weight - shift
    if least < 0.0:
        ctx.warn("uplift", "One row of feet lifts: the anchors must hold it down.")
    out = {
        "weight": weight,
        "torque": torque,
        "net_torque": net,
        "unbalance_force": force,
        "largest_side_load": 0.5 * weight + shift,
        "least_side_load": least,
        "motor_side_change": v["torque_factor"] * motor / 1000.0 / v["foot_spacing"],
        "excitation_frequency": v["speed"] / 60.0,
    }
    if out["motor_side_change"] > 0.5 * v["motor_mass"] * G / 1000.0:
        ctx.warn(
            "motor_uplift", "The torque alone lifts one side of the motor off its base: check the bolts of the motor."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Loads of a pump, fan or compressor set on its foundation",
        version="1.0.0",
        summary="Vertical loads on the two sides of the base of a rotating machine set from the weights, the torque reaction of motor and machine, and the centrifugal force of the permissible unbalance, with the uplift check for the anchors.",
        keywords=(
            "machine foundation loads",
            "torque reaction",
            "unbalance force",
            "anchor uplift",
            "balance quality grade",
            "基础载荷",
            "扭矩反力",
            "不平衡力",
            "地脚螺栓上拔",
            "设备基础荷载",
        ),
        inputs=(
            Param(
                "machine_mass",
                "Mass of the driven machine with its liquid.",
                unit="kg",
                symbol="m_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("motor_mass", "Mass of the motor.", unit="kg", symbol="m_2", hard_min=0.0),
            Param(
                "base_mass",
                "Mass of the base frame.",
                unit="kg",
                symbol="m_b",
                required=False,
                default=0.0,
                default_reason="no frame",
                hard_min=0.0,
            ),
            Param("shaft_power", "Power at the shaft.", unit="kW", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the machine.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "motor_speed",
                "Speed of the motor, when a gear or belt lies between them.",
                unit="rpm",
                symbol="N_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque_factor",
                "Largest torque over the rated one, for the start or a short circuit.",
                symbol="k_T",
                required=False,
                default=1.0,
                default_reason="steady running",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "foot_spacing",
                "Distance between the rows of feet or anchors, across the shaft.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rotor_mass", "Mass of the rotors together.", unit="kg", symbol="m_r", required=False, hard_min=0.0),
            Param(
                "balance_grade",
                "Permissible unbalance as velocity e·ω of the centre of mass.",
                unit="mm/s",
                symbol="G",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shaft_height",
                "Height of the shaft above the base.",
                unit="m",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="moment of the side force neglected",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("weight", "Weight of the set.", "kN", "W"),
            Output("torque", "Rated torque of the driven machine.", "N*m", "T"),
            Output("net_torque", "Torque that the foundation has to hold, at the largest torque.", "N*m", "T_n"),
            Output("unbalance_force", "Centrifugal force of the unbalance.", "kN", "F_u"),
            Output("largest_side_load", "Largest downward load on one row of feet.", "kN", "R_max"),
            Output("least_side_load", "Least downward load on the other row; negative means uplift.", "kN", "R_min"),
            Output(
                "motor_side_change", "Load that the motor torque shifts between its two rows of feet.", "kN", "ΔR_m"
            ),
            Output("excitation_frequency", "Frequency of the unbalance force.", "Hz", "f"),
        ),
        formulas=(
            "W = (m_1 + m_2 + m_b)·g",
            "T = P/ω, T_n = k_T·|T − T_m|, T_m = P/ω_m",
            "F_u = m_r·G·ω",
            "R = W/2 ± (T_n + F_u·h)/b ± F_u/2, ΔR_m = k_T·T_m/b",
        ),
        assumptions=(
            "The weight lies in the middle between the two rows of feet.",
            "Motor and machine stand on one base and turn the same way, so their torques cancel when the speeds are equal.",
            "The unbalance force turns with the shaft and can point up, down or sideways.",
        ),
        limitations=(
            "Reciprocating machines have free forces and moments of their own.",
            "Nozzle loads, wind and earthquake must be added.",
            "Vibration of the foundation needs a dynamic calculation.",
        ),
        sources=(
            UNBALANCE,
            BALANCE,
        ),
        related=(
            "mechanical/Q-9108",
            "mechanical/C-8110",
            "mechanical/C-8405",
            "mechanical/Q-5106",
        ),
        formula=_formula,
    )
)
