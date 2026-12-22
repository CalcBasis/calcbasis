"""mechanical/M-7109 — jaw clutch: pressure, bending and axial force of the jaws."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-7109"

JAWS = Source(
    title="Jaws of a clutch as short cantilevers",
    license_status="own_derivation",
    note="The torque acts as a force at the mean diameter, half way up the jaws. Each jaw is a cantilever of rectangular "
    "section. On a sloping flank the axial force is that of a wedge with friction.",
)


def _formula(v, ctx):
    outer, inner = v["outer_diameter"], v["inner_diameter"]
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner diameter of {inner:g} mm is not smaller than the outer one of {outer:g} mm.",
            hint="Give the outer and inner diameter of the ring of jaws.",
        )
    mean, width, height, root = (outer + inner) / 2.0, (outer - inner) / 2.0, v["jaw_height"], v["root_thickness"]
    if v["jaws"] * root >= math.pi * mean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {v['jaws']} jaws of {root:g} mm do not fit on the mean diameter of {mean:g} mm.",
            hint="The jaws and the gaps for the other half have to share the circumference π·d_m.",
        )
    total = 2000.0 * v["torque"] * v["service_factor"] / mean
    carrying = v["jaws"] * v["load_share"]
    force = total / carrying
    slope = math.radians(v["flank_angle"])
    grip = math.atan(v["friction_coefficient"])
    slide = math.atan(v["spline_friction"]) if v["spline_friction"] else 0.0
    apart = total * math.tan(slope - grip)
    if abs(apart) < 1e-9 * total:
        apart = 0.0
    shaft = 0.0 if v["shaft_diameter"] is None else 2000.0 * v["torque"] * v["service_factor"] / v["shaft_diameter"]
    drag = math.tan(slide) * shaft
    bending = 6.0 * force * height / 2.0 / (width * root**2)
    shear = force / (width * root)
    result = {
        "tangential_force": total,
        "jaw_force": force,
        "flank_pressure": force / (width * height),
        "bending_stress": bending,
        "shear_stress": shear,
        "equivalent_stress": math.hypot(bending, math.sqrt(3.0) * shear),
        "holding_force": max(apart - drag, 0.0),
        "disengaging_force": max(drag - apart, 0.0),
        "locking_angle": math.degrees(grip),
        "mean_diameter": mean,
    }
    if result["holding_force"] > 0.0:
        ctx.warn(
            "pushed_apart",
            f"The sloping flanks push the halves apart with {result['holding_force']:.4g} N. The clutch has to be held closed "
            "by a spring or a latch.",
        )
    if height > root:
        ctx.warn(
            "slender_jaw", "The jaws are higher than thick at the root. They bend like beams and share the load badly."
        )
    for name, value, out in (
        ("allowable_pressure", "flank_pressure", "pressure_utilization"),
        ("allowable_stress", "equivalent_stress", "stress_utilization"),
    ):
        if v[name] is not None:
            result[out] = 100.0 * result[value] / v[name]
            if result[value] > v[name] * (1.0 + 1e-9):
                ctx.warn(f"{value}_too_high", f"{result[value]:.4g} MPa is above the allowable {v[name]:g} MPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Jaw clutch strength",
        version="1.0.0",
        summary=(
            "Flank pressure, bending and shear stress of the jaws of a positive clutch, and the axial force that opens it or "
            "holds it closed."
        ),
        keywords=(
            "jaw clutch",
            "dog clutch",
            "claw clutch",
            "positive clutch",
            "牙嵌离合器",
            "牙嵌式离合器",
            "爪式离合器",
        ),
        inputs=(
            positive("torque", "Torque to be carried.", "N*m", "T"),
            positive(
                "service_factor",
                "Factor for shocks.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="torque already includes shocks",
            ),
            positive("outer_diameter", "Outer diameter of the jaws.", "mm", "D_o"),
            positive("inner_diameter", "Inner diameter of the jaws.", "mm", "D_i"),
            Param("jaws", "Number of jaws of one half.", symbol="z", hard_min=1, hard_max=500, whole=True),
            positive("jaw_height", "Height over which the flanks touch.", "mm", "h"),
            positive("root_thickness", "Thickness of a jaw at its root, along the mean circle.", "mm", "s"),
            Param(
                "load_share",
                "Part of the jaws that really carries.",
                symbol="ζ",
                default=1.0,
                default_reason="all jaws carry; use less for coarse work",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flank_angle",
                "Angle between the flank and the axis; zero for straight jaws.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="straight jaws",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient of the flanks.",
                symbol="μ",
                default=0.1,
                default_reason="own choice for oiled steel; check both ends of the range",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "spline_friction",
                "Friction coefficient where the sliding half moves on its shaft.",
                symbol="μ_s",
                default=0.1,
                default_reason="own choice for oiled steel; check both ends of the range",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "shaft_diameter",
                "Mean diameter of the spline or key of the sliding half. Leave out to neglect its friction.",
                "mm",
                "d",
                required=False,
            ),
            positive("allowable_pressure", "Allowable flank pressure.", "MPa", "p_zul", required=False),
            positive("allowable_stress", "Allowable equivalent stress at the root.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("flank_pressure", "Mean pressure on the flanks.", "MPa", "p"),
            Output("pressure_utilization", "Flank pressure over the allowable one.", "percent", "U_p"),
            Output("equivalent_stress", "Equivalent stress at the root.", "MPa", "σ_v"),
            Output("stress_utilization", "Equivalent stress over the allowable one.", "percent", "U_σ"),
            Output("bending_stress", "Bending stress at the root.", "MPa", "σ_b"),
            Output("shear_stress", "Mean shear stress at the root.", "MPa", "τ"),
            Output("tangential_force", "Force of all jaws at the mean diameter.", "N", "F_t"),
            Output("jaw_force", "Force on one carrying jaw.", "N", "F_1"),
            Output(
                "holding_force", "Axial force needed to keep the clutch closed; zero if it stays closed.", "N", "F_h"
            ),
            Output(
                "disengaging_force", "Axial force to pull it open under load; zero if it opens by itself.", "N", "F_d"
            ),
            Output("locking_angle", "Flank angle up to which the flanks alone hold the clutch closed.", "deg", "ρ"),
            Output("mean_diameter", "Mean diameter of the jaws.", "mm", "d_m"),
        ),
        formulas=(
            "d_m = (D_o + D_i)/2, b = (D_o − D_i)/2",
            "F_t = 2·K·T/d_m, F_1 = F_t/(ζ·z)",
            "p = F_1/(b·h), σ_b = 3·F_1·h/(b·s²), τ = F_1/(b·s), σ_v = √(σ_b² + 3·τ²)",
            "F_h = F_t·tan(α − ρ) − 2·μ_s·K·T/d ≥ 0, tan ρ = μ",
            "F_d = F_t·tan(ρ − α) + 2·μ_s·K·T/d ≥ 0",
        ),
        assumptions=("The force acts half way up the jaws, evenly over their width.",),
        limitations=(
            "Notch stress at the root and fatigue are not included.",
            "Shifting while turning gives blows that this calculation does not cover.",
        ),
        sources=(JAWS,),
        related=("mechanical/M-7101", "mechanical/M-7110"),
        formula=_formula,
    )
)
