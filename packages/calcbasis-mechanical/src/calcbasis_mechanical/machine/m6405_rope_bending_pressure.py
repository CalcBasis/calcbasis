"""mechanical/M-6405 — wire rope on a sheave: bending stress and groove pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-6405"
SHEAVE = Source(
    title="Stretched rope around a sheave",
    license_status="own_derivation",
    note="A wire of the thickness δ that is bent to the diameter D is stretched by δ/D at its outside. A rope with the pull F presses on the sheave with 2·F/D "
    "per length. Spread over a groove that holds the rope over the angle ω with the pressure falling like a cosine to the sides, the largest pressure is "
    "4·F/[D·d·(ω + sin ω)/2].",
)


def _formula(v, ctx):
    d, big_d, pull = v["rope_diameter"], v["sheave_diameter"], v["rope_pull"] * 1e3
    if v["wire_diameter"] >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a wire is thicker than the rope.",
            hint="wire_diameter is the diameter of a single outer wire.",
        )
    if exactly_one(CALC_ID, v, "metal_area", "fill_factor") == "metal_area":
        area = v["metal_area"]
    else:
        area = v["fill_factor"] * math.pi / 4.0 * d**2
    if area > math.pi / 4.0 * d**2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wires need more room than the rope has.",
            hint="metal_area is the sum of all wire sections and has to be below π·d²/4.",
        )
    tension = pull / area
    bending = v["wire_modulus"] * v["wire_diameter"] / big_d
    out = {
        "tension_stress": tension,
        "bending_stress": bending,
        "total_stress": tension + bending,
        "projected_pressure": 2.0 * pull / (d * big_d),
        "diameter_ratio": big_d / d,
        "bending_pull": bending * area / 1e3,
        "metal_area_used": area,
        "sheave_load": 2.0 * pull * math.sin(math.radians(v["wrap_angle"]) / 2.0) / 1e3,
    }
    if v["groove_contact"] is not None:
        hold = math.radians(v["groove_contact"])
        out["groove_pressure"] = 8.0 * pull / (big_d * d * (hold + math.sin(hold)))
    if v["wire_strength"] is not None:
        out["stress_share"] = 100.0 * out["total_stress"] / v["wire_strength"]
        out["tension_safety"] = v["wire_strength"] / tension
        if out["total_stress"] > v["wire_strength"] * (1.0 + 1e-9):
            ctx.warn(
                "wire_breaks",
                "Pull and bending together pass the strength of the wire. Use a larger sheave or thinner wires.",
            )
    if v["allowable_pressure"] is not None:
        used = out.get("groove_pressure", out["projected_pressure"])
        out["utilization"] = 100.0 * used / v["allowable_pressure"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "pressure_too_high",
                "The rope presses too hard on the groove. It wears the sheave; use a larger or harder one.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wire rope on a sheave: bending stress and groove pressure",
        version="1.0.0",
        summary="Tension and bending stress in the wires of a rope that runs over a sheave or drum, the pressure between rope and groove, and the load of "
        "the sheave axle.",
        keywords=(
            "wire rope bending stress",
            "sheave diameter ratio",
            "rope groove pressure",
            "d/d ratio",
            "sheave pressure",
            "rope over pulley stress",
            "钢丝绳弯曲应力",
            "绳槽比压",
            "滑轮直径比",
            "钢丝绳滑轮",
            "绳轮比压",
            "钢丝应力",
        ),
        inputs=(
            positive("rope_pull", "Pull in the rope.", "kN", "F"),
            positive("rope_diameter", "Diameter of the rope.", "mm", "d"),
            positive("wire_diameter", "Diameter of the thickest outer wires.", "mm", "δ"),
            positive("sheave_diameter", "Diameter of the sheave, measured at the middle of the rope.", "mm", "D"),
            optional("metal_area", "Sum of the sections of all wires.", "mm**2", "A_g"),
            optional(
                "fill_factor",
                "Metal area over the area of the circle around the rope, instead of metal_area.",
                None,
                "f",
            ),
            positive(
                "wire_modulus",
                "Modulus of elasticity of the wire.",
                "MPa",
                "E",
                required=False,
                default=206000.0,
                default_reason="steel wire",
            ),
            Param(
                "groove_contact",
                "Angle over which the groove holds the rope, seen along the rope. Left out: only the projected pressure.",
                unit="deg",
                symbol="ω",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "wrap_angle",
                "Angle by which the rope is turned at the sheave.",
                unit="deg",
                symbol="α",
                default=180.0,
                default_reason="rope goes back parallel",
                hard_min=0.0,
                hard_max=180.0,
            ),
            optional("wire_strength", "Tensile strength of the wire.", "MPa", "σ_u"),
            optional("allowable_pressure", "Allowable pressure of the groove.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("bending_stress", "Bending stress at the outside of the wires.", "MPa", "σ_b"),
            Output("tension_stress", "Tension stress from the pull.", "MPa", "σ_t"),
            Output("total_stress", "Sum of both.", "MPa", "σ"),
            Output("stress_share", "Sum over wire strength.", "percent", "U_σ"),
            Output("tension_safety", "Wire strength over tension stress.", "1", "S"),
            Output("projected_pressure", "Pressure on rope diameter times length.", "MPa", "p_0"),
            Output("groove_pressure", "Largest pressure in the bottom of the groove.", "MPa", "p"),
            Output("utilization", "Pressure over allowable pressure.", "percent", "U"),
            Output("diameter_ratio", "Sheave diameter over rope diameter.", "1", "e"),
            Output("bending_pull", "Pull that would stress the rope as much as the bending.", "kN", "F_b"),
            Output("sheave_load", "Load of the sheave axle.", "kN", "F_S"),
            Output("metal_area_used", "Metal area used.", "mm**2", "A"),
        ),
        formulas=(
            "A = A_g or f·π·d²/4, σ_t = F/A",
            "σ_b = E·δ/D, σ = σ_t + σ_b, F_b = σ_b·A",
            "p_0 = 2·F/(d·D), p = 8·F/[d·D·(ω + sin ω)]",
            "e = D/d, F_S = 2·F·sin(α/2), S = σ_u/σ_t",
        ),
        assumptions=(
            "Each wire bends about its own middle and slides freely against the others.",
            "The rope is pressed evenly along the sheave.",
        ),
        limitations=(
            "Wires lie in a helix, so their true bending stress is lower; the sum is a comparison value, not a proof.",
            "Life under many bends, and the smallest sheave that crane rules ask for, come from the standard of the machine and the maker of the rope.",
        ),
        sources=(SHEAVE,),
        related=("mechanical/M-6403", "mechanical/M-6406", "mechanical/M-6407"),
        formula=_formula,
    )
)
