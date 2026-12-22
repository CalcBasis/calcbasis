"""mechanical/M-5602 — stiffness of a rubber bush between two sleeves."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-5602"
SLEEVES = Source(
    title="Rubber between two stiff sleeves",
    license_status="own_derivation",
    note="Twisting and pushing along the axis shear the rubber in rings, which gives exact formulas. A push across the axis is a plane problem of elasticity: "
    "with κ = 1 for a long bush, whose rubber cannot flow out at the ends, and κ = 5/3 for a short one with free ends, the stiffness per length is "
    "2·π·G·κ·(κ + 1)·(a² + b²)/[κ²·(a² + b²)·ln(b/a) − (b² − a²)]. A real bush lies between the two.",
)


def _radial(a: float, b: float, kappa: float) -> float:
    """Stiffness across the axis per length and shear modulus."""
    squares = a**2 + b**2
    return 2.0 * math.pi * kappa * (kappa + 1.0) * squares / (kappa**2 * squares * math.log(b / a) - (b**2 - a**2))


def _formula(v, ctx):
    a, b, length, g = v["inner_diameter"] / 2.0, v["outer_diameter"] / 2.0, v["length"], v["shear_modulus"]
    if a >= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no rubber between the sleeves.",
            hint="inner_diameter is the outside of the inner sleeve, outer_diameter the inside of the outer sleeve.",
        )
    twist = 4.0 * math.pi * g * length / (1.0 / a**2 - 1.0 / b**2)  # N·mm per radian
    along = 2.0 * math.pi * g * length / math.log(b / a)
    out = {
        "torsional_stiffness": math.radians(twist) / 1e3,
        "axial_stiffness": along,
        "radial_stiffness_short": _radial(a, b, 5.0 / 3.0) * g * length,
        "radial_stiffness_long": _radial(a, b, 1.0) * g * length,
        "wall_thickness": b - a,
    }
    strains = []
    if v["torque"] is not None:
        out["twist_angle"] = math.degrees(v["torque"] * 1e3 / twist)
        out["torsion_stress"] = v["torque"] * 1e3 / (2.0 * math.pi * a**2 * length)
        strains.append(out["torsion_stress"] / g)
    if v["axial_force"] is not None:
        out["axial_deflection"] = v["axial_force"] * 1e3 / along
        out["axial_stress"] = v["axial_force"] * 1e3 / (2.0 * math.pi * a * length)
        strains.append(out["axial_stress"] / g)
    if v["radial_force"] is not None:
        force = v["radial_force"] * 1e3
        out["radial_deflection_short"] = force / out["radial_stiffness_short"]
        out["radial_deflection_long"] = force / out["radial_stiffness_long"]
        out["projected_pressure"] = force / (2.0 * a * length)
        if out["radial_deflection_short"] > 0.2 * (b - a):
            ctx.warn(
                "large_radial",
                "The sleeve may move by more than a fifth of the rubber wall. The bush then gets stiffer.",
            )
    if strains:
        out["shear_strain"] = 100.0 * math.hypot(*strains)
        if out["shear_strain"] > 100.0:
            ctx.warn("large_shear", "At the inner sleeve the rubber is sheared by more than 100 percent.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rubber bush stiffness",
        version="1.0.0",
        summary="Stiffness of a rubber bush between two sleeves when it is twisted, pushed along the axis or across it, and its angle, "
        "deflections and shear stress under load.",
        keywords=(
            "rubber bushing stiffness",
            "silent block",
            "radial stiffness of a bush",
            "torsional stiffness of a bush",
            "suspension bush",
            "橡胶衬套",
            "橡胶衬套刚度",
            "径向刚度",
            "扭转刚度",
            "橡胶套",
            "悬架衬套",
            "静音块",
        ),
        inputs=(
            positive("inner_diameter", "Outside diameter of the inner sleeve.", "mm", "d_i"),
            positive("outer_diameter", "Inside diameter of the outer sleeve.", "mm", "d_e"),
            positive("length", "Length of the rubber.", "mm", "L"),
            positive("shear_modulus", "Shear modulus of the rubber.", "MPa", "G"),
            optional("torque", "Torque between the sleeves.", "N*m", "T"),
            optional("axial_force", "Force along the axis.", "kN", "F_a"),
            optional("radial_force", "Force across the axis.", "kN", "F_r"),
        ),
        outputs=(
            Output("torsional_stiffness", "Stiffness against twisting, per degree.", "N*m/deg", "k_φ"),
            Output("axial_stiffness", "Stiffness along the axis.", "N/mm", "k_a"),
            Output(
                "radial_stiffness_short", "Stiffness across the axis of a short bush, the lower limit.", "N/mm", "k_r1"
            ),
            Output(
                "radial_stiffness_long", "Stiffness across the axis of a long bush, the upper limit.", "N/mm", "k_r2"
            ),
            Output("twist_angle", "Angle from the torque.", "deg", "φ"),
            Output("axial_deflection", "Way along the axis.", "mm", "f_a"),
            Output("radial_deflection_short", "Way across the axis with the lower stiffness.", "mm", "f_r1"),
            Output("radial_deflection_long", "Way across the axis with the upper stiffness.", "mm", "f_r2"),
            Output("shear_strain", "Shear strain at the inner sleeve from torque and axial force.", "percent", "γ"),
            Output("torsion_stress", "Shear stress at the inner sleeve from the torque.", "MPa", "τ_t"),
            Output("axial_stress", "Shear stress at the inner sleeve from the axial force.", "MPa", "τ_a"),
            Output("projected_pressure", "Radial force over diameter times length of the inner sleeve.", "MPa", "p"),
            Output("wall_thickness", "Thickness of the rubber.", "mm", "t"),
        ),
        formulas=(
            "a = d_i/2, b = d_e/2, t = b − a",
            "k_φ = 4·π·G·L/(1/a² − 1/b²), k_a = 2·π·G·L/ln(b/a)",
            "k_r = 2·π·G·L·κ·(κ + 1)·(a² + b²)/[κ²·(a² + b²)·ln(b/a) − (b² − a²)]",
            "κ = 5/3 gives k_r1 (short), κ = 1 gives k_r2 (long)",
            "τ_t = T/(2·π·a²·L), τ_a = F_a/(2·π·a·L), p = F_r/(2·a·L)",
            "φ = T/k_φ, f_a = F_a/k_a, f_r = F_r/k_r, γ = √(τ_t² + τ_a²)/G",
        ),
        assumptions=(
            "The rubber sticks to both sleeves, keeps its volume and is linear.",
            "The sleeves are stiff and strains are small.",
        ),
        limitations=(
            "Between short and long the true radial stiffness depends on the length; take both limits.",
            "Precompression from a pressed-in or swaged bush makes it stiffer.",
            "Tilting of the inner sleeve is not covered.",
        ),
        sources=(SLEEVES,),
        related=("mechanical/M-5601", "mechanical/M-7004", "mechanical/M-5605"),
        formula=_formula,
    )
)
