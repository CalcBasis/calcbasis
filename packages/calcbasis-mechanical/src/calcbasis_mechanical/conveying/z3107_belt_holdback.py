"""mechanical/Z-3107 — holdback torque of an uphill belt conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, G, belt_code

CALC_ID = "mechanical/Z-3107"


def _formula(v, ctx):
    lifting = v["line_load"] * G * v["lift"] / 1000.0
    friction = v["friction_share"] * v["friction_force"]
    back = max(0.0, lifting - friction)
    torque = 1000.0 * back * v["speed"] * 30.0 / (math.pi * v["shaft_speed"])
    out = {
        "runback_force": back,
        "holdback_torque": v["safety_factor"] * max(torque, v["motor_peak_torque"] or 0.0),
        "load_torque": torque,
        "lift_force": lifting,
    }
    if friction > 0.0:
        out["runback_ratio"] = lifting / friction
    if back > 0.0:
        ctx.warn("runs_back", "The loaded belt runs back when the drive stops: it needs a holdback or a brake.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Holdback torque of an uphill belt conveyor",
        version="1.0.0",
        summary="Whether a loaded uphill belt runs back when the drive stops, the force and torque of the holdback on its shaft, and the slope from which one is needed.",
        keywords=(
            "holdback",
            "backstop torque",
            "conveyor runback",
            "anti-rollback",
            "overrunning clutch",
            "逆止器",
            "逆止力矩",
            "倒转",
            "上运输送机",
            "反转",
        ),
        inputs=(
            Param(
                "line_load",
                "Material per metre on the sloping part.",
                unit="kg/m",
                symbol="m_G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lift", "Height the material is raised.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "friction_force",
                "Friction of the loaded belt in steady running: the drive force less the part for the lift.",
                unit="kN",
                symbol="R_f",
                hard_min=0.0,
            ),
            Param(
                "friction_share",
                "Share of this friction that can be relied on against running back.",
                symbol="k_f",
                required=False,
                default=0.5,
                default_reason="half of the friction, a cautious choice of this page",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shaft_speed",
                "Speed of the shaft with the holdback when the belt runs.",
                unit="rpm",
                symbol="n_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety_factor",
                "Reserve of the holdback.",
                symbol="S_h",
                required=False,
                default=1.5,
                default_reason="cautious choice of this page, replace it with the value of the maker",
                hard_min=1.0,
            ),
            Param(
                "motor_peak_torque",
                "Highest torque of the motor when it starts the wrong way against the holdback, on the shaft with the holdback.",
                unit="N*m",
                symbol="M_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("runback_force", "Force that would drive the belt back; 0 if the friction holds it.", "kN", "F_r"),
            Output("holdback_torque", "Torque of the holdback with the reserve.", "N*m", "M_h"),
            Output("load_torque", "Torque without the reserve.", "N*m", "M_r"),
            Output("lift_force", "Weight of the material along the slope.", "kN", "R_SL"),
            Output(
                "runback_ratio",
                "Weight along the slope over the reliable friction; above 1 the belt runs back.",
                "1",
                "r_r",
            ),
        ),
        formulas=(
            "R_SL = m_G·g·H, F_r = R_SL − k_f·R_f ≥ 0",
            "M_r = 60·F_r·V/(2π·n_h), M_h = S_h·max(M_r, M_k)",
            "r_r = R_SL/(k_f·R_f)",
        ),
        assumptions=(
            "All of the sloping part is loaded; that is the worst case.",
            "Losses in the gearbox, which would help, are left out.",
        ),
        limitations=(
            "The code only asks for a holdback where the lift needs more than the friction; the share of the friction and the reserve are choices of this page.",
            "With several drives, one holdback must be able to take the whole load.",
            "A line with parts that go down can be worse when only its uphill parts are loaded.",
        ),
        sources=(
            belt_code("Clause 8.11.2", "Read for the condition for a holdback or brake."),
            POWER,
        ),
        related=(
            "mechanical/Z-3104",
            "mechanical/Z-3106",
            "mechanical/Z-2101",
            "mechanical/M-7306",
        ),
        formula=_formula,
    )
)
