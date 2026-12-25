"""mechanical/M-7113 — cone synchroniser of a gearbox."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._press_fit import friction
from ._strength import optional

CALC_ID = "mechanical/M-7113"
BLOCKING = Source(
    title="Friction cone and blocking teeth of a synchroniser",
    license_status="own_derivation",
    note="The sleeve pushes the ring on its cone with the axial force F, which gives the cone torque n·μ·F·r/sin α. On the blocking teeth the same force "
    "wants to turn the ring aside with F·r_s/tan(θ + arctan μ_s). As long as the cone torque is larger the sleeve cannot pass.",
)


def _formula(v, ctx):
    alpha, theta = math.radians(v["cone_angle"]), math.radians(v["tooth_angle"])
    if v["cone_angle"] >= 45.0 or v["tooth_angle"] >= 90.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cone angle or the tooth angle is too large.",
            hint="Both are measured from the shaft axis: cones have 6° to 12°, blocking teeth 45° to 65°.",
        )
    cones = whole(CALC_ID, v["cones"], "the number of friction cones", 1)
    omega = v["speed_difference"] * math.pi / 30.0
    per_force = cones * v["cone_friction"] * v["cone_diameter"] / 2.0 / math.sin(alpha)  # N·mm per N
    drag = v["drag_torque"]
    if exactly_one(CALC_ID, v, "sync_time", "axial_force") == "sync_time":
        time = v["sync_time"]
        torque = v["inertia"] * omega / time - drag
        if torque <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the drag alone synchronises in {v['inertia'] * omega / drag:.4g} s.",
                hint="Give a shorter time.",
            )
        force = torque * 1e3 / per_force
    else:
        force = v["axial_force"]
        torque = force * per_force / 1e3
        if torque + drag <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the drag is stronger than the cone, so the speeds never meet.",
                hint="Use more force, more cones or less drag.",
            )
        time = v["inertia"] * omega / (torque + drag)
    if theta + math.atan(v["tooth_friction"]) >= math.pi / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this tooth angle and friction the blocking teeth lock themselves.",
            hint="The sleeve could never turn the ring aside. Blocking teeth have 45° to 65° from the shaft axis.",
        )
    index = v["tooth_diameter"] / 2.0 / math.tan(theta + math.atan(v["tooth_friction"]))
    work = torque * omega * time / 2.0
    area = cones * math.pi * v["cone_diameter"] * v["cone_width"]  # mm², along the cone
    out = {
        "axial_force_result": force,
        "sync_time_result": time,
        "cone_torque": torque,
        "index_torque": force * index / 1e3,
        "blocking_safety": per_force / index,
        "smallest_tooth_angle": math.degrees(
            math.atan(v["tooth_diameter"] / 2.0 / per_force) - math.atan(v["tooth_friction"])
        ),
        "slip_work": work,
        "work_per_area": work / area,
        "mean_power_per_area": work / time / area,
        "cone_pressure": force / math.sin(alpha) / (area / cones),
        "sliding_speed": omega * v["cone_diameter"] / 2e3,
        "sticking_angle": math.degrees(math.atan(v["cone_friction"])),
    }
    if out["blocking_safety"] < 1.0 - 1e-9:
        ctx.warn("no_blocking", "The sleeve pushes the ring aside before the speeds are equal, and the teeth grate.")
    if v["cone_angle"] < out["sticking_angle"] * (1.0 - 1e-9):
        ctx.warn("cone_sticks", "The cone angle is below the friction angle: the ring can stay stuck on the cone.")
    if v["allowable_work_per_area"] is not None and out["work_per_area"] > v["allowable_work_per_area"] * (1.0 + 1e-9):
        ctx.warn("work_too_high", "One gear change puts more work into the ring than it stands.")
    if v["allowable_pressure"] is not None and out["cone_pressure"] > v["allowable_pressure"] * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", "The pressure on the cone is above the allowable one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gearbox synchroniser: force, time and blocking",
        version="1.0.1",
        summary="Shift force or time of a cone synchroniser, whether its blocking teeth hold the sleeve back until the speeds are equal, and the friction work "
        "per area.",
        keywords=(
            "synchroniser",
            "synchronizer",
            "gearbox synchronisation",
            "blocker ring",
            "synchro ring",
            "gear shift force",
            "同步器",
            "同步环",
            "换挡力",
            "同步时间",
            "锁止角",
        ),
        inputs=(
            positive("inertia", "Moment of inertia to synchronise, reduced to the cone.", "kg*m**2", "J"),
            positive("speed_difference", "Speed difference at the cone.", "rpm", "Δ n"),
            optional("sync_time", "Time for the synchronisation.", "s", "t"),
            optional("axial_force", "Axial force of the sleeve.", "N", "F"),
            Param(
                "drag_torque",
                "Drag torque on the parts to synchronise. Positive when it helps, as in changing up; negative when it works against the cone.",
                unit="N*m",
                symbol="T_d",
                default=0.0,
                default_reason="no drag",
            ),
            positive("cone_diameter", "Mean diameter of the friction cone.", "mm", "d_m"),
            positive("cone_width", "Width of the friction face along the cone.", "mm", "b"),
            positive("cone_angle", "Angle of the cone against the axis.", "deg", "α"),
            friction("cone_friction", "Friction coefficient of the cone.", "μ", required=True),
            Param(
                "cones",
                "Number of friction cones that act in a row.",
                unit="1",
                symbol="n_c",
                default=1.0,
                default_reason="single cone",
                hard_min=1.0,
            ),
            positive("tooth_diameter", "Pitch diameter of the blocking teeth.", "mm", "d_s"),
            positive(
                "tooth_angle", "Angle of the tooth chamfer against the axis, half of the point angle.", "deg", "θ"
            ),
            friction("tooth_friction", "Friction coefficient on the chamfers.", "μ_s", required=True),
            optional("allowable_work_per_area", "Allowable friction work per area.", "J/mm**2", "q_zul"),
            optional("allowable_pressure", "Allowable pressure on the cone.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("axial_force_result", "Axial force on the sleeve.", "N", "F_s"),
            Output("sync_time_result", "Time until the speeds are equal.", "s", "t_s"),
            Output("cone_torque", "Torque of the cone.", "N*m", "T_c"),
            Output("index_torque", "Torque with which the sleeve wants to push the ring aside.", "N*m", "T_z"),
            Output("blocking_safety", "Cone torque over this torque; the ring blocks above 1.", "1", "S"),
            Output("smallest_tooth_angle", "Smallest chamfer angle that still blocks.", "deg", "θ_min"),
            Output("slip_work", "Friction work of the cone.", "J", "W"),
            Output("work_per_area", "Friction work per area.", "J/mm**2", "q"),
            Output("mean_power_per_area", "Mean friction power per area.", "W/mm**2", "q_m"),
            Output("cone_pressure", "Pressure on the cone.", "MPa", "p"),
            Output("sliding_speed", "Sliding speed at the start.", "m/s", "v"),
            Output("sticking_angle", "Cone angle below which the ring sticks.", "deg", "ρ"),
        ),
        formulas=(
            "T_c = J·2·π·Δn/t_s − T_d, T_c = n_c·μ·F_s·d_m/(2·sin α)",
            "T_z = F_s·d_s/[2·tan(θ + arctan μ_s)], S = T_c/T_z",
            "θ_min = arctan[d_s·sin α/(n_c·μ·d_m)] − arctan μ_s",
            "W = T_c·2·π·Δn·t_s/2, A = n_c·π·d_m·b, q = W/A, q_m = q/t_s",
            "p = F_s/(sin α·π·d_m·b), v = π·d_m·Δn, ρ = arctan μ",
        ),
        assumptions=(
            "Force and friction coefficient stay the same while the cone slips, so the speed difference falls evenly.",
            "The vehicle is so heavy that its speed does not change.",
        ),
        limitations=(
            "With several cones all are taken with the same diameter and width.",
            "The friction coefficient with oil is lower until the grooves have wiped the film away.",
            "The travel before the ring blocks and the engaging of the dog teeth take extra time.",
        ),
        sources=(BLOCKING,),
        related=("mechanical/M-7103", "mechanical/M-7104", "mechanical/M-7109"),
        formula=_formula,
    )
)
