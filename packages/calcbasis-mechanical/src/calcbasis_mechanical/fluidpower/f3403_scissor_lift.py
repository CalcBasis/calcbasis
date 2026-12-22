"""mechanical/F-3403 — cylinder force of a scissor lift."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3403"

G = 9.80665

SCISSOR = Source(
    title="CalcBasis derivation: virtual work of a scissor lift",
    license_status="own_derivation",
    note="Work of the cylinder equals the lifting work: F·dl = W·dh, with the length of the cylinder from the "
    "coordinates of its two eyes.",
)


def _formula(v, ctx):
    arm, stages, height = v["arm_length"], v["stage_count"], v["platform_height"]
    a, b = v["fixed_side_offset"], v["sliding_side_offset"]
    sine = height / (stages * arm)
    if sine >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {stages:g} stage(s) of this length reach less than {stages * arm:.4g} mm. No result is returned.",
            hint="Give the height between the lower and upper hinges, or more stages.",
        )
    if max(a, b) > arm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the eyes of the cylinder must lie on the arms. No result is returned.",
            hint="Measure both offsets along the arm from its lower end.",
        )
    cosine = math.sqrt(1.0 - sine**2)
    across, up = arm - a - b, b - a
    length = math.hypot(across * cosine, up * sine)
    # dl/dθ = sinθ·cosθ·(up² − across²)/l and dh/dθ = n·L·cosθ
    lever = up**2 - across**2
    if abs(lever) < 1e-9 * arm**2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a cylinder between these two points keeps its length while the lift moves. No result is returned.",
            hint="Move one of the eyes along its arm.",
        )
    weight = G * (v["load_mass"] + v["arm_mass"] / 2.0) / 1000.0
    ratio = stages * arm * length / (sine * lever)
    total = weight * ratio
    out = {
        "cylinder_force": total / v["cylinder_count"],
        "force_ratio": abs(ratio),
        "cylinder_length": length,
        "arm_angle": math.degrees(math.asin(sine)),
        "lifted_weight": weight,
    }
    if v["platform_speed"] is not None:
        out["cylinder_speed"] = v["platform_speed"] / abs(ratio)
    if sine < math.sin(math.radians(5.0)):
        ctx.warn("very_flat", "The arms lie below 5 degrees: the force grows without limit as the lift gets flat.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scissor lift: hydraulic cylinder force at any height",
        version="1.0.0",
        summary=(
            "Force of the cylinder of a scissor lift with one or more stages at a given height, for a cylinder "
            "between the feet or between any two points of the lowest pair of arms, with its length and speed."
        ),
        keywords=(
            "scissor lift",
            "scissor table cylinder force",
            "lifting table",
            "virtual work lift",
            "剪叉升降台",
            "剪叉式升降平台油缸推力",
            "升降台油缸",
            "剪式举升机",
            "剪叉机构",
        ),
        inputs=(
            positive("load_mass", "Load with the platform.", "kg", "m"),
            positive("arm_length", "Length of an arm between its end hinges.", "mm", "L"),
            positive("platform_height", "Height of the upper hinges above the lower ones at this moment.", "mm", "h"),
            Param(
                "stage_count",
                "Pairs of arms above each other.",
                symbol="n",
                required=False,
                default=1,
                default_reason="single scissor",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "fixed_side_offset",
                "Eye of the cylinder on the arm that starts at the fixed foot, measured along this arm from its foot.",
                unit="mm",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="eye at the foot",
                hard_min=0.0,
            ),
            Param(
                "sliding_side_offset",
                "Other eye, on the arm that starts at the sliding foot, measured along that arm from its foot.",
                unit="mm",
                symbol="b",
                required=False,
                default=0.0,
                default_reason="eye at the foot",
                hard_min=0.0,
            ),
            Param(
                "arm_mass",
                "Mass of all arms together.",
                unit="kg",
                symbol="m_A",
                required=False,
                default=0.0,
                default_reason="weight of the arms left out",
                hard_min=0.0,
            ),
            Param(
                "cylinder_count",
                "Cylinders side by side.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
            ),
            positive("platform_speed", "Speed of the platform at this height.", "mm/s", "v_h", required=False),
        ),
        outputs=(
            Output(
                "cylinder_force", "Force of one cylinder: positive when it pushes, negative when it pulls.", "kN", "F"
            ),
            Output("force_ratio", "Force of all cylinders over the lifted weight.", "1", "i"),
            Output("cylinder_length", "Distance of the two eyes.", "mm", "l"),
            Output("cylinder_speed", "Speed of the cylinder.", "mm/s", "v_Z"),
            Output("arm_angle", "Angle of the arms above the horizontal.", "deg", "θ"),
            Output("lifted_weight", "Weight that is lifted, with half of the arms.", "kN", "W", intermediate=True),
        ),
        formulas=(
            "θ = arcsin[h/(n·L)]",
            "W = g·(m + m_A/2)",
            "l = √{[(L − a − b)·cos θ]² + [(b − a)·sin θ]²}",
            "F = W·n·L·l/{z·sin θ·[(b − a)² − (L − a − b)²]}",
            "i = z·|F|/W, v_Z = v_h/i",
        ),
        assumptions=(
            ("The load is lifted slowly and without friction in hinges and rollers."),
            ("The arms are straight, equal and hinged in the middle; the cylinder acts on the lowest pair."),
        ),
        limitations=(
            ("Check the lowest position: the force is largest there."),
            (
                "Friction and the weight of the cylinder add to the force. Bending of the arms and tilting of the "
                "lift are not checked."
            ),
        ),
        sources=(SCISSOR,),
        related=(
            "mechanical/F-3401",
            "mechanical/F-8001",
            "mechanical/F-3002",
            "mechanical/F-2017",
        ),
        formula=_formula,
    )
)
