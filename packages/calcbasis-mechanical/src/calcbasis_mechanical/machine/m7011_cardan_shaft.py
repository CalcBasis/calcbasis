"""mechanical/M-7011 — shaft with two universal joints: remaining speed variation and critical speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._coupling import UNIVERSAL_JOINT, angle, largest_acceleration, omega
from ._drive import positive
from ._vibration import ELASTIC_MODULUS, NEAR

CALC_ID = "mechanical/M-7011"


def _angles(v):
    offset, first, second = v["parallel_offset"], v["first_angle"], v["second_angle"]
    if offset is not None:
        if first is not None or second is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: parallel_offset is given together with a joint angle.",
                hint="For parallel shafts give parallel_offset, otherwise both joint angles.",
            )
        if offset >= v["joint_distance"] * math.sin(math.radians(80.0)):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an offset of {offset:g} mm is too large for this shaft.",
                hint="The joint angle has to stay below 80°; use a longer shaft or a smaller offset.",
            )
        return (math.asin(offset / v["joint_distance"]),) * 2
    if first is None or second is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the joint angles are not known.",
            hint="Give first_angle and second_angle, or parallel_offset for parallel shafts.",
        )
    return math.radians(first), math.radians(second)


def _formula(v, ctx):
    one, two = _angles(v)
    phase, turn = math.radians(v["phase_error"]), omega(v["speed"])
    a, b = math.cos(one), math.cos(two)
    x = ((a - b) ** 2 * math.cos(phase) ** 2 + (1.0 - a * b) ** 2 * math.sin(phase) ** 2) / (a * b)
    spread = math.sqrt(x * (x + 4.0))
    top = 1.0 + (x + spread) / 2.0
    out = {
        "first_joint_angle": math.degrees(one),
        "second_joint_angle": math.degrees(two),
        "equivalent_angle": math.degrees(math.atan(math.sqrt((top - 1.0) * (top + 1.0)))),
        "nonuniformity": spread,
        "maximum_speed": v["speed"] * top,
        "minimum_speed": v["speed"] / top,
        "output_acceleration": turn**2 * largest_acceleration(1.0 / top)[0],
        "shaft_nonuniformity": math.tan(one) * math.sin(one),
        "shaft_acceleration": turn**2 * largest_acceleration(a)[0],
    }
    outer, bore = v["shaft_diameter"], v["shaft_bore"]
    if outer is not None:
        if bore >= outer:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bore is not smaller than the shaft.",
                hint="Give the inside diameter of the tube, or 0 for a solid shaft.",
            )
        gyration = math.sqrt(outer**2 + bore**2) / 4000.0
        wave = math.sqrt(v["elastic_modulus"] * 1e6 / v["density"])
        critical = 30.0 * math.pi * wave * gyration / (v["joint_distance"] / 1000.0) ** 2
        out["critical_speed"] = critical
        out["speed_ratio"] = v["speed"] / critical
        if out["speed_ratio"] >= 1.0 - NEAR - 1e-9:
            ctx.warn(
                "near_critical_speed", "The shaft runs near or above its critical speed. Use a wider or shorter tube."
            )
    elif bore > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: shaft_bore is given without shaft_diameter.",
            hint="Give the outside diameter of the tube too.",
        )
    if phase > 0.0 and one > 0.0:
        ctx.warn("forks_out_of_phase", "The forks of the middle shaft are out of phase, so the joints do not cancel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft with two universal joints: constant speed condition and critical speed",
        version="1.0.0",
        summary="Speed variation left behind two universal joints with unequal angles or wrong fork phase, the vibration of the "
        "middle shaft and its critical speed.",
        keywords=(
            "cardan shaft",
            "propeller shaft",
            "double universal joint",
            "constant velocity condition",
            "driveshaft critical speed",
            "equivalent joint angle",
            "双万向节",
            "传动轴",
            "等速条件",
            "传动轴临界转速",
        ),
        inputs=(
            positive("speed", "Speed of the driving shaft.", "rpm", "n"),
            angle("first_angle", "Angle at the first joint.", "β_1", required=False),
            angle("second_angle", "Angle at the second joint.", "β_2", required=False),
            Param(
                "parallel_offset",
                "Distance between parallel driving and driven shafts, in place of the angles.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),
            positive("joint_distance", "Distance between the centres of the two joints.", "mm", "L"),
            Param(
                "phase_error",
                "Angle by which the forks of the middle shaft are turned from the right position. The position is right if both "
                "of them lie in the plane of their joint at the same time.",
                unit="deg",
                symbol="ζ",
                default=0.0,
                default_reason="forks in phase",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("shaft_diameter", "Outside diameter of the middle shaft.", "mm", "D", required=False),
            Param(
                "shaft_bore",
                "Inside diameter of the middle shaft.",
                unit="mm",
                symbol="d",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            ELASTIC_MODULUS,
            Param(
                "density",
                "Density of the shaft.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("nonuniformity", "Speed range of the driven shaft over the driving speed.", "1", "U"),
            Output("equivalent_angle", "Angle of a single joint with the same speed variation.", "deg", "β_e"),
            Output("maximum_speed", "Highest speed of the driven shaft.", "rpm", "n_max"),
            Output("minimum_speed", "Lowest speed of the driven shaft.", "rpm", "n_min"),
            Output("output_acceleration", "Largest angular acceleration of the driven shaft.", "rad/s**2", "ε_3"),
            Output("shaft_nonuniformity", "Speed range of the middle shaft over the driving speed.", "1", "U_2"),
            Output("shaft_acceleration", "Largest angular acceleration of the middle shaft.", "rad/s**2", "ε_2"),
            Output("critical_speed", "First critical speed of the middle shaft.", "rpm", "n_c"),
            Output("speed_ratio", "Speed over critical speed.", "1", "n/n_c"),
            Output("first_joint_angle", "Angle at the first joint.", "deg", "β_a"),
            Output("second_joint_angle", "Angle at the second joint.", "deg", "β_b"),
        ),
        formulas=(
            "constant speed: β_1 = β_2 and ζ = 0; parallel shafts: sin β_1 = sin β_2 = e/L",
            "X = ((cos β_1 − cos β_2)²·cos² ζ + (1 − cos β_1·cos β_2)²·sin² ζ)/(cos β_1·cos β_2)",
            "U = √(X·(X + 4)), k = 1 + (X + U)/2, n_max = k·n, n_min = n/k",
            "cos β_e = 1/k, ε_3 = largest acceleration behind a joint with β_e, see M-7010",
            "U_2 = tan β_1·sin β_1, ε_2 = largest acceleration behind a joint with β_1",
            "n_c = (30·π/L²)·√(E/ρ)·√(D² + d²)/4",
        ),
        assumptions=(
            "The middle shaft is stiff in torsion and turns freely in the joints.",
            "For the critical speed it is a uniform tube, hinged at both joints. Slip joint and end pieces are not counted.",
        ),
        limitations=(
            "Slip joints, soft bearings and imbalance lower the critical speed. Keep a clear distance from it.",
            "The middle shaft still speeds up and slows down twice per turn, also if the driven shaft runs evenly.",
        ),
        sources=(UNIVERSAL_JOINT,),
        related=("mechanical/M-7010", "mechanical/M-2107", "mechanical/M-7001"),
        formula=_formula,
    )
)
