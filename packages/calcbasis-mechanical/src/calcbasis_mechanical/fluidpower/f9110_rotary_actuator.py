"""mechanical/F-9110 — torque and kinetic energy of a rotary actuator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-9110"

SMC_ROTARY = Source(
    title="Rotary actuators: model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Required torque, kinetic energy and rotation time, with the selection examples",
    url="https://smccatalog.partbuilder.smcpneumatics.com/catalog/SMC-HP-PDF/ro_actuator_select-en.pdf",
    note="Read for the angular acceleration 2θ/t², the end speed 2θ/t, the factors 3 to 5 on a resisting torque and 10 on "
    "the torque of inertia, and the examples.",
)


def _formula(v, ctx):
    inertia = v["inertia"] + (v["offset_mass"] or 0.0) * (v["offset_radius"] or 0.0) ** 2 / 1.0e6
    angle, time = math.radians(v["angle"]), v["rotation_time"]
    end_speed, acceleration = 2.0 * angle / time, 2.0 * angle / time**2
    inertial = inertia * acceleration
    needed = v["static_torque"] + v["resistance_factor"] * v["resisting_torque"] + v["inertia_factor"] * inertial
    energy = 0.5 * inertia * end_speed**2
    out = {
        "total_inertia": inertia,
        "end_speed": end_speed,
        "angular_acceleration": acceleration,
        "inertial_torque": inertial,
        "required_torque": needed,
        "kinetic_energy": energy,
    }
    if v["actuator_torque"] is not None:
        out["torque_ratio"] = needed / v["actuator_torque"]
        if out["torque_ratio"] > 1.0 + 1e-9:
            ctx.warn("torque_too_small", "The actuator is too weak for this load and time.")
    limit = v["allowable_energy"]
    if limit is not None:
        out["energy_ratio"] = energy / limit
        out["least_rotation_time"] = angle * math.sqrt(2.0 * inertia / limit)
        if out["energy_ratio"] > 1.0 + 1e-9:
            ctx.warn("energy_too_high", "The end stop takes too much energy: turn slower or add a shock absorber.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic rotary actuator: torque, kinetic energy and shortest rotation time",
        version="1.0.0",
        summary=(
            "Torque a pneumatic rotary actuator needs for a static load, a resisting load and the inertia of the "
            "turned part, and the kinetic energy at the end stop compared with the value of the catalogue, with "
            "the shortest time for the rotation."
        ),
        keywords=(
            "rotary actuator torque",
            "rotary actuator kinetic energy",
            "allowable kinetic energy rotation time",
            "swing actuator selection",
            "moment of inertia rotary actuator",
            "摆动气缸 扭矩",
            "摆动气缸 动能",
            "回转气缸选型",
            "摆动气缸 惯量",
            "最短摆动时间",
        ),
        inputs=(
            positive("inertia", "Moment of inertia of the turned parts about the shaft.", "kg*m**2", "J_1"),
            positive("angle", "Angle of the rotation.", "deg", "θ", hard_max=720.0),
            positive("rotation_time", "Time for the rotation.", "s", "t"),
            positive("offset_mass", "Further mass beside the shaft, taken as a point.", "kg", "m", required=False),
            positive("offset_radius", "Distance of that mass from the shaft.", "mm", "r", required=False),
            Param(
                "static_torque",
                "Torque that only presses, as in clamping.",
                unit="N*m",
                symbol="T_s",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
            Param(
                "resisting_torque",
                "Torque of weight or friction against the rotation.",
                unit="N*m",
                symbol="T_f",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
            Param(
                "resistance_factor",
                "Factor on the resisting torque.",
                symbol="k_f",
                required=False,
                default=5.0,
                default_reason="SMC asks for 3 to 5",
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "inertia_factor",
                "Factor on the torque of inertia.",
                symbol="k_a",
                required=False,
                default=10.0,
                default_reason="value of SMC",
                hard_min=1.0,
                hard_max=100.0,
            ),
            positive(
                "actuator_torque", "Torque of the actuator at the working pressure.", "N*m", "T_a", required=False
            ),
            positive("allowable_energy", "Allowable kinetic energy of the actuator.", "J", "E_all", required=False),
        ),
        checks=(
            Check(
                "offset_pair",
                "hard",
                "The further mass and its radius go together.",
                lambda v: (v["offset_mass"] is None) == (v["offset_radius"] is None),
                hint="Give both offset_mass and offset_radius, or neither.",
            ),
        ),
        outputs=(
            Output("total_inertia", "Moment of inertia with the further mass.", "kg*m**2", "J"),
            Output("end_speed", "Angular speed at the end stop.", "rad/s", "ω"),
            Output("angular_acceleration", "Angular acceleration.", "rad/s**2", "ε"),
            Output("inertial_torque", "Torque to speed the load up.", "N*m", "T_J"),
            Output("required_torque", "Torque the actuator should have.", "N*m", "T"),
            Output("kinetic_energy", "Kinetic energy at the end stop.", "J", "E"),
            Output("torque_ratio", "Required torque over the torque of the actuator.", "1", "x_T"),
            Output("energy_ratio", "Kinetic energy over the allowable one.", "1", "x_E"),
            Output("least_rotation_time", "Shortest time for the allowable energy.", "s", "t_min"),
        ),
        formulas=(
            "J = J_1 + m·r²",
            "ω = 2·θ/t, ε = 2·θ/t²",
            "T_J = J·ε",
            "T = T_s + k_f·T_f + k_a·T_J",
            "E = J·ω²/2, x_E = E/E_all",
            "t_min = θ·√(2·J/E_all), x_T = T/T_a",
        ),
        assumptions=(
            ("The actuator speeds up evenly over the whole angle, so that the end speed is twice the mean speed."),
        ),
        limitations=(
            (
                "Very slow rotations, such as air-hydraulic types above about 2 s for 90 degrees, reach an even "
                "speed: their end speed is only θ/t."
            ),
            ("The large factor on the inertia leaves room for setting the speed with a throttle."),
            ("The load on the bearings of the shaft must be checked with the catalogue."),
        ),
        sources=(
            SMC_ROTARY,
            MECHANICS,
        ),
        related=(
            "mechanical/F-9104",
            "mechanical/F-8002",
            "mechanical/F-9101",
        ),
        formula=_formula,
    )
)
