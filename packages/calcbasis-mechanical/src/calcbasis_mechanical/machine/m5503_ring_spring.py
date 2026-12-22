"""mechanical/M-5503 — ring spring (friction spring)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-5503"
RINGS = Source(
    title="Closed rings pressed into each other on cones",
    license_status="own_derivation",
    note="A cone face that carries the axial force F while it is pressed in pushes outwards with F/tan(β + ρ). Each ring has two faces, so the "
    "hoop force is F/(π·tan(β + ρ)). The outer ring grows and the inner one shrinks by σ·r/E, and each face lets the rings "
    "slide together by that sum over tan β. When the load goes back friction turns round and β + ρ becomes β − ρ.",
)


def _formula(v, ctx):
    beta, friction = math.radians(v["cone_angle"]), math.atan(v["friction_coefficient"])
    if beta + friction >= math.pi / 2.0 - 1e-6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cone is too steep for this friction.",
            hint="cone_angle is the angle between cone face and axis, often 12° to 15°.",
        )
    faces = whole(CALC_ID, v["face_count"], "the number of cone faces", 1)
    if v["inner_mean_diameter"] >= v["outer_mean_diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner rings are not smaller than the outer ones.",
            hint="Give the diameters of the centres of area of the two rings.",
        )
    force = v["force"] * 1e3
    hoop = force / (math.pi * math.tan(beta + friction))
    outer, inner = hoop / v["outer_ring_area"], hoop / v["inner_ring_area"]
    give = outer * v["outer_mean_diameter"] / 2.0 + inner * v["inner_mean_diameter"] / 2.0
    travel = faces * give / (v["elastic_modulus"] * math.tan(beta))
    out = {
        "deflection": travel,
        "outer_stress": outer,
        "inner_stress": inner,
        "stiffness": force / travel / 1e3,
        "frictionless_force": force * math.tan(beta) / math.tan(beta + friction) / 1e3,
        "energy": force * travel / 2e3,
    }
    if beta > friction * (1.0 + 1e-9):
        back = math.tan(beta - friction) / math.tan(beta + friction)
        out["return_force"] = force * back / 1e3
        out["absorbed_share"] = 100.0 * (1.0 - back)
    else:
        out["absorbed_share"] = 100.0
        ctx.warn(
            "rings_stick",
            "The cone is not steeper than the friction angle. The rings stay stuck and the spring does not come back.",
        )
    shares = [
        s / limit
        for s, limit in ((outer, v["allowable_tension"]), (inner, v["allowable_compression"]))
        if limit is not None
    ]
    if shares:
        out["utilization"] = max(shares)
        out["allowable_force"] = v["force"] / max(shares)
        if max(shares) > 1.0 + 1e-9:
            ctx.warn("overloaded", "A ring is stressed above its allowable stress.")
    if v["available_travel"] is not None:
        out["force_at_travel"] = v["force"] * v["available_travel"] / travel
        if travel > v["available_travel"] * (1.0 + 1e-9):
            ctx.warn(
                "rings_touch",
                "The deflection is above the available travel. The rings meet and the spring becomes rigid.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ring spring (friction spring)",
        version="1.0.0",
        summary="Deflection, hoop stresses, return force and absorbed energy of a ring spring of closed inner and outer rings with "
        "cone faces.",
        keywords=(
            "ring spring",
            "friction spring",
            "conical ring spring",
            "buffer ring spring",
            "energy absorbing spring",
            "spring with high damping",
            "环形弹簧",
            "摩擦弹簧",
            "缓冲环簧",
            "内外圆锥环",
            "吸能弹簧",
        ),
        inputs=(
            positive("force", "Axial force on the spring.", "kN", "F"),
            positive("outer_ring_area", "Cross-section of one outer ring.", "mm**2", "A_a"),
            positive("inner_ring_area", "Cross-section of one inner ring.", "mm**2", "A_i"),
            positive("outer_mean_diameter", "Diameter of the centre of area of the outer rings.", "mm", "D_a"),
            positive("inner_mean_diameter", "Diameter of the centre of area of the inner rings.", "mm", "D_i"),
            positive("cone_angle", "Angle between cone face and axis.", "deg", "β", hard_max=60.0),
            Param(
                "friction_coefficient",
                "Friction coefficient of the greased faces.",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("face_count", "Number of pairs of cone faces that slide on each other.", None, "n"),
            MODULUS,
            optional("allowable_tension", "Allowable stress of the outer rings.", "MPa", "σ_az"),
            optional("allowable_compression", "Allowable stress of the inner rings.", "MPa", "σ_iz"),
            optional("available_travel", "Travel until the rings meet.", "mm", "s_max"),
        ),
        outputs=(
            Output("deflection", "Deflection under the force.", "mm", "s"),
            Output("outer_stress", "Tension in the outer rings.", "MPa", "σ_a"),
            Output("inner_stress", "Compression in the inner rings, as a positive value.", "MPa", "σ_i"),
            Output("utilization", "Larger share of an allowable stress.", "1", "u"),
            Output("allowable_force", "Force at the allowable stress.", "kN", "F_zul"),
            Output("return_force", "Force that the spring gives back at the same deflection.", "kN", "F_r"),
            Output("absorbed_share", "Share of the energy that friction turns into heat.", "percent", "ψ"),
            Output("energy", "Energy taken up while the force grows.", "J", "W"),
            Output("stiffness", "Force over deflection while the force grows.", "kN/mm", "c"),
            Output("frictionless_force", "Force at the same deflection without friction.", "kN", "F_e"),
            Output("force_at_travel", "Force at which the rings meet.", "kN", "F_c"),
        ),
        formulas=(
            "ρ = arctan μ, N_u = F/(π·tan(β + ρ))",
            "σ_a = N_u/A_a, σ_i = N_u/A_i",
            "s = n·(σ_a·D_a + σ_i·D_i)/(2·E·tan β), c = F/s, W = F·s/2",
            "F_r = F·tan(β − ρ)/tan(β + ρ), F_e = F·tan β/tan(β + ρ), ψ = 1 − F_r/F",
            "F_zul = F/max(σ_a/σ_az, σ_i/σ_iz), F_c = F·s_max/s",
        ),
        assumptions=(
            "All rings are closed and thin against their diameter; end rings have half the cross-section and one face.",
            "The faces slide evenly and stay elastic.",
        ),
        limitations=(
            "The pressure between the faces and the bending of the rings are not checked.",
            "Friction changes with grease, wear and heat, and the return force changes with it.",
            "Repeated strokes heat the rings; check the energy per hour with the maker.",
        ),
        sources=(RINGS,),
        related=("mechanical/M-5606", "mechanical/M-5009", "mechanical/M-2413"),
        formula=_formula,
    )
)
