"""mechanical/K-8106 — crosshead and side plates of a hook block."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-8106"


def _formula(v, ctx):
    span, mean = v["plate_distance"], v["bearing_diameter"]
    hole, width, depth = v["hole_diameter"], v["head_width"], v["head_depth"]
    pin, plate = v["pin_diameter"], v["plate_thickness"]
    if hole >= width or mean / math.pi >= span / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole or the bearing does not fit on the crosshead.",
            hint="The crosshead must be wider than its hole, and the bearing smaller than the plate distance.",
        )
    if pin >= v["plate_width"] or v["edge_distance"] <= pin / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pin hole cuts through the side plate.",
            hint="Check plate width, edge distance and pin diameter.",
        )
    force = v["load_factor"] * v["load_mass"] * GRAVITY
    half = force * 500.0  # N at each end
    moment = half * (span / 2.0 - mean / math.pi)
    modulus = (width - hole) * depth**2 / 6.0
    end = half * v["pin_lever"]
    bending = 32.0 * end / (math.pi * pin**3)
    shear = 4.0 * half / (math.pi * pin**2)
    return {
        "hook_force": force,
        "head_moment": moment / 1e6,
        "head_stress": moment / modulus,
        "pin_bending": bending,
        "pin_shear": shear,
        "pin_stress": math.sqrt(bending**2 + 3.0 * shear**2),
        "plate_pressure": half / (pin * plate),
        "plate_tension": half / ((v["plate_width"] - pin) * plate),
        "plate_shear": half / (2.0 * (v["edge_distance"] - pin / 2.0) * plate),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hook block: crosshead, its pins and side plates",
        version="1.0.0",
        summary="Bending of the crosshead that carries a hook, bending and shear of its end pins, and pressure, tension and edge shear of the side plates of the hook block.",
        keywords=(
            "hook block crosshead bending",
            "hook trunnion side plate stress",
            "bottom block side plate net section",
            "吊钩横梁 弯曲应力",
            "吊钩组 夹板 拉板 强度",
            "吊钩横梁 轴颈 挤压",
        ),
        inputs=(
            positive("load_mass", "Mass on the hook.", "t", "m_Q"),
            positive(
                "load_factor", "Dynamic factor on the load.", None, "φ", default=1.0, default_reason="load at rest"
            ),
            positive("plate_distance", "Distance between the middles of the side plates.", "mm", "l"),
            positive("bearing_diameter", "Mean diameter of the thrust bearing below the hook nut.", "mm", "d_m"),
            positive("head_width", "Width of the crosshead in the middle.", "mm", "b"),
            positive("head_depth", "Height of the crosshead in the middle.", "mm", "h"),
            positive("hole_diameter", "Hole for the hook shank.", "mm", "d_o"),
            positive("pin_diameter", "Diameter of the end pins of the crosshead.", "mm", "d"),
            positive("pin_lever", "Middle of the side plate from the shoulder of the pin.", "mm", "c"),
            positive("plate_thickness", "Thickness of a side plate, with its doubler.", "mm", "t"),
            positive("plate_width", "Width of a side plate at the pin.", "mm", "B"),
            positive("edge_distance", "Middle of the pin to the end of the side plate.", "mm", "e"),
        ),
        outputs=(
            Output("hook_force", "Force on the hook.", "kN", "F"),
            Output("head_moment", "Moment in the middle of the crosshead.", "kN*m", "M"),
            Output("head_stress", "Bending stress beside the hole.", "MPa", "σ_1"),
            Output("pin_bending", "Bending stress in the end pin.", "MPa", "σ_2"),
            Output("pin_shear", "Mean shear stress in the end pin.", "MPa", "τ_2"),
            Output("pin_stress", "Both together.", "MPa", "σ_v"),
            Output("plate_pressure", "Pressure between pin and plate.", "MPa", "p"),
            Output("plate_tension", "Tension in the plate beside the hole.", "MPa", "σ_3"),
            Output("plate_shear", "Shear stress in the plate below the pin.", "MPa", "τ_3"),
        ),
        formulas=(
            "F = φ·m_Q·g, M = F/2·(l/2 − d_m/π)",
            "σ_1 = 6·M/[(b − d_o)·h²]",
            "σ_2 = 16·F·c/(π·d³), τ_2 = 2·F/(π·d²), σ_v = √(σ_2² + 3·τ_2²)",
            "p = F/(2·d·t), σ_3 = F/[2·(B − d)·t], τ_3 = F/[4·(e − d/2)·t]",
        ),
        assumptions=(
            "The bearing presses evenly along its mean circle. Half of this circle has its center at d_m/π from the middle.",
            "Both side plates carry the same load.",
        ),
        limitations=(
            "The stress at the edge of a hole is two to three times the mean value. This matters for fatigue.",
            "A tilted hook puts more load on one plate.",
            "The hook, its nut and the sheave pin have their own pages or need their own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-1213", "mechanical/M-6405", "mechanical/K-7105", "mechanical/K-2010"),
        formula=_formula,
    )
)
