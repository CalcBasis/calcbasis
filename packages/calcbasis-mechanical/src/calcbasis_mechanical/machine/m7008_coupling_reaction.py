"""mechanical/M-7008 — forces and moments of a coupling between shafts that are out of line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-7008"
REACTION = Source(
    title="Coupling as a spring between two shaft ends",
    license_status="own_derivation",
    note="A coupling with one elastic part answers an offset with a radial force. One with two joints at a distance turns the offset into two angles; each joint gives a moment, and the pair of "
    "moments needs a radial force. The bearings of the overhung shaft end follow from the balance of a beam.",
)


def _formula(v, ctx):
    offset, angle, shift = v["radial_offset"], math.radians(v["angular_offset"]), v["axial_offset"]
    if v["coupling_type"] == "single":
        if offset > 0.0:
            need(CALC_ID, v, "a radial offset", "radial_stiffness")
        if angle > 0.0:
            need(CALC_ID, v, "an angular offset", "angular_stiffness")
        radial = (v["radial_stiffness"] or 0.0) * offset
        moment = (v["angular_stiffness"] or 0.0) * angle
        joint = angle
    else:
        need(CALC_ID, v, "a coupling with two joints", "joint_distance", "angular_stiffness")
        tilt = offset / v["joint_distance"]
        joint = tilt + angle  # worst case: the whole angle on one side adds to the tilt
        near, far = v["angular_stiffness"] * joint, v["angular_stiffness"] * tilt
        radial = 1e3 * (near + far) / v["joint_distance"]
        moment = near
    if shift != 0.0:
        need(CALC_ID, v, "an axial offset", "axial_stiffness")
    axial = (v["axial_stiffness"] or 0.0) * abs(shift)
    arm, span = v["overhang"], v["bearing_distance"]
    bend = radial * arm / 1e3 + moment
    far_load = 1e3 * bend / span
    out = {
        "radial_force": radial,
        "axial_force": axial,
        "bending_moment": moment,
        "joint_angle": math.degrees(joint),
        "near_bearing_load": radial + far_load,
        "far_bearing_load": far_load,
        "shaft_moment": bend,
    }
    if v["torque"] is not None:
        # the torque vector follows the tilted joint
        side = v["torque"] * math.tan(joint)
        out["torque_moment"] = side
        out["torque_bearing_load"] = 1e3 * side / span
    if v["shaft_diameter"] is not None:
        out["bending_stress"] = 32e3 * bend / (math.pi * v["shaft_diameter"] ** 3)
    limits = [
        (offset, v["allowable_radial"], "allowable_radial"),
        (abs(shift), v["allowable_axial"], "allowable_axial"),
        (v["angular_offset"], v["allowable_angular"], "allowable_angular"),
    ]
    if any(limit is not None for _, limit, _ in limits):
        missing = [name for size, limit, name in limits if size > 0.0 and limit is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the offsets act together, but {' and '.join(missing)} is not given.",
                hint="Give the allowable value for each offset that is not zero.",
            )
        used = v["speed_factor"] * sum(size / limit for size, limit, _ in limits if limit is not None)
        out["offset_utilization"] = used
        if used > 1.0 + 1e-9:
            ctx.warn(
                "offsets_too_large",
                "The offsets together are larger than the coupling allows. Align the shafts better.",
            )
    if offset == 0.0 and angle == 0.0 and shift == 0.0:
        ctx.warn(
            "in_line", "All offsets are zero, so the coupling gives no reaction. Real shafts are never exactly in line."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coupling reaction from shaft misalignment",
        version="1.0.0",
        summary="Radial force, axial force and bending moment that a flexible coupling puts on shafts that are out of line, and the extra load on the bearings.",
        keywords=(
            "coupling misalignment force",
            "restoring force coupling",
            "coupling reaction force",
            "misalignment bearing load",
            "radial stiffness coupling",
            "shaft misalignment",
            "不对中附加力",
            "联轴器附加载荷",
            "联轴器不对中",
            "联轴器恢复力",
            "对中偏差轴承载荷",
        ),
        inputs=(
            Param(
                "coupling_type",
                "single: one elastic part that gives way to the side; double: two joints that only tilt, such as disc packs with a spacer.",
                kind="choice",
                choices=("single", "double"),
                default="single",
                default_reason="elastomer and claw couplings",
            ),
            Param(
                "radial_offset",
                "Offset of the two shafts to the side.",
                unit="mm",
                symbol="Δ r",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "angular_offset",
                "Angle between the two shafts.",
                unit="deg",
                symbol="Δ w",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "axial_offset",
                "Change of the distance between the shaft ends, for example by heat.",
                unit="mm",
                symbol="Δ a",
                default=0.0,
                default_reason="none",
            ),
            optional("radial_stiffness", "Radial stiffness of a single coupling at the working torque.", "N/mm", "C_r"),
            optional("angular_stiffness", "Bending stiffness of the coupling, or of one joint.", "N*m/rad", "C_w"),
            optional("axial_stiffness", "Axial stiffness of the coupling.", "N/mm", "C_a"),
            optional("joint_distance", "Distance of the two joints.", "mm", "l_s"),
            positive(
                "overhang",
                "Distance from the middle of the coupling, or from the near joint, to the nearest bearing.",
                "mm",
                "a",
            ),
            positive("bearing_distance", "Distance of the two bearings of this shaft.", "mm", "l"),
            optional("torque", "Torque in the coupling, for its part from the tilted joint.", "N*m", "T"),
            optional("shaft_diameter", "Diameter of the shaft at the nearest bearing.", "mm", "d"),
            optional("allowable_radial", "Allowable radial offset alone.", "mm", "Δ r_zul"),
            optional("allowable_angular", "Allowable angle alone.", "deg", "Δ w_zul"),
            optional("allowable_axial", "Allowable axial offset alone.", "mm", "Δ a_zul"),
            Param(
                "speed_factor",
                "Factor of the maker for speed or temperature on the offsets.",
                symbol="S_n",
                default=1.0,
                default_reason="none",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("radial_force", "Radial force of the coupling on the shaft.", "N", "F_r"),
            Output("axial_force", "Axial force of the coupling on the shaft.", "N", "F_a"),
            Output("bending_moment", "Bending moment at the coupling.", "N*m", "M_w"),
            Output("joint_angle", "Angle in the joint that is tilted most.", "deg", "θ"),
            Output("near_bearing_load", "Extra radial load of the bearing next to the coupling.", "N", "F_1"),
            Output("far_bearing_load", "Extra radial load of the other bearing.", "N", "F_2"),
            Output("shaft_moment", "Bending moment in the shaft at the nearest bearing.", "N*m", "M_b"),
            Output("bending_stress", "Bending stress there; it alternates as the shaft turns.", "MPa", "σ_b"),
            Output("torque_moment", "Moment on the shaft because the torque goes round the bend.", "N*m", "M_T"),
            Output("torque_bearing_load", "Load of both bearings from this moment.", "N", "F_T"),
            Output("offset_utilization", "All offsets together over the allowable ones.", "1", "u"),
        ),
        formulas=(
            "single: F_r = C_r·Δr, M_w = C_w·Δw, θ = Δw",
            "double: θ_s = Δr/l_s, θ = θ_s + Δw, M_w = C_w·θ, F_r = C_w·(θ + θ_s)/l_s",
            "F_a = C_a·|Δa|, M_b = F_r·a + M_w",
            "F_2 = M_b/l, F_1 = F_r + F_2, σ_b = 32·M_b/(π·d³)",
            "M_T = T·tan θ, F_T = M_T/l",
            "u = S_n·(Δr/Δr_zul + Δw/Δw_zul + |Δa|/Δa_zul)",
        ),
        assumptions=(
            "The coupling is a linear spring for each offset, and the radial force and the moment act in one plane in the same sense.",
            "The offsets stand still in space, so the shaft sees alternating bending and the bearings a steady load.",
            "For the double coupling the whole angle is taken at the near joint.",
        ),
        limitations=(
            "The stiffness of elastomer parts rises with torque and speed and falls with heat. Use the values of the maker for the working point.",
            "Gear couplings react with friction and not like a spring; see the calculation for them.",
            "The moment of the torque acts at right angles to the others; add both squares for a single result.",
        ),
        sources=(REACTION,),
        related=("mechanical/M-2115", "mechanical/M-7006", "mechanical/M-7001"),
        formula=_formula,
    )
)
