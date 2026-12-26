"""mechanical/J-7216 — moment joint of timber members with a group of dowels."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TIMBER_STATICS, en1995, missing, wrong

CALC_ID = "mechanical/J-7216"


def _need(v, names: tuple[str, ...], text: str) -> None:
    if any(v[name] is None for name in names):
        raise missing(CALC_ID, text, "Give " + " and ".join(names) + ".")


def _formula(v, ctx):
    moment, shear, axial = 1000.0 * v["moment"], v["shear"], v["axial_force"]  # kN·mm, kN, kN
    if v["pattern"] == "circle":
        _need(v, ("ring_radius", "ring_count"), "a circle needs its radius and number of fasteners.")
        rings = [(int(v["ring_count"]), v["ring_radius"])]
        if v["inner_radius"] is not None or v["inner_count"] is not None:
            _need(v, ("inner_radius", "inner_count"), "a second ring needs its radius and number of fasteners.")
            rings.append((int(v["inner_count"]), v["inner_radius"]))
        count, polar = sum(n for n, _ in rings), sum(n * r**2 for n, r in rings)
        push = math.hypot(shear, axial) / count
        turning = moment * max(r for _, r in rings) / polar
        largest = turning + push
        # the worst place on the ring is where the force of the moment runs along V and N
        angle = 90.0 if push == 0.0 else math.degrees(math.atan2(shear, axial))
        half = moment * sum(n * r for n, r in rings) / (math.pi * polar)
    else:
        _need(v, ("columns", "column_spacing", "rows", "row_spacing"), "a grid needs its numbers and spacings.")
        across, along = int(v["rows"]), int(v["columns"])
        xs = [(i - (along - 1) / 2.0) * v["column_spacing"] for i in range(along)]
        ys = [(i - (across - 1) / 2.0) * v["row_spacing"] for i in range(across)]
        count = across * along
        polar = across * sum(x**2 for x in xs) + along * sum(y**2 for y in ys)
        if polar == 0.0:
            raise wrong(CALC_ID, "one fastener cannot carry a moment.", "Use two or more fasteners.")
        turning = moment * math.hypot(xs[-1], ys[-1]) / polar
        level, upright = moment * ys[-1] / polar + axial / count, moment * xs[-1] / polar + shear / count
        largest, angle = math.hypot(level, upright), math.degrees(math.atan2(upright, level))
        half = moment * across * sum(x for x in xs if x > 0.0) / polar
    inside = abs(half - shear / 2.0)
    stress = 0.0
    if v["width"] is not None or v["depth"] is not None:
        _need(v, ("width", "depth"), "the shear stress needs both sides of the section.")
        stress = 1500.0 * inside / (v["width"] * v["depth"])
    use = 0.0 if v["fastener_capacity"] is None else largest / v["fastener_capacity"]
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The worst fastener carries more than its capacity.")
    return {
        "fasteners": count,
        "polar_sum": polar,
        "moment_force": turning,
        "largest_force": largest,
        "grain_angle": angle,
        "utilization": use,
        "joint_shear": inside,
        "joint_shear_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moment joint of timber members with a group of dowels",
        version="1.0.0",
        summary="Force on the worst fastener of a circular or rectangular group under a moment with shear and axial force, its angle to the grain, and the high shear in the timber inside the joint.",
        keywords=(
            "moment connection",
            "moment-resisting joint",
            "dowel circle",
            "bolt group",
            "portal frame corner",
            "knee joint",
            "抗弯节点",
            "销群",
            "圆形布置",
            "框架节点",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "pattern",
                "circle: one or two rings. rectangle: a full grid of rows and columns.",
                kind="choice",
                choices=("circle", "rectangle"),
            ),
            Param(
                "moment",
                "Design moment in the middle of the group.",
                unit="kN*m",
                symbol="M_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear",
                "Design shear force of the member, across its axis.",
                unit="kN",
                symbol="V_d",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Design axial force of the member.",
                unit="kN",
                symbol="N_d",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "ring_radius",
                "Radius of the outer ring.",
                unit="mm",
                symbol="r_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("ring_count", "Fasteners in the outer ring.", symbol="n_1", required=False, hard_min=1.0, whole=True),
            Param(
                "inner_radius",
                "Radius of the inner ring.",
                unit="mm",
                symbol="r_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_count", "Fasteners in the inner ring.", symbol="n_2", required=False, hard_min=1.0, whole=True
            ),
            Param(
                "columns",
                "Fasteners along the axis of the member.",
                symbol="n_x",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=30.0,
            ),
            Param(
                "column_spacing",
                "Their spacing.",
                unit="mm",
                symbol="a_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rows",
                "Fasteners across the axis.",
                symbol="n_y",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=30.0,
            ),
            Param(
                "row_spacing",
                "Their spacing.",
                unit="mm",
                symbol="a_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastener_capacity",
                "Design capacity of one fastener over all its shear planes, at the angle found here.",
                unit="kN",
                symbol="F_Rd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the timber for the shear in the joint, for two outer members their sum.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the member.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fasteners", "Number of fasteners.", "1", "n"),
            Output("polar_sum", "Sum of the squared distances.", "mm**2", "I_p"),
            Output("moment_force", "Largest force on a fastener from the moment.", "kN", "F_M"),
            Output("largest_force", "Largest force on a fastener with all actions.", "kN", "F_d"),
            Output("grain_angle", "Angle of that force to the axis of the member.", "deg", "α"),
            Output("utilization", "Utilization of the fastener, 0 without its capacity.", "1", "U"),
            Output("joint_shear", "Shear force in the timber inside the joint.", "kN", "V_j"),
            Output(
                "joint_shear_stress", "Shear stress from it with the full width, 0 without the section.", "MPa", "τ_j"
            ),
        ),
        formulas=(
            "F_M = M_d·r_max/I_p, I_p = Σr_i²",
            "circle: F_d = F_M + √(V_d² + N_d²)/n",
            "rectangle: F_d = √((M_d·y/I_p + N_d/n)² + (M_d·x/I_p + V_d/n)²)",
            "V_j = |V_M - V_d/2|, V_M = M_d·Σ(n_i·r_i)/(π·I_p) (circle)",
            "V_M = M_d·Σ_{x>0}(x)/I_p (rectangle), τ_j = 1.5·V_j/(b·h)",
        ),
        assumptions=(
            "The members are stiff against the fasteners, so each force grows with the distance from the middle and stands square to the radius.",
            "All fasteners are alike and slip the same in all directions.",
            "On a circle a fastener stands at the worst place.",
        ),
        limitations=(
            "The capacity of a fastener depends on the angle to the grain in both members. Check the angle in the other member too, where it is turned by the angle between the members.",
            "For the shear stress in the timber divide the width by its factor for cracks where your code asks for it, and hold it against the shear strength with mechanical/J-6404.",
            "Spacing and distances to the edges, splitting and block shear need their own checks.",
            "With a circle and no shear or axial force every direction occurs on the ring; the angle is then given as 90°, the worst for bolts.",
        ),
        sources=(
            TIMBER_STATICS,
            en1995("8.1.2, 8.1.4", "General rules for joints with several fasteners."),
        ),
        related=(
            "mechanical/J-7206",
            "mechanical/J-7207",
            "mechanical/J-7212",
            "mechanical/J-6404",
        ),
        formula=_formula,
    )
)
