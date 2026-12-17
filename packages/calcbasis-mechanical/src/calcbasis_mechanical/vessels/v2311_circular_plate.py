"""mechanical/V-2311 — circular flat plate under uniform pressure or a central force, small-deflection theory."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2311"

EDGES = ("simply_supported", "clamped")

PLATE_THEORY = Source(
    title="Classical (Kirchhoff) theory of thin plates: axisymmetric bending of a circular plate (S. Timoshenko "
    "and S. Woinowsky-Krieger, Theory of Plates and Shells, chapter 3)",
    license_status="public_domain",
    note="Closed-form solutions of the plate equation for a solid circular plate. On 2026-12-17 the "
    "deflections under uniform pressure, p·a⁴/(64·D) clamped and (5 + ν)/(1 + ν) times that simply "
    "supported, were checked against the MIT structural mechanics notes of T. Wierzbicki (LibreTexts, "
    "section 6.2). The stresses and the central-force cases are restated from the textbook solution and are "
    "checked in the unit tests against a numerical integration of the plate equation.",
    url="https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Structural_Mechanics_(Wierzbicki)/"
    "06%3A_Bending_Response_of_Plates_and_Optimum_Design/6.02%3A_Deflections_of_Circular_Plates",
)


def _formula(v, ctx):
    a, t, nu = v["plate_radius"], v["thickness"], v["poisson_ratio"]
    q, force = v["pressure"], v["central_force"]
    if (q is None) == (force is None):
        raise CalcError(
            "missing_input" if q is None else "invalid_value",
            f"{CALC_ID}: give exactly one of pressure and central_force.",
            hint="Run the calculation once for each load and add the results; the theory is linear.",
        )
    clamped = v["edge"] == "clamped"
    rigidity = v["elastic_modulus"] * t**3 / (12.0 * (1.0 - nu * nu))
    out = {"flexural_rigidity": rigidity}
    if q is not None:
        base = q * a**4 / (64.0 * rigidity)
        if clamped:
            deflection = base
            out["center_stress"] = 3.0 * (1.0 + nu) * q * a * a / (8.0 * t * t)
            out["edge_stress"] = 3.0 * q * a * a / (4.0 * t * t)
            out["maximum_stress"] = out["edge_stress"]
        else:
            deflection = base * (5.0 + nu) / (1.0 + nu)
            out["center_stress"] = 3.0 * (3.0 + nu) * q * a * a / (8.0 * t * t)
            out["maximum_stress"] = out["center_stress"]
    else:
        base = force * a * a / (16.0 * math.pi * rigidity)
        if clamped:
            deflection = base
            out["edge_stress"] = 3.0 * force / (2.0 * math.pi * t * t)
        else:
            deflection = base * (3.0 + nu) / (1.0 + nu)
        ctx.warn(
            "stress_under_force",
            "Under a force at a point the plate theory gives an unbounded stress at the centre, so no centre "
            "or maximum stress is returned; the real stress depends on the area over which the force is "
            "applied.",
        )
    out["maximum_deflection"] = deflection
    out["deflection_ratio"] = deflection / t
    if deflection > 0.5 * t:
        ctx.warn(
            "large_deflection",
            f"The deflection is {deflection / t:.2g} times the thickness. Above about half the thickness "
            "membrane action stiffens the plate and the small-deflection result overestimates the deflection "
            "and the bending stress.",
        )
    if t > a / 2.5:
        ctx.warn(
            "thick_plate",
            "The plate is thicker than a fifth of its diameter; shear deflection, which thin-plate theory "
            "leaves out, is no longer small.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular flat plate under pressure or central force",
        version="1.0.0",
        summary=(
            "Deflection and bending stress of a solid circular plate of uniform thickness, simply supported "
            "or clamped at its edge, under uniform pressure or a central force, by small-deflection plate "
            "theory."
        ),
        keywords=(
            "circular plate",
            "flat plate bending",
            "clamped plate",
            "simply supported plate",
            "plate deflection",
            "Timoshenko plate",
            "Roark circular plate",
            "圆平板",
            "圆板弯曲",
            "固支圆板",
            "简支圆板",
            "平板挠度",
        ),
        inputs=(
            Param("edge", "Support of the edge.", kind="choice", choices=EDGES),
            Param(
                "plate_radius",
                "Radius of the plate to its support.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the plate material.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the material; about 0.3 for steel, 0.33 for aluminium.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "pressure",
                "Uniform pressure on the whole plate. Give this or central_force.",
                unit="MPa",
                symbol="q",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "central_force",
                "Force at the centre of the plate. Give this or pressure.",
                unit="N",
                symbol="W",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("maximum_deflection", "Deflection at the centre.", "mm", "w"),
            Output("maximum_stress", "Largest bending stress in the plate (uniform pressure only).", "MPa", "σ_max"),
            Output("center_stress", "Bending stress at the centre (uniform pressure only).", "MPa", "σ_c"),
            Output("edge_stress", "Radial bending stress at a clamped edge.", "MPa", "σ_e"),
            Output("deflection_ratio", "Deflection divided by thickness.", "1", "w_t", intermediate=True),
            Output("flexural_rigidity", "Flexural rigidity of the plate.", "N*mm", "D", intermediate=True),
        ),
        formulas=(
            "D = E·t³/(12·(1 − ν²))",
            "w = q·a⁴/(64·D), σ_e = 3·q·a²/(4·t²), σ_c = 3·(1 + ν)·q·a²/(8·t²)   (clamped, pressure)",
            "w = (5 + ν)·q·a⁴/(64·(1 + ν)·D), σ_c = 3·(3 + ν)·q·a²/(8·t²)   (simply supported, pressure)",
            "w = W·a²/(16·π·D), σ_e = 3·W/(2·π·t²)   (clamped, central force)",
            "w = (3 + ν)·W·a²/(16·π·(1 + ν)·D)   (simply supported, central force)",
        ),
        assumptions=(
            "Thin, flat, homogeneous isotropic plate; deflection small against the thickness; linear elastic.",
            "The edge is either free to rotate (simply supported) or fully fixed (clamped); real edges lie "
            "between the two.",
        ),
        limitations=(
            "No membrane stiffening at large deflection, no shear deflection, no holes.",
            "A code flat head is sized by its code formula (mechanical/V-2301), not by this theory.",
        ),
        sources=(PLATE_THEORY,),
        formula=_formula,
    )
)
