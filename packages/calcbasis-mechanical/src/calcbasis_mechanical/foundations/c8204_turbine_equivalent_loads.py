"""mechanical/C-8204 — Equivalent static loads for a turbine foundation frame (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8204"
_ACROSS = {3000.0: 12.8e-4, 1500.0: 40.0e-4}
_PEAK = 8.0


def _formula(v, ctx):
    speed = v["speed"]
    across = next((x for n, x in _ACROSS.items() if abs(speed - n) < 1.0), None)
    if across is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Table 4.1.14 is for 1500 and 3000 r/min.",
            hint="For another speed use a frame model in space.",
        )
    omega = 2.0 * math.pi * speed / 60.0
    rotor, rotors = v["rotor_weight"], v["all_rotor_weight"]
    if rotor > rotors * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: rotor_weight is more than all_rotor_weight.",
            hint="all_rotor_weight is the sum over all points.",
        )
    wave = 2.0 * math.pi * v["vertical_frequency"]
    vibration = 8.0 * v["vibration_force"] * (wave / omega) ** 2 * _PEAK
    up = max(vibration, 4.0 * rotor)
    result = {"basic_vertical": up, "vertical_from_vibration": vibration}
    for axis, factor in (("x", across), ("y", across / 2.0)):
        total, own = v[f"total_stiffness_{axis}"], v[f"frame_stiffness_{axis}"]
        if own > total * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: frame_stiffness_{axis} is more than total_stiffness_{axis}.",
                hint="total_stiffness is the sum over all frames.",
            )
        whole = max(factor * rotors / v["deck_weight"] * total, rotors)
        result |= {f"total_{axis}": whole, f"basic_{axis}": whole * own / total}
    member = v["member_weight"]
    if member is not None:
        high = {"vertical": 0.8 * member, "x": 0.8 * member, "y": 0.4 * member}
        result |= {f"high_{k}": x for k, x in high.items()}
        result |= {f"governing_{k}": max(x, result[f"basic_{k}"]) for k, x in high.items()}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent static loads for a turbine foundation frame (GB 50040)",
        version="1.0.0",
        summary="Static loads that stand for the vibration when the strength of the frame of a turbine generator foundation is checked, for the basic and the higher modes, to GB 50040-2020, 4.1.10 to 4.1.15.",
        keywords=(
            "static loads that replace the vibration of a turbine",
            "用静力代替汽轮机的振动",
            "turbine foundation",
            "equivalent static load",
            "dynamic member force",
            "frame foundation",
            "rotor weight",
            "higher modes",
            "GB 50040",
            "汽轮发电机组基础",
            "当量荷载",
            "动内力",
            "框架构件",
            "高阶振型",
            "基本振型",
            "水平当量荷载",
        ),
        inputs=(
            positive("speed", "Speed of the machine, 1500 or 3000 r/min.", "rpm", "n"),
            positive("rotor_weight", "Weight of the rotor at this point of the frame.", "kN", "G_gi"),
            positive("vibration_force", "Vibration force of the machine at this point.", "kN", "F_gi"),
            positive(
                "vertical_frequency", "First vertical natural frequency of the cross frame (C-8203).", "Hz", "f_n1"
            ),
            positive("all_rotor_weight", "Weight of all rotors on the top slab.", "kN", "ΣG_g"),
            positive(
                "deck_weight",
                "All permanent load of the top slab: slab, machines and half of the columns.",
                "kN",
                "G_t",
            ),
            positive("total_stiffness_x", "Sum of the horizontal stiffnesses of all cross frames.", "kN/m", "ΣK_x"),
            positive("frame_stiffness_x", "Horizontal stiffness of this cross frame.", "kN/m", "K_xj"),
            positive(
                "total_stiffness_y", "Sum of the horizontal stiffnesses of all longitudinal frames.", "kN/m", "ΣK_y"
            ),
            positive("frame_stiffness_y", "Horizontal stiffness of this longitudinal frame.", "kN/m", "K_yj"),
            positive(
                "member_weight", "Weight of the beam with the machine on it, for the higher modes.", "kN", "G_ci", False
            ),
        ),
        outputs=(
            Output("basic_vertical", "Vertical load at the point, basic mode.", "kN", "F_zi"),
            Output("vertical_from_vibration", "Vertical load before the lower limit.", "kN", "F_z0"),
            Output("total_x", "Total load across the shaft, basic mode.", "kN", "F_x"),
            Output("basic_x", "Load of this cross frame, basic mode.", "kN", "F_xj"),
            Output("total_y", "Total load along the shaft, basic mode.", "kN", "F_y"),
            Output("basic_y", "Load of this longitudinal frame, basic mode.", "kN", "F_yj"),
            Output("high_vertical", "Vertical load, higher modes.", "kN", "F_zh"),
            Output("high_x", "Load across the shaft, higher modes.", "kN", "F_xh"),
            Output("high_y", "Load along the shaft, higher modes.", "kN", "F_yh"),
            Output("governing_vertical", "Larger vertical load.", "kN", "F_zg"),
            Output("governing_x", "Larger load across the shaft.", "kN", "F_xg"),
            Output("governing_y", "Larger load along the shaft.", "kN", "F_yg"),
        ),
        formulas=(
            "F_z0 = 8·F_gi·(ω_n1/ω)²·η_max, η_max = 8, ω_n1 = 2·π·f_n1, ω = 2·π·n/60",
            "F_zi = max(F_z0, 4·G_gi)",
            "F_x = max(ξ_x·ΣG_g/G_t·ΣK_x, ΣG_g), F_xj = F_x·K_xj/ΣK_x",
            "F_y = max(ξ_y·ΣG_g/G_t·ΣK_y, ΣG_g), F_yj = F_y·K_yj/ΣK_y",
            "ξ_x = 12.8·10^(−4) m at 3000 r/min, 40·10^(−4) m at 1500 r/min, ξ_y = ξ_x/2",
            "F_zh = F_xh = 0.8·G_ci, F_yh = 0.4·G_ci",
        ),
        assumptions=(
            "The vibration is replaced by static loads on the axes of the beams.",
            "The basic mode and the higher modes are two separate load cases. The larger effect counts.",
        ),
        limitations=(
            SCOPE,
            "The larger load per direction is only a guide: the two cases load different members, so calculate the frame for both.",
            "Only one direction acts at a time in the basic combination (4.1.22). Go on with C-8206.",
            "Without a vibration analysis take the loads of C-8201.",
        ),
        sources=(gb50040("4.1.10 to 4.1.15", "Equivalent loads of the basic and the higher modes."),),
        related=(
            "mechanical/C-8203",
            "mechanical/C-8201",
            "mechanical/C-8206",
            "mechanical/C-8202",
        ),
        formula=_formula,
    )
)
