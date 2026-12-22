"""mechanical/M-2413 — taper joint: self-locking, press-on force and torque."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._press_fit import friction
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2413"
CONE = Source(
    title="Equilibrium of a cone pressed into a tapered hub",
    license_status="own_derivation",
    note="The normal force N on the cone has the axial part N·sin α. Friction acts against the motion: it adds N·μ·cos α when the "
    "cone is pressed on and holds back N·μ·cos α when it is pulled off. If friction holds more than the cone pushes out, "
    "tan α < μ, the joint locks itself. The advance follows from the Lamé equations for a solid shaft and a hub of one material.",
)


def _formula(v, ctx):
    exactly_one(CALC_ID, v, "cone_angle", "taper")
    half = math.radians(v["cone_angle"]) / 2.0 if v["taper"] is None else math.atan(v["taper"] / 2.0)
    mean, length = v["mean_diameter"], v["contact_length"]
    if mean - length * math.tan(half) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cone comes to a point within its length.",
            hint="mean_diameter is the diameter in the middle of the contact.",
        )
    mu = v["friction_coefficient"]
    grip = math.sin(half) + mu * math.cos(half)
    normal = v["axial_force"] * 1e3 / grip
    pressure = normal * math.cos(half) / (math.pi * mean * length)
    capacity = mu * normal * mean / 2e3
    release = normal * (mu * math.cos(half) - math.sin(half)) / 1e3
    out = {
        "torque_capacity": capacity,
        "pressure": pressure,
        "normal_force": normal / 1e3,
        "release_force": release,
        "locking_ratio": mu / math.tan(half),
        "half_angle": math.degrees(half),
        "taper_value": 2.0 * math.tan(half),
    }
    if release <= 0.0:
        ctx.warn(
            "not_self_locking",
            "The cone does not lock itself. Without a nut or a screw it slides out; release_force is then the force that must hold it.",
        )
    if v["torque"] is not None:
        out["slip_safety"] = capacity / v["torque"]
        out["required_axial_force"] = v["axial_force"] * v["torque"] * v["safety_factor"] / capacity
        if out["slip_safety"] < v["safety_factor"] * (1.0 - 1e-9):
            ctx.warn("joint_slips", "The torque capacity is below the torque times the safety factor.")
    if v["hub_diameter"] is not None:
        big = mean / v["hub_diameter"]
        if big >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the hub is not larger than the cone.",
                hint="hub_diameter is the outside diameter of the hub.",
            )
        squeeze = pressure * mean * 2.0 / ((1.0 - big**2) * v["elastic_modulus"])
        out["interference"] = squeeze * 1e3
        out["advance"] = squeeze / (2.0 * math.tan(half))
        out["hub_equivalent_stress"] = pressure * math.sqrt(3.0 + big**4) / (1.0 - big**2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taper joint: self-locking, press-on force and torque",
        version="1.0.0",
        summary="Torque capacity, pressure and release force of a tapered shaft end pressed into a hub, whether the cone locks itself, "
        "and how far it moves when it is pressed on.",
        keywords=(
            "taper joint",
            "tapered shaft end",
            "self-locking taper",
            "cone friction joint",
            "morse taper holding",
            "taper press fit",
            "圆锥连接",
            "圆锥面自锁",
            "锥面过盈",
            "锥轴传递扭矩",
            "莫氏锥度自锁",
        ),
        inputs=(
            positive("axial_force", "Force with which the cone is pressed on.", "kN", "F_a"),
            positive("mean_diameter", "Diameter in the middle of the contact.", "mm", "d_m"),
            positive("contact_length", "Length of the contact along the axis.", "mm", "l"),
            optional("taper", "Taper as diameter change over length, for example 0.1 for 1:10.", None, "C"),
            Param(
                "cone_angle",
                "Full angle of the cone, instead of taper.",
                unit="deg",
                symbol="γ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
            ),
            friction(
                "friction_coefficient", "Friction coefficient of the cone. Use a low value for the torque.", "μ", True
            ),
            optional("torque", "Torque that the joint has to carry.", "N*m", "T"),
            Param(
                "safety_factor",
                "Safety against slipping.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
            optional("hub_diameter", "Outside diameter of the hub, for the advance and the hub stress.", "mm", "D"),
            MODULUS,
        ),
        outputs=(
            Output("torque_capacity", "Torque at which the cone slips.", "N*m", "T_max"),
            Output("slip_safety", "Slip torque over torque.", "1", "S_r"),
            Output("required_axial_force", "Press-on force for the torque and the safety.", "kN", "F_req"),
            Output("release_force", "Force that pulls the cone off; below zero it slides out by itself.", "kN", "F_l"),
            Output("locking_ratio", "Friction over slope; above 1 the cone locks itself.", "1", "s"),
            Output("pressure", "Pressure in the joint.", "MPa", "p"),
            Output("normal_force", "Normal force on the cone.", "kN", "N"),
            Output("interference", "Interference that belongs to the pressure.", "um", "U"),
            Output("advance", "Way of the hub from first contact.", "mm", "a"),
            Output("hub_equivalent_stress", "Von Mises stress at the bore of the hub.", "MPa", "σ_v"),
            Output("half_angle", "Half of the cone angle.", "deg", "α"),
            Output("taper_value", "Taper as diameter change over length.", "1", "C_0"),
        ),
        formulas=(
            "α = γ/2 or tan α = C/2",
            "N = F_a/(sin α + μ·cos α)",
            "p = N·cos α/(π·d_m·l), T_max = μ·N·d_m/2",
            "F_l = N·(μ·cos α − sin α), s = μ/tan α",
            "S_r = T_max/T, F_req = F_a·S·T/T_max",
            "Q = d_m/D, U = 2·p·d_m/(E·(1 − Q²)), a = U/(2·tan α)",
            "σ_v = p·√(3 + Q⁴)/(1 − Q²)",
        ),
        assumptions=(
            "The pressure is even over the cone; both angles are equal.",
            "The normal force stays after pressing on, held by friction or by the nut.",
            "For the advance the shaft is solid and hub and shaft have the same modulus.",
        ),
        limitations=(
            "The surface peaks flatten in addition; the real advance is somewhat larger.",
            "If a key carries part of the torque, count only the rest here.",
            "Vibration and heat can loosen a cone that is only just self-locking.",
        ),
        sources=(CONE,),
        related=("mechanical/M-2401", "mechanical/M-7103", "mechanical/M-2205"),
        formula=_formula,
    )
)
