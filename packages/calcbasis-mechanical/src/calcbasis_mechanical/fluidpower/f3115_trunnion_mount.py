"""mechanical/F-3115 — trunnions of a cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-3115"

TRUNNION = Source(
    title="CalcBasis derivation: two short round cantilevers that share the cylinder force",
    license_status="own_derivation",
    note="The bearing presses evenly over its width, so the force acts in its middle. The highest shear stress in a round "
    "section, 4/3 of the mean, lies where the bending stress is zero.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("cylinder_force", "pressure"), "Force of the cylinder, or its pressure and bore.")
    if given == "pressure":
        if v["bore_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure needs the bore_diameter.",
                hint="Or give cylinder_force directly.",
            )
        force = v["pressure"] / 10.0 * math.pi / 4.0 * v["bore_diameter"] ** 2
    else:
        force = 1000.0 * v["cylinder_force"]
    pin, width = v["trunnion_diameter"], v["bearing_width"]
    each = force / 2.0
    arm = v["gap"] + width / 2.0
    moment = each * arm
    bending = 32.0 * moment / (math.pi * pin**3)
    out = {
        "trunnion_force": each / 1000.0,
        "bending_stress": bending,
        "shear_stress": 4.0 / 3.0 * each / (math.pi / 4.0 * pin**2),
        "bearing_pressure": each / (pin * width),
        "bending_moment": moment / 1000.0,
    }
    if v["allowable_stress"] is not None:
        limit = v["allowable_stress"]
        out["needed_diameter"] = max(
            (32.0 * moment / (math.pi * limit)) ** (1.0 / 3.0),
            math.sqrt(4.0 / 3.0 * each * math.sqrt(3.0) * 4.0 / (math.pi * limit)),
        )
        out["utilisation"] = max(bending, math.sqrt(3.0) * out["shear_stress"]) / limit
        if out["utilisation"] > 1.0:
            ctx.warn("trunnion_overloaded", "The stress in the trunnions is above the allowed one.")
    if v["allowable_bearing"] is not None and out["bearing_pressure"] > v["allowable_bearing"]:
        ctx.warn("bearing_overloaded", "The pressure in the bearings is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Trunnion mount of a hydraulic cylinder: bending, shear and bearing pressure",
        version="1.0.0",
        summary=(
            "Bending and shear stress in the two trunnions of a hydraulic cylinder, the pressure in their "
            "bearings, and the trunnion diameter an allowed stress needs."
        ),
        keywords=(
            "trunnion mount",
            "trunnion cylinder strength",
            "trunnion pin bending",
            "trunnion bearing pressure",
            "cylinder trunnion diameter",
            "耳轴强度",
            "中间耳轴",
            "耳轴弯曲应力",
            "耳轴直径",
            "铰轴 液压缸",
        ),
        inputs=(
            positive("cylinder_force", "Largest force of the cylinder, pushing or pulling.", "kN", "F", required=False),
            positive("pressure", "Pressure, instead of the force.", "bar", "p", required=False),
            positive("bore_diameter", "Bore of the cylinder, with the pressure.", "mm", "D", required=False),
            positive("trunnion_diameter", "Diameter of the trunnions.", "mm", "d_T"),
            positive("bearing_width", "Width over which one bearing carries.", "mm", "b"),
            Param(
                "gap",
                "Gap between the shoulder of the trunnion and the bearing.",
                unit="mm",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="bearing next to the shoulder",
                hard_min=0.0,
            ),
            positive(
                "allowable_stress",
                "Allowed stress of the trunnions, fatigue and notch included.",
                "MPa",
                "σ_all",
                required=False,
            ),
            positive("allowable_bearing", "Allowed pressure of the bearings.", "MPa", "p_all", required=False),
        ),
        outputs=(
            Output("bending_stress", "Bending stress at the shoulder.", "MPa", "σ_b"),
            Output("shear_stress", "Highest shear stress.", "MPa", "τ"),
            Output("bearing_pressure", "Pressure in the bearings.", "MPa", "p_L"),
            Output("needed_diameter", "Smallest trunnion diameter for the allowed stress.", "mm", "d_min"),
            Output("utilisation", "Stress over the allowed one.", "1", "U"),
            Output("trunnion_force", "Force on one trunnion.", "kN", "F_T"),
            Output("bending_moment", "Bending moment at the shoulder.", "N*m", "M"),
        ),
        formulas=(
            "F_T = F/2, with F = p·π·D²/4 from the pressure",
            "M = F_T·(a + b/2)",
            "σ_b = 32·M/(π·d_T³)",
            "τ = 4/3·4·F_T/(π·d_T²)",
            "p_L = F_T/(d_T·b)",
            "U = max(σ_b, √3·τ)/σ_all",
            "d_min = max{[32·M/(π·σ_all)]^(1/3), √[16·√3·F_T/(3·π·σ_all)]}",
        ),
        assumptions=(
            ("Both trunnions carry the same, and the bearings are stiff and in line."),
            ("The trunnions are solid."),
        ),
        limitations=(
            ("A skew or worn bearing moves the force outward and raises the bending stress."),
            (
                "The weld or shrink fit of the trunnion ring on the barrel and the stress it brings into the "
                "barrel need their own check."
            ),
            ("Pins through an eye are in mechanical/B-704, the eye itself in mechanical/B-705."),
        ),
        sources=(TRUNNION,),
        related=(
            "mechanical/F-3002",
            "mechanical/F-3401",
            "mechanical/B-704",
            "mechanical/B-705",
        ),
        formula=_formula,
    )
)
