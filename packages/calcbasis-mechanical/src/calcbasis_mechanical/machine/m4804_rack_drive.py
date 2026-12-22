"""mechanical/M-4804 — rack and pinion drive for a moving axis."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._gear import HELIX, MODULE
from ._strength import optional

CALC_ID = "mechanical/M-4804"
AXIS = Source(
    title="Forces and speeds of an axis driven by a pinion on a rack",
    license_status="own_derivation",
    note="Newton's law for the mass on its guide, with the slope of the axis, guide friction and a process force. The pinion turns the "
    "feed force into a torque on its reference circle; behind the gearbox torque and inertia fall with the ratio and its square.",
)


def _formula(v, ctx):
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 6)
    beta, tilt = math.radians(v["helix_angle"]), math.radians(v["incline"])
    d = v["module"] * teeth / math.cos(beta)
    mass = v["mass"]
    steady = mass * GRAVITY * (math.sin(tilt) + v["guide_friction"] * math.cos(tilt)) + v["process_force"]
    speeding = steady + mass * v["acceleration"]
    ratio, eta = v["gear_ratio"], v["efficiency"] / 100.0
    pinion = speeding * d / 2e3
    turns = v["speed"] * 6e4 / (math.pi * d)
    inertia = mass * (d / 2e3) ** 2 / ratio**2
    motor = pinion / (ratio * eta)
    out = {
        "feed_force": speeding,
        "steady_force": steady,
        "pinion_torque": pinion,
        "pinion_speed": turns,
        "motor_torque": motor,
        "motor_speed": turns * ratio,
        "motor_power": speeding * v["speed"] / eta / 1e3,
        "reflected_inertia": inertia * 1e4,
        "pinion_diameter": d,
        "travel_per_turn": math.pi * d,
        "separating_force": speeding * math.tan(math.radians(v["pressure_angle"])) / math.cos(beta),
        "side_force": speeding * math.tan(beta),
    }
    if v["motor_inertia"] is not None:
        out["inertia_ratio"] = inertia * 1e4 / v["motor_inertia"]
        out["motor_torque"] += v["motor_inertia"] * 1e-4 * v["acceleration"] * 2e3 / d * ratio
    if v["backlash"] is not None:
        out["position_error"] = math.radians(v["backlash"] / 60.0) * d / 2.0 * 1e3
    if v["allowable_force"] is not None:
        out["safety"] = v["allowable_force"] / speeding
        if out["safety"] < 1.0:
            ctx.warn("rack_overloaded", "The feed force is above the allowable force of rack and pinion.")
    if v["incline"] > 0.0 and math.tan(tilt) > v["guide_friction"]:
        ctx.warn("runs_back", "Without power the axis runs down. It needs a brake that holds the load.")
    return out


def _plain(name: str, text: str, unit: str | None, symbol: str, value: float, why: str, **more) -> Param:
    return Param(name, text, unit=unit or "1", symbol=symbol, default=value, default_reason=why, hard_min=0.0, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Rack and pinion drive selection",
        version="1.0.0",
        summary="Feed force, pinion torque, motor torque, speed and inertia of a linear axis driven by a pinion on a rack.",
        keywords=(
            "rack and pinion drive selection",
            "rack drive feed force",
            "linear axis rack pinion",
            "rack pinion motor torque",
            "gantry rack drive",
            "rack drive backlash error",
            "齿轮齿条驱动选型",
            "齿条进给力",
            "齿条传动电机扭矩",
            "直线轴齿条",
            "龙门齿条驱动",
        ),
        inputs=(
            positive("mass", "Moving mass.", "kg", "m"),
            positive("speed", "Largest speed of the axis.", "m/s", "v"),
            _plain("acceleration", "Acceleration.", "m/s**2", "a", 0.0, "steady motion"),
            _plain(
                "incline", "Slope of the axis; 90° moves straight up.", "deg", "φ", 0.0, "level axis", hard_max=90.0
            ),
            _plain(
                "guide_friction",
                "Friction coefficient of the guide.",
                None,
                "μ",
                0.0,
                "friction left out",
                hard_max=1.0,
            ),
            _plain("process_force", "Other force against the motion.", "N", "F_x", 0.0, "no process force"),
            MODULE,
            positive("teeth", "Number of teeth of the pinion.", None, "z"),
            HELIX,
            Param(
                "pressure_angle",
                "Normal pressure angle.",
                unit="deg",
                symbol="α_n",
                default=20.0,
                default_reason="standard basic rack of ISO 53",
                hard_min=5.0,
                hard_max=35.0,
            ),
            positive(
                "gear_ratio",
                "Ratio of the gearbox between motor and pinion.",
                None,
                "i",
                required=False,
                default=1.0,
                default_reason="pinion on the motor shaft",
            ),
            positive(
                "efficiency",
                "Efficiency of gearbox and rack together.",
                "percent",
                "η",
                required=False,
                default=100.0,
                default_reason="losses left out",
                hard_max=100.0,
            ),
            optional("motor_inertia", "Inertia of motor and gearbox at the motor shaft.", "kg*cm**2", "J_M"),
            optional("backlash", "Backlash of the gearbox at the pinion.", "arcmin", "j"),
            optional("allowable_force", "Allowable feed force of rack and pinion, from the maker.", "N", "F_zul"),
        ),
        outputs=(
            Output("feed_force", "Feed force while the axis speeds up.", "N", "F_a"),
            Output("steady_force", "Feed force at even speed.", "N", "F_s"),
            Output("pinion_torque", "Torque of the pinion while speeding up.", "N*m", "T_2"),
            Output("pinion_speed", "Speed of the pinion.", "rpm", "n_2"),
            Output("motor_torque", "Torque of the motor while speeding up.", "N*m", "T_1"),
            Output("motor_speed", "Speed of the motor.", "rpm", "n_1"),
            Output("motor_power", "Power at the end of the speeding up, for the load alone.", "kW", "P"),
            Output("reflected_inertia", "Inertia of the mass at the motor shaft.", "kg*cm**2", "J_L"),
            Output("inertia_ratio", "Reflected inertia over motor inertia.", "1", "k_J"),
            Output("pinion_diameter", "Reference diameter of the pinion.", "mm", "d"),
            Output("travel_per_turn", "Way of the axis per turn of the pinion.", "mm", "s_1"),
            Output("separating_force", "Force that pushes pinion and rack apart.", "N", "F_r"),
            Output("side_force", "Force along the pinion shaft from the helix.", "N", "F_ax"),
            Output("position_error", "Lost motion of the axis from the backlash.", "um", "Δ s"),
            Output("safety", "Allowable feed force over feed force.", "1", "S"),
        ),
        formulas=(
            "d = m_n·z/cos β, s_1 = π·d",
            "F_s = m·g·(sin φ + μ·cos φ) + F_x, F_a = F_s + m·a",
            "T_2 = F_a·d/2, n_2 = v/(π·d), n_1 = i·n_2",
            "T_1 = T_2/(i·η) + J_M·2·a·i/d, P = F_a·v/η, J_L = m·(d/(2·i))², k_J = J_L/J_M",
            "F_r = F_a·tan α_n/cos β, F_ax = F_a·tan β, Δs = j·d/2, S = F_zul/F_a",
        ),
        assumptions=(
            "The axis moves up or level and speeds up; this is the hardest case for the motor.",
            "The inertia of the pinion is part of J_M or left out.",
        ),
        limitations=(
            "The strength of the teeth is not calculated here: use mechanical/M-4202 and mechanical/M-4203 with a very large second gear.",
            "Emergency stops can need more force than the acceleration; check them on their own.",
            "Makers rate their racks for a given lubrication and life; follow their factors.",
        ),
        sources=(AXIS,),
        related=("mechanical/M-4018", "mechanical/M-7302", "mechanical/M-4202"),
        formula=_formula,
    )
)
