"""mechanical/M-2511 — shaft shoulder and collar under an axial force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-2511"
COLLAR = Source(
    title="Collar on a shaft as a short ring that is pressed on its side",
    license_status="own_derivation",
    note="The axial force is spread evenly over the ring face that the part beside it really covers. At the root of the collar, on the circle with the "
    "shaft diameter, the force gives the shear stress F/(π·d·h) and the bending stress 6·F·a/(π·d·h²), with a the distance of the middle of "
    "the pressure from the root. The help of the hoop stiffness is left out, which is on the safe side.",
)


def _formula(v, ctx):
    d, big, force = v["shaft_diameter"], v["shoulder_diameter"], v["axial_force"] * 1e3
    inner = d + 2.0 * max(v["corner_radius"], v["part_chamfer"])
    outer = min(big, v["part_diameter"] or big) - 0.0
    if v["part_diameter"] is None or v["part_diameter"] >= big:
        outer = big - 2.0 * v["edge_chamfer"]
    if not d < big or outer <= inner:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no ring face is left between {inner:g} mm and {outer:g} mm.",
            hint="The shoulder has to be higher than the chamfers and the corner radius on both sides.",
        )
    if v["corner_radius"] > 0.0 and v["part_chamfer"] and v["corner_radius"] > v["part_chamfer"]:
        ctx.warn(
            "corner_touches",
            "The corner radius of the shaft is larger than the chamfer of the part: the part does not sit flat.",
        )
    area = math.pi / 4.0 * (outer**2 - inner**2)
    middle = (outer**3 - inner**3) / (outer**2 - inner**2) * 2.0 / 3.0  # diameter at which the force acts
    out = {
        "face_pressure": force / area,
        "face_area": area,
        "covered_height": (outer - inner) / 2.0,
        "force_diameter": middle,
    }
    if v["allowable_pressure"] is not None:
        out["pressure_safety"] = v["allowable_pressure"] / out["face_pressure"]
        out["largest_force"] = v["allowable_pressure"] * area / 1e3
        if out["pressure_safety"] < 1.0 - 1e-9:
            ctx.warn("pressure_too_high", "The pressure on the shoulder is too high. Make it higher or add a ring.")
    if v["collar_width"] is not None:
        h, arm = v["collar_width"], (middle - d) / 2.0
        shear, bend = force / (math.pi * d * h), 6.0 * force * arm / (math.pi * d * h * h)
        out.update(root_shear=shear, root_bending=bend, root_equivalent=math.sqrt(bend**2 + 3.0 * shear**2), lever=arm)
        if v["yield_strength"] is not None:
            out["root_safety"] = v["yield_strength"] / out["root_equivalent"]
            # F/(π·d·h)·√[(6·a/h)² + 3] = R_e solved for h
            q = force / (math.pi * d * v["yield_strength"])
            out["collar_width_needed"] = math.sqrt(q * (3.0 * q + math.sqrt(9.0 * q * q + 144.0 * arm * arm)) / 2.0)
            if out["root_safety"] < 1.0 - 1e-9:
                ctx.warn("collar_yields", "The collar yields at its root. Make it wider.")
    return out


def _chamfer(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, default=0.0, default_reason="none", hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Shaft shoulder and collar under an axial force",
        version="1.0.0",
        summary="Pressure on the ring face of a shaft shoulder after chamfers and corner radius, and shear and bending at the root of a narrow collar.",
        keywords=(
            "shaft shoulder",
            "shaft collar",
            "shoulder height",
            "axial location",
            "shoulder bearing pressure",
            "collar bending",
            "轴肩",
            "轴环",
            "轴肩高度",
            "轴肩挤压",
            "轴向定位",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft beside the shoulder.", "mm", "d"),
            positive("shoulder_diameter", "Diameter of the shoulder or collar.", "mm", "D"),
            positive("axial_force", "Axial force on the shoulder.", "kN", "F_a"),
            _chamfer("corner_radius", "Radius in the corner between shaft and shoulder.", "r"),
            _chamfer("part_chamfer", "Chamfer or radius at the bore of the part that sits there.", "c_1"),
            _chamfer("edge_chamfer", "Chamfer at the edge of the shoulder.", "c_2"),
            optional(
                "part_diameter",
                "Outside diameter of the face of the part, if it is smaller than the shoulder.",
                "mm",
                "D_p",
            ),
            optional("allowable_pressure", "Allowable pressure of the softer part.", "MPa", "p_zul"),
            optional("collar_width", "Width of a collar along the shaft. Left out for a shoulder.", "mm", "h"),
            optional("yield_strength", "Yield strength of the shaft, to check the collar.", "MPa", "R_e"),
        ),
        outputs=(
            Output("face_pressure", "Pressure on the ring face.", "MPa", "p"),
            Output("pressure_safety", "Allowable over real pressure.", "1", "S_p"),
            Output("largest_force", "Axial force at the allowable pressure.", "kN", "F_zul"),
            Output("root_equivalent", "Equivalent stress at the root of the collar.", "MPa", "σ_v"),
            Output("root_safety", "Safety of the collar against yielding.", "1", "S"),
            Output("collar_width_needed", "Width at which the collar just does not yield.", "mm", "h_req"),
            Output("face_area", "Ring face that carries.", "mm**2", "A"),
            Output("covered_height", "Height of the ring face that carries.", "mm", "t"),
            Output("force_diameter", "Diameter at which the force acts.", "mm", "d_m"),
            Output("lever", "Distance of the force from the root.", "mm", "a"),
            Output("root_bending", "Bending stress at the root of the collar.", "MPa", "σ_b"),
            Output("root_shear", "Shear stress at the root of the collar.", "MPa", "τ"),
        ),
        formulas=(
            "d_1 = d + 2·max(r, c_1), d_2 = D − 2·c_2 or D_p if that is less than D",
            "A = π·(d_2² − d_1²)/4, p = F_a/A, t = (d_2 − d_1)/2",
            "d_m = (2/3)·(d_2³ − d_1³)/(d_2² − d_1²), a = (d_m − d)/2",
            "τ = F_a/(π·d·h), σ_b = 6·F_a·a/(π·d·h²), σ_v = √(σ_b² + 3·τ²)",
            "S_p = p_zul/p, F_zul = p_zul·A, S = R_e/σ_v, h_req from S = 1",
        ),
        assumptions=("The part beside the shoulder is stiff and square to the shaft, so it presses evenly.",),
        limitations=(
            "The notch at the corner matters for the fatigue strength of the shaft; check it separately.",
            "Rolling bearings need the shoulder heights of their catalogue.",
        ),
        sources=(COLLAR,),
        related=("mechanical/M-2005", "mechanical/M-1212", "mechanical/M-2503"),
        formula=_formula,
    )
)
