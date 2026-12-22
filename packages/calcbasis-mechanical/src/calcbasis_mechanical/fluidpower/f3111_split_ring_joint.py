"""mechanical/F-3111 — head held by a split ring in a groove."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import BORE
from ._oil import positive

CALC_ID = "mechanical/F-3111"

RING = Source(
    title="CalcBasis derivation: ring in a groove of the barrel under the pressure force on the head",
    license_status="own_derivation",
    note="Shear and contact pressure of the ring, tension in the barrel at the groove and shear in the wall between groove "
    "and end of the barrel.",
)


def _formula(v, ctx):
    bore, groove, outer = v["bore_diameter"], v["groove_diameter"], v["barrel_outer_diameter"]
    if not bore < groove < outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the groove must lie between the bore and the outer diameter. No result is returned.",
            hint="Give the diameter at the bottom of the groove.",
        )
    force = v["pressure"] / 10.0 * math.pi / 4.0 * bore**2  # N
    out = {
        "pressure_force": force / 1000.0,
        "ring_shear": force / (math.pi * bore * v["ring_width"]),
        "groove_bearing": force / (math.pi / 4.0 * (groove**2 - bore**2)),
        "barrel_stress": force / (math.pi / 4.0 * (outer**2 - groove**2)),
        "land_shear": force / (math.pi * groove * v["land_width"]),
    }
    if v["barrel_yield"] is not None:
        barrel = v["barrel_yield"]
        ring = barrel if v["ring_yield"] is None else v["ring_yield"]
        shear = 1.0 / math.sqrt(3.0)
        out["ring_safety"] = shear * ring / out["ring_shear"]
        out["bearing_safety"] = min(ring, barrel) / out["groove_bearing"]
        out["barrel_safety"] = barrel / out["barrel_stress"]
        out["land_safety"] = shear * barrel / out["land_shear"]
        out["lowest_safety"] = min(out[n] for n in ("ring_safety", "bearing_safety", "barrel_safety", "land_safety"))
        if out["lowest_safety"] < 1.0 - 1e-9:
            ctx.warn("joint_yields", "The joint yields at this pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder head held by a split ring: ring, groove and barrel stress",
        version="1.0.0",
        summary=(
            "Shear and contact pressure of a split ring that holds the head of a hydraulic cylinder in a groove "
            "of the barrel, the tension in the barrel at the groove, and the shear in the land behind it, with "
            "safeties against yield."
        ),
        keywords=(
            "split ring cylinder head",
            "retaining ring barrel",
            "key ring joint",
            "groove in barrel",
            "cylinder gland ring",
            "卡键连接",
            "半环连接 缸盖",
            "卡环 缸筒",
            "卡键槽强度",
            "内卡键",
        ),
        inputs=(
            BORE,
            positive("barrel_outer_diameter", "Outer diameter of the barrel.", "mm", "D_a"),
            positive("groove_diameter", "Diameter at the bottom of the groove.", "mm", "D_n"),
            positive("ring_width", "Width of the ring along the cylinder.", "mm", "b"),
            positive("land_width", "Barrel left between the groove and its end.", "mm", "a"),
            positive("pressure", "Highest gauge pressure, also from peaks.", "bar", "p"),
            positive(
                "barrel_yield", "Yield strength of the barrel, to get the safeties.", "MPa", "R_e", required=False
            ),
            positive(
                "ring_yield",
                "Yield strength of the ring; without it that of the barrel is used.",
                "MPa",
                "R_R",
                required=False,
            ),
        ),
        outputs=(
            Output("ring_shear", "Shear stress in the ring at the bore.", "MPa", "τ_R"),
            Output("groove_bearing", "Contact pressure between ring and groove.", "MPa", "p_c"),
            Output("barrel_stress", "Tension in the barrel at the groove.", "MPa", "σ_z"),
            Output("land_shear", "Shear stress in the land behind the groove.", "MPa", "τ_a"),
            Output("lowest_safety", "Smallest of the four safeties against yield.", "1", "S_min"),
            Output("ring_safety", "Safety of the ring against shear.", "1", "S_R"),
            Output("bearing_safety", "Safety of the contact.", "1", "S_c"),
            Output("barrel_safety", "Safety of the barrel at the groove.", "1", "S_B"),
            Output("land_safety", "Safety of the land.", "1", "S_a"),
            Output("pressure_force", "Force on the head.", "kN", "F"),
        ),
        formulas=(
            "F = p·π·D²/4",
            "τ_R = F/(π·D·b)",
            "p_c = 4·F/[π·(D_n² − D²)]",
            "σ_z = 4·F/[π·(D_a² − D_n²)]",
            "τ_a = F/(π·D_n·a)",
            "S_R = R_R/(√3·τ_R), S_c = min(R_R, R_e)/p_c, S_B = R_e/σ_z, S_a = R_e/(√3·τ_a)",
        ),
        assumptions=(
            ("The ring touches the groove all around; the gaps between its segments are small."),
            ("The head seals at the bore."),
        ),
        limitations=(
            ("The force acts beside the middle of the wall and bends the barrel at the groove: leave a good reserve."),
            ("The notch at the bottom of the groove decides when the pressure alternates."),
        ),
        sources=(RING,),
        related=(
            "mechanical/F-3102",
            "mechanical/F-3109",
            "mechanical/F-3108",
            "mechanical/F-3002",
        ),
        formula=_formula,
    )
)
