"""mechanical/F-3113 — strength of a piston rod and its thread."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-3113"

STRESS_AREA = Source(
    title="Tensile stress area of metric threads, A_s = π/4·(d − 0.9382·P)²",
    license_status="own_derivation",
    note="The mean of pitch and minor diameter of the 60° metric profile; the same factor is used and sourced in "
    "mechanical/P-225.",
)


def _formula(v, ctx):
    diameter, pitch = v["thread_diameter"], v["thread_pitch"]
    if (diameter is None) != (pitch is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the thread diameter together with its pitch.",
            hint="For M42x2 the diameter is 42 mm and the pitch 2 mm.",
        )
    force, strength = 1000.0 * v["load"], v["yield_strength"]
    if v["rod_bore"] >= v["rod_diameter"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bore of the rod must be smaller than its diameter. No result is returned.",
            hint="Check that the two diameters were not swapped.",
        )
    body = math.pi * (v["rod_diameter"] ** 2 - v["rod_bore"] ** 2) / 4.0
    out = {"rod_stress": force / body}
    governing = out["rod_stress"]
    if diameter is not None:
        core = diameter - 0.9382 * pitch
        if core <= v["rod_bore"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the thread leaves no metal around the bore of the rod. No result is returned.",
                hint="Check the thread, its pitch and the bore of the rod.",
            )
        area = math.pi * (core**2 - v["rod_bore"] ** 2) / 4.0
        out["thread_stress_area"] = area
        out["thread_stress"] = force / area
        governing = max(governing, out["thread_stress"])
    out["safety_factor"] = strength / governing
    out["allowable_load"] = v["load"] * out["safety_factor"] / v["required_safety_factor"]
    if out["safety_factor"] < v["required_safety_factor"]:
        ctx.warn(
            "rod_overloaded",
            f"The safety factor against yield is {out['safety_factor']:.2f}, below the required "
            f"{v['required_safety_factor']:g}.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston rod strength with thread",
        version="1.0.0",
        summary=(
            "Stress in a solid or hollow piston rod and in the thread at its end under a pulling or pushing force, "
            "with the safety factor against yield and the load that keeps the one you want."
        ),
        keywords=(
            "piston rod strength",
            "rod stress",
            "rod end thread",
            "tensile stress area",
            "pull force",
            "活塞杆强度",
            "杆端螺纹",
            "活塞杆拉应力",
            "螺纹强度",
            "油缸拉力",
        ),
        inputs=(
            positive("load", "Largest force in the rod.", "kN", "F"),
            positive("rod_diameter", "Diameter of the rod.", "mm", "d"),
            Param(
                "rod_bore",
                "Bore of a hollow rod; 0 for a solid one.",
                unit="mm",
                symbol="d_i",
                required=False,
                default=0.0,
                default_reason="solid rod",
                hard_min=0.0,
            ),
            positive("yield_strength", "Yield strength of the rod steel.", "MPa", "R_e"),
            positive(
                "thread_diameter",
                "Nominal diameter of the metric thread that carries the force.",
                "mm",
                "d_t",
                required=False,
                metric_thread=True,
                thread_pitch_input="thread_pitch",
            ),
            positive("thread_pitch", "Pitch of the thread.", "mm", "P", required=False),
            Param(
                "required_safety_factor",
                "Safety factor wanted against yield.",
                symbol="S_req",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("safety_factor", "Safety factor against yield at the weakest place.", "1", "S"),
            Output("allowable_load", "Load that keeps the wanted safety factor.", "kN", "F_all"),
            Output("rod_stress", "Stress in the rod.", "MPa", "σ_r"),
            Output("thread_stress", "Stress in the thread.", "MPa", "σ_t"),
            Output("thread_stress_area", "Stress area of the thread.", "mm**2", "A_s", True),
        ),
        formulas=(
            "σ_r = 4·F/(π·(d² − d_i²))",
            "A_s = π/4·((d_t − 0.9382·P)² − d_i²)",
            "σ_t = F/A_s",
            "S = R_e/max(σ_r, σ_t)",
            "F_all = F·S/S_req",
        ),
        assumptions=("Central force, spread evenly over the section; metric thread with a 60° profile.",),
        limitations=(
            "Fatigue, the notch at the end of the thread, tightening and bending are not included.",
            "A rod that pushes also has to be checked for buckling, mechanical/F-3202.",
            "If the rod pushes on a shoulder, the thread does not carry that force; leave it out then.",
        ),
        sources=(MECHANICS, STRESS_AREA),
        related=("mechanical/F-3202", "mechanical/F-3002", "mechanical/P-225"),
        formula=_formula,
    )
)
