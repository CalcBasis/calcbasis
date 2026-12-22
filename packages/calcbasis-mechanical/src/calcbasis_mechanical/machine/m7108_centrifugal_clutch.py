"""mechanical/M-7108 — centrifugal clutch."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, pressure_check
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7108"

SHOES = Source(
    title="Shoes that slide outwards in a centrifugal clutch",
    license_status="own_derivation",
    note="Each shoe presses on the drum with its centrifugal force less the pull of its spring. The spring force belongs to "
    "the speed at which the shoes just touch the drum, F_s = m·r_g·ω_0².",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "engagement_speed", "spring_force")
    mass, arm, drum = v["shoe_mass"], v["mass_radius"] / 1000.0, v["drum_diameter"] / 2000.0
    if arm >= drum:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centre of mass at {1000 * arm:g} mm lies outside the drum with {1000 * drum:g} mm radius.",
            hint="mass_radius is the distance from the axis to the centre of mass of one shoe, touching the drum.",
        )
    omega = v["speed"] * math.pi / 30.0
    if given == "engagement_speed":
        start = v["engagement_speed"] * math.pi / 30.0
        spring = mass * arm * start**2
    else:
        spring = v["spring_force"]
        start = math.sqrt(spring / (mass * arm))
    push = mass * arm * omega**2 - spring
    result = {
        "touch_speed": start * 30.0 / math.pi,
        "shoe_spring_force": spring,
        "centrifugal_force": mass * arm * omega**2,
    }
    grip = v["shoes"] * v["friction_coefficient"] * drum
    if push <= 1e-12 * spring:
        push = 0.0
        ctx.warn("not_engaged", f"At {v['speed']:g} rpm the shoes do not press on the drum yet.")
    torque = grip * push
    result.update(normal_force=push, friction_torque=torque, power=torque * omega / 1000.0)
    if v["required_torque"] is not None:
        need = v["required_torque"] / grip + spring
        result["speed_for_torque"] = math.sqrt(need / (mass * arm)) * 30.0 / math.pi
    if v["shoe_area"] is not None:
        result["pressure"] = push / v["shoe_area"]
        pressure_check(ctx, push / v["shoe_area"], v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal clutch",
        version="1.0.0",
        summary=(
            "Torque and power of a centrifugal clutch at a given speed, the speed at which it starts to grip, and the speed for a "
            "wanted torque."
        ),
        keywords=(
            "centrifugal clutch",
            "engagement speed",
            "clutch shoe",
            "kart clutch",
            "离心离合器",
            "离心式离合器",
            "接合转速",
        ),
        inputs=(
            Param("shoes", "Number of shoes.", symbol="N", hard_min=1, hard_max=50, whole=True),
            positive("shoe_mass", "Mass of one shoe.", "kg", "m"),
            positive("mass_radius", "Distance from the axis to the centre of mass of a shoe.", "mm", "r_g"),
            positive("drum_diameter", "Inner diameter of the drum.", "mm", "D"),
            FRICTION,
            positive("speed", "Speed of the clutch.", "rpm", "n"),
            positive(
                "engagement_speed",
                "Speed at which the shoes touch the drum. Give this or spring_force.",
                "rpm",
                "n_0",
                required=False,
            ),
            positive(
                "spring_force", "Inward spring force on one shoe when it touches the drum.", "N", "F_s", required=False
            ),
            positive("required_torque", "Torque for which the speed is wanted.", "N*m", "T", required=False),
            positive("shoe_area", "Friction area of one shoe.", "mm**2", "A", required=False),
            ALLOWABLE,
        ),
        outputs=(
            Output("friction_torque", "Torque that the clutch can carry at this speed.", "N*m", "T_f"),
            Output("power", "Power that goes with it.", "kW", "P"),
            Output("touch_speed", "Speed at which the shoes touch the drum.", "rpm", "n_0"),
            Output("shoe_spring_force", "Spring force on one shoe.", "N", "F_s"),
            Output("speed_for_torque", "Speed at which the wanted torque is reached.", "rpm", "n_T"),
            Output("centrifugal_force", "Centrifugal force of one shoe.", "N", "F_c"),
            Output("normal_force", "Force of one shoe on the drum.", "N", "F_n"),
            Output("pressure", "Mean pressure on a shoe.", "MPa", "p_m"),
            Output("pressure_utilization", "Mean pressure over the allowable one.", "percent", "U"),
        ),
        formulas=(
            "F_c = m·r_g·ω², F_s = m·r_g·ω_0², ω = π·n/30",
            "F_n = F_c − F_s, T_f = N·μ·F_n·D/2, P = T_f·ω",
            "n_T = 30/π·√((2·T/(N·μ·D) + F_s)/(m·r_g))",
            "p_m = F_n/A",
        ),
        assumptions=("Shoes that slide straight outwards and press evenly on the drum.",),
        limitations=(
            "Hinged shoes strengthen or weaken themselves, like the shoes of a drum brake; see mechanical/M-7202.",
            "During start-up the clutch slips and gets hot; check the friction work with mechanical/M-7104.",
        ),
        sources=(SHOES,),
        related=("mechanical/M-7104", "mechanical/M-7202"),
        formula=_formula,
    )
)
