"""mechanical/F-3118 — bending of a piston rod under side load and its own weight."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3118"

G = 9.80665

BEAM = Source(
    title="CalcBasis derivation: beam on two supports with an overhanging end",
    license_status="own_derivation",
    note="Supports at the piston and at the rod bearing; side force at the end of the rod and even weight over the "
    "whole length.",
)


def _formula(v, ctx):
    d, inner = v["rod_diameter"], v["rod_bore"]
    if inner >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bore of the rod must be smaller than the rod. No result is returned.",
            hint="Use 0 for a solid rod.",
        )
    inertia = math.pi * (d**4 - inner**4) / 64.0
    section = math.pi * (d**2 - inner**2) / 4.0
    over, span, force = v["overhang"], v["guide_distance"], v["side_force"]
    weight = section * v["rod_density"] * 1e-9 * G if v["position"] == "horizontal" else 0.0  # N/mm
    stiffness = v["elastic_modulus"] * inertia
    moment = force * over + weight * over**2 / 2.0
    front = (force * (over + span) + weight * (over + span) ** 2 / 2.0) / span
    back = front - force - weight * (over + span)
    sag = (
        force * over**2 * (over + span) / 3.0 + weight * over * (3.0 * over**3 + 4.0 * over**2 * span - span**3) / 24.0
    ) / stiffness
    bending = moment * d / 2.0 / inertia
    axial = 1000.0 * v["axial_force"] / section
    out = {
        "bending_stress": bending,
        "largest_stress": bending + axial,
        "end_deflection": sag,
        "bearing_force": front,
        "piston_force": back,
        "bending_moment": moment / 1000.0,
    }
    if v["bearing_length"] is not None:
        out["bearing_pressure"] = front / (d * v["bearing_length"])
    if v["allowable_stress"] is not None:
        out["stress_ratio"] = out["largest_stress"] / v["allowable_stress"]
        if out["stress_ratio"] > 1.0:
            ctx.warn(
                "stress_too_high",
                f"The stress of {out['largest_stress']:.0f} MPa is above the allowable {v['allowable_stress']:.0f} MPa.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston rod side load: bending stress, deflection and bearing force",
        version="1.0.0",
        summary=(
            "Bending stress and sag of an extended piston rod under a side force and its own weight, and the "
            "forces on the rod bearing and on the piston, with the pressure on the bearing."
        ),
        keywords=(
            "side load",
            "rod bending",
            "rod deflection",
            "rod sag",
            "rod bearing pressure",
            "guide bushing load",
            "lateral force cylinder",
            "侧向载荷",
            "活塞杆挠度",
            "活塞杆弯曲",
            "导向套比压",
            "活塞杆下垂量",
            "径向力",
        ),
        inputs=(
            positive("rod_diameter", "Diameter of the piston rod.", "mm", "d"),
            Param(
                "rod_bore",
                "Bore of a hollow rod.",
                unit="mm",
                symbol="d_i",
                required=False,
                default=0.0,
                default_reason="solid rod",
                hard_min=0.0,
            ),
            positive("overhang", "Distance from the rod bearing to the end of the extended rod.", "mm", "L"),
            positive(
                "guide_distance",
                "Distance between the middle of the piston and the middle of the rod bearing when extended.",
                "mm",
                "a",
            ),
            Param("side_force", "Force square to the rod at its end.", unit="N", symbol="F_s", hard_min=0.0),
            Param(
                "position",
                "horizontal: the weight of the rod bends it too. vertical: it does not.",
                kind="choice",
                choices=("horizontal", "vertical"),
            ),
            Param(
                "axial_force",
                "Force along the rod at the same time, push or pull.",
                unit="kN",
                symbol="F_a",
                required=False,
                default=0.0,
                default_reason="bending alone",
                hard_min=0.0,
            ),
            positive("bearing_length", "Length of the rod bearing, to get its pressure.", "mm", "b", required=False),
            positive("allowable_stress", "Allowable stress of the rod.", "MPa", "σ_all", required=False),
            positive(
                "elastic_modulus",
                "Elastic modulus of the rod.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="steel",
            ),
            positive(
                "rod_density",
                "Density of the rod.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("bending_stress", "Bending stress at the rod bearing.", "MPa", "σ_b"),
            Output("largest_stress", "Bending and axial stress together.", "MPa", "σ"),
            Output("end_deflection", "Sideways movement of the rod end.", "mm", "y"),
            Output("bearing_force", "Force on the rod bearing.", "N", "R_1"),
            Output("piston_force", "Force of the piston on the barrel, on the other side.", "N", "R_2"),
            Output("bearing_pressure", "Bearing force over its projected area.", "MPa", "p_B"),
            Output("stress_ratio", "Stress over the allowable stress.", "1", "x_σ"),
            Output("bending_moment", "Bending moment at the rod bearing.", "N*m", "M"),
        ),
        formulas=(
            "I = π·(d⁴ − d_i⁴)/64, A = π·(d² − d_i²)/4, w = ρ·g·A",
            "M = F_s·L + w·L²/2",
            "σ_b = M·d/(2·I), σ = σ_b + F_a/A",
            "R_1 = [F_s·(L + a) + w·(L + a)²/2]/a",
            "R_2 = R_1 − F_s − w·(L + a)",
            "y = [F_s·L²·(L + a)/3 + w·L·(3·L³ + 4·L²·a − a³)/24]/(E·I)",
            "p_B = R_1/(d·b)",
        ),
        assumptions=(
            ("The piston and the rod bearing act as two points that hold the rod but let it tilt."),
            ("The rod has the same section over its whole length."),
        ),
        limitations=(
            ("The play in the bearing and the seals adds to the sag."),
            (
                "A push force bends a slender rod further: check buckling with mechanical/F-3202. This "
                "calculation leaves that effect out."
            ),
        ),
        sources=(BEAM,),
        related=(
            "mechanical/F-3202",
            "mechanical/F-3204",
            "mechanical/F-3113",
            "mechanical/F-3105",
        ),
        formula=_formula,
    )
)
