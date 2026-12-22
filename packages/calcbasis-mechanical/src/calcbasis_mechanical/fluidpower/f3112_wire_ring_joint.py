"""mechanical/F-3112 — cylinder head held by a round wire ring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-3112"

SHEAR = 1.0 / math.sqrt(3.0)


def _formula(v, ctx):
    bore, wire, depth = v["bore_diameter"], v["wire_diameter"], v["groove_depth"]
    if depth is None:
        depth = wire / 2.0
    if depth > wire / 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the groove is deeper than half the wire. No result is returned.",
            hint="The wire must lie at most half in the barrel, or its largest section is not in shear.",
        )
    groove = bore + 2.0 * depth
    outer = v["barrel_outer_diameter"]
    if groove >= outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the groove cuts through the barrel. No result is returned.",
            hint="Check the outer diameter and the depth of the groove.",
        )
    force = v["pressure"] * math.pi * bore**2 / 40.0
    # chord of the wire in the shear plane, at the bore of the barrel
    chord = 2.0 * math.sqrt(depth * (wire - depth))
    shear = force / (math.pi * bore * chord)
    bearing = force / (math.pi * (groove**2 - bore**2) / 4.0)
    wall = force / (math.pi * (outer**2 - groove**2) / 4.0)
    land = force / (math.pi * bore * v["land_width"])
    ring, barrel = v["wire_yield"], v["barrel_yield"]
    safeties = {
        "wire_safety": SHEAR * ring / shear,
        "bearing_safety": min(ring, barrel) / bearing,
        "barrel_safety": barrel / wall,
        "land_safety": SHEAR * barrel / land,
    }
    lowest = min(safeties.values())
    if lowest < 1.0:
        ctx.warn("yields", "At least one part yields at this pressure.")
    return {
        "wire_shear": shear,
        "groove_bearing": bearing,
        "barrel_stress": wall,
        "land_shear": land,
        **safeties,
        "lowest_safety": lowest,
        "yield_pressure": v["pressure"] * lowest,
        "pressure_force": force / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder head held by a round wire ring: strength of ring and groove",
        version="1.0.0",
        summary=(
            "Shear of a round steel wire ring that locks the head of a cylinder in the barrel, the contact "
            "pressure in the groove, the tension left in the barrel and the shear of the land in front of the "
            "ring, with the pressure at which the weakest part yields."
        ),
        keywords=(
            "wire ring cylinder head",
            "snap wire retained gland",
            "round wire retaining ring cylinder",
            "cylinder head wire lock",
            "locking wire groove strength",
            "钢丝挡圈",
            "钢丝卡圈连接",
            "缸盖钢丝连接强度",
            "孔用钢丝挡圈",
            "内卡圈 钢丝",
        ),
        inputs=(
            positive("pressure", "Pressure on the head.", "bar", "p", hard_max=5000.0),
            positive("bore_diameter", "Bore of the barrel.", "mm", "D"),
            positive("barrel_outer_diameter", "Outer diameter of the barrel.", "mm", "D_a"),
            positive("wire_diameter", "Diameter of the wire.", "mm", "d_w"),
            positive(
                "groove_depth",
                "Depth of the groove in the barrel. Without it half the wire is taken.",
                "mm",
                "h",
                required=False,
            ),
            positive("land_width", "Length of the barrel between the groove and its open end.", "mm", "l"),
            positive("wire_yield", "Yield strength of the wire.", "MPa", "R_w"),
            positive("barrel_yield", "Yield strength of the barrel.", "MPa", "R_e"),
        ),
        checks=(
            Check(
                "barrel_has_wall",
                "hard",
                "The outer diameter must be larger than the bore.",
                lambda v: v["barrel_outer_diameter"] > v["bore_diameter"],
                hint="Check that they were not swapped.",
            ),
        ),
        outputs=(
            Output("wire_shear", "Shear stress in the wire.", "MPa", "τ_w"),
            Output("groove_bearing", "Contact pressure on the side of the groove.", "MPa", "σ_p"),
            Output("barrel_stress", "Tension in the barrel at the groove.", "MPa", "σ_z"),
            Output("land_shear", "Shear stress in the land.", "MPa", "τ_l"),
            Output("wire_safety", "Safety of the wire against shear yield.", "1", "S_w"),
            Output("bearing_safety", "Safety of the contact against yield.", "1", "S_p"),
            Output("barrel_safety", "Safety of the barrel at the groove.", "1", "S_z"),
            Output("land_safety", "Safety of the land against shear yield.", "1", "S_l"),
            Output("lowest_safety", "Lowest of the four safeties.", "1", "S_min"),
            Output("yield_pressure", "Pressure at which the weakest part yields.", "bar", "p_y"),
            Output("pressure_force", "Force of the pressure on the head.", "kN", "F"),
        ),
        formulas=(
            "F = p·π·D²/4, D_N = D + 2·h",
            "s_w = 2·√[h·(d_w − h)], τ_w = F/(π·D·s_w)",
            "σ_p = 4·F/[π·(D_N² − D²)]",
            "σ_z = 4·F/[π·(D_a² − D_N²)]",
            "τ_l = F/(π·D·l)",
            "S_w = R_w/(√3·τ_w), S_p = min(R_w, R_e)/σ_p, S_z = R_e/σ_z, S_l = R_e/(√3·τ_l)",
            "S_min = min(S_w, S_p, S_z, S_l), p_y = S_min·p",
        ),
        assumptions=(
            ("The pressure acts on the full bore and the load is even around the ring."),
            ("The wire lies half or less in the barrel; the plane at the bore shears."),
            ("Shear yields at 1/√3 of the yield strength (von Mises)."),
        ),
        limitations=(
            (
                "The notch of the groove, the slot of the ring and the wedge action of the round wire on the "
                "barrel are not included: keep a generous safety for pulsating pressure."
            ),
            ("A ring with a rectangular section is in mechanical/F-3111."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-3111",
            "mechanical/F-3109",
            "mechanical/F-3108",
        ),
        formula=_formula,
    )
)
