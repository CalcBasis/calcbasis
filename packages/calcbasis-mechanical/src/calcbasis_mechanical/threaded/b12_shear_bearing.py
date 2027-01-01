"""mechanical/B-12 — one bolt loaded across its axis: shear in the bolt and bearing on the hole wall."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS


def _reject(problem: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"mechanical/B-12 does not apply to these inputs: {problem}. No result is returned.",
        hint=hint,
        details={"violations": [problem]},
    )


def _formula(v, ctx):
    force, d, planes = v["shear_force"], v["nominal_diameter"], v["shear_planes"]
    if planes != round(planes):
        raise _reject("shear_planes is not a whole number", "Use 1 for single shear, 2 for double shear.")
    if v["threads_in_shear_plane"] == "yes":
        if v["stress_area"] is None:
            raise _reject(
                "the threads are in the shear plane but stress_area is missing",
                "Give stress_area (from mechanical/B-01); the threaded section is smaller than the shank.",
            )
        area_one = v["stress_area"]
        if area_one > math.pi * d**2 / 4.0:
            raise _reject(
                "stress_area is larger than the shank area π·d²/4",
                "The stress area of a thread is always smaller than the area of the nominal diameter. "
                "Take it from mechanical/B-01.",
            )
    else:
        area_one = math.pi * d**2 / 4.0
        if v["stress_area"] is not None:
            ctx.warn(
                "stress_area_not_used",
                "stress_area was given but the threads are stated to be outside the shear plane, so the shank "
                "area π·d²/4 is used.",
            )
    shear_area = planes * area_one
    bearing_area = d * v["bearing_thickness"]
    out = {
        "shear_stress": force / shear_area,
        "bearing_stress": force / bearing_area,
        "shear_area": shear_area,
        "bearing_area": bearing_area,
    }
    for name, stress in (("shear", out["shear_stress"]), ("bearing", out["bearing_stress"])):
        allowable = v[f"allowable_{name}_stress"]
        if allowable is not None:
            out[f"{name}_utilization"] = stress / allowable
            if out[f"{name}_utilization"] > 1.0:
                ctx.warn(
                    f"allowable_{name}_exceeded",
                    f"The {name} stress is {out[f'{name}_utilization']:.2f} times the allowable {name} stress given.",
                )
    ctx.warn(
        "friction_not_counted",
        "The whole force is assumed to pass through the bolt in shear. In a preloaded joint, friction between "
        "the plates carries load before the bolt bears on the hole; a slip-resistant joint is a different check.",
    )
    return out


register(
    Calculation(
        id="mechanical/B-12",
        name="Bolt in shear and bearing on the hole wall",
        version="1.1.0",
        summary=(
            "Nominal stresses for one bolt loaded across its axis: average shear stress in the bolt (single or "
            "multiple shear, on the shank or on the threaded section) and average bearing stress between bolt "
            "and hole wall, with utilizations if allowable stresses are given. For a bolt group, first find the "
            "force on the most loaded bolt. Not a slip-resistance check, not a code check, and plate tear-out "
            "and net-section failure are not covered."
        ),
        keywords=(
            "bolt shear",
            "single shear",
            "double shear",
            "bearing stress",
            "hole bearing",
            "shear joint",
            "螺栓受剪",
            "剪切",
            "双剪",
            "孔壁承压",
            "挤压应力",
        ),
        inputs=(
            Param(
                "shear_force",
                "Force on this bolt perpendicular to its axis.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_diameter",
                "Nominal bolt diameter d (shank diameter of a standard bolt).",
                unit="mm",
                symbol="d",
                hard_min=1.0,
                hard_max=300.0,
                metric_thread=True,
            ),
            Param(
                "shear_planes",
                "Number of planes on which the bolt is sheared: 1 for a lap joint of two plates (single shear), "
                "2 when a middle plate is held between two outer plates (double shear). No default: it changes "
                "the result by its full factor.",
                symbol="n",
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "threads_in_shear_plane",
                "yes: a shear plane passes through the threaded part, so the stress area is used. no: all shear "
                "planes pass through the plain shank. No default: it depends on the bolt length and grip.",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "stress_area",
                "Tensile stress area A_s of the thread (from mechanical/B-01). Required when "
                "threads_in_shear_plane is yes.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_thickness",
                "Plate thickness t that bears against the bolt in one direction: the thinner side of the joint "
                "(for double shear, the smaller of the middle plate and the sum of the two outer plates).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_shear_stress",
                "Allowable shear stress of the bolt. Optional and without default: it depends on the bolt "
                "material and the design code.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_bearing_stress",
                "Allowable bearing stress of the weaker of plate and bolt. Optional and without default.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_stress", "Average shear stress in the bolt.", "MPa", "τ"),
            Output("bearing_stress", "Average bearing stress on the projected area d · t.", "MPa", "σ_b"),
            Output("shear_utilization", "shear_stress / allowable_shear_stress (only when it is given).", "1"),
            Output("bearing_utilization", "bearing_stress / allowable_bearing_stress (only when it is given).", "1"),
            Output("shear_area", "Total sheared area n · A.", "mm**2"),
            Output("bearing_area", "Projected bearing area d · t.", "mm**2"),
        ),
        formulas=(
            "A = π · d² / 4 (shank) or A = A_s (threads in the shear plane)",
            "τ = F / (n · A)",
            "σ_b = F / (d · t)",
        ),
        assumptions=(
            "The force is shared equally by the shear planes and the shear stress is uniform over the section.",
            "The bearing pressure is uniform over the projected area d · t.",
            "The bolt fits the hole closely enough to bear; bending of the bolt is neglected (thin plates, "
            "no gap between them).",
        ),
        limitations=(
            "Friction between the clamped plates is ignored; slip-resistant (friction-grip) joints need a "
            "different check.",
            "Plate failure modes other than bearing (edge tear-out, net-section tension, block shear) are not checked.",
            "No combined tension and shear, no fatigue, and no design-code factors.",
        ),
        sources=(MACHINE_DESIGN_TEXTS,),
        related=("mechanical/B-01", "mechanical/B-10"),
        formula=_formula,
    )
)
