"""mechanical/V-2001 — membrane stresses in thin shells of revolution under internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2001"

SHAPES = ("cylinder", "sphere", "cone", "general")

MEMBRANE = Source(
    title="Membrane theory of thin shells of revolution (Timoshenko and Woinowsky-Krieger, Theory of Plates "
    "and Shells; restated in every pressure vessel text)",
    license_status="public_domain",
    note="Equilibrium of a shell element normal to its surface gives σ_φ/r_φ + σ_θ/r_θ = P/t, and of the "
    "part of the shell cut off by a parallel circle gives σ_φ = P·r_θ/(2·t). On 2026-12-16 the cylinder, "
    "sphere, cone and ellipsoid results were checked against chapter 1 of Jawad, Stress in ASME Pressure "
    "Vessels, Boilers and Nuclear Components (Wiley, published excerpt), equations 1.13, 1.26 to 1.32.",
    url="https://catalogimages.wiley.com/images/db/pdf/9781119259282.excerpt.pdf",
)


def _need(v, names: tuple[str, ...], shape: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shape {shape} needs {' and '.join(missing)}.",
            hint="cylinder and sphere need radius; cone needs radius and half_apex_angle; general needs "
            "circumferential_radius and optionally meridional_radius.",
        )


def _formula(v, ctx):
    p, t, shape = v["pressure"], v["thickness"], v["shape"]
    if shape == "general":
        _need(v, ("circumferential_radius",), shape)
        r_theta, r_phi = v["circumferential_radius"], v["meridional_radius"]
    else:
        _need(v, ("radius", "half_apex_angle") if shape == "cone" else ("radius",), shape)
        radius = v["radius"]
        if shape == "cylinder":
            r_theta, r_phi = radius, None
        elif shape == "sphere":
            r_theta, r_phi = radius, radius
        else:
            r_theta, r_phi = radius / math.cos(math.radians(v["half_apex_angle"])), None
    meridional = p * r_theta / (2.0 * t)
    hoop = p * r_theta / t * (1.0 if r_phi is None else 1.0 - r_theta / (2.0 * r_phi))
    out = {
        "circumferential_stress": hoop,
        "meridional_stress": meridional,
        "circumferential_radius_used": r_theta,
        "equivalent_stress": math.sqrt(hoop * hoop - hoop * meridional + meridional * meridional),
        "stress_intensity": max(abs(hoop - meridional), abs(hoop), abs(meridional)),
    }
    if hoop < 0.0:
        ctx.warn(
            "compressive_hoop_stress",
            "The circumferential stress is compressive (r_θ is more than twice r_φ, as near the edge of a "
            "shallow ellipsoidal or torispherical head): the shell can wrinkle there, which membrane theory "
            "does not cover.",
        )
    if r_theta / t < 10.0:
        ctx.warn(
            "thick_shell",
            f"r/t = {r_theta / t:.3g} is below 10: the stress varies through the wall and the membrane values "
            "underestimate the stress at the inside surface. Use mechanical/P-209 or mechanical/V-2004.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Membrane stress in thin pressure shells",
        version="1.0.0",
        summary=(
            "Circumferential and meridional membrane stress in a thin shell of revolution under internal "
            "pressure: cylinder, sphere, cone, or any shell from its two principal radii of curvature, with "
            "the von Mises and Tresca equivalent stresses. The theory behind the code thickness formulas."
        ),
        keywords=(
            "membrane stress",
            "hoop stress",
            "longitudinal stress",
            "thin shell",
            "shell of revolution",
            "pressure vessel stress",
            "薄膜应力",
            "环向应力",
            "经向应力",
            "薄壳",
            "回转壳",
        ),
        inputs=(
            Param("shape", "Shape of the shell at the point considered.", kind="choice", choices=SHAPES),
            Param(
                "pressure", "Internal gauge pressure.", unit="MPa", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "radius",
                "Cylinder or sphere: mean radius of the shell. Cone: mean radius of the circular cross-section "
                "at the point considered, measured from the axis.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_apex_angle",
                "Cone: half of the apex angle, measured from the axis.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=89.0,
            ),
            Param(
                "circumferential_radius",
                "General shell: radius of curvature r_θ in the circumferential direction, which is the "
                "distance from the surface to the axis measured along the normal to the surface.",
                unit="mm",
                symbol="r_θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "meridional_radius",
                "General shell: radius of curvature r_φ of the meridian (the profile of the shell). Left out, "
                "the meridian is straight, as in a cylinder or cone.",
                unit="mm",
                symbol="r_φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("circumferential_stress", "Circumferential (hoop) membrane stress.", "MPa", "σ_θ"),
            Output("meridional_stress", "Meridional (longitudinal) membrane stress.", "MPa", "σ_φ"),
            Output("equivalent_stress", "von Mises equivalent of the two membrane stresses.", "MPa", "σ_e"),
            Output(
                "stress_intensity",
                "Tresca stress intensity: the largest difference of principal stresses, with the radial stress "
                "taken as zero.",
                "MPa",
                "σ_int",
            ),
            Output(
                "circumferential_radius_used",
                "Circumferential radius of curvature used.",
                "mm",
                "r_θ",
                intermediate=True,
            ),
        ),
        formulas=(
            "σ_φ = P·r_θ/(2·t)",
            "σ_θ = (P·r_θ/t)·(1 − r_θ/(2·r_φ))",
            "cylinder: r_θ = r, r_φ = ∞; sphere: r_θ = r_φ = r; cone: r_θ = r/cos α, r_φ = ∞",
            "σ_e = √(σ_θ² − σ_θ·σ_φ + σ_φ²)",
        ),
        assumptions=(
            "Thin shell, uniform pressure, no bending: the stress is uniform through the wall.",
            "Closed vessel: the pressure on the ends is carried by the meridional stress.",
            "The radial stress, between −P at the inside and 0 at the outside, is taken as zero.",
        ),
        limitations=(
            "Not valid near junctions, supports, openings and changes of thickness or curvature, where bending "
            "(discontinuity) stresses add to the membrane stress.",
            "Radius over thickness below 10 gives a warning: use the thick-wall solution.",
            "This is theory, not a code check: the code formulas add a correction term and a joint efficiency "
            "(mechanical/V-2002 and the calculations related to it).",
        ),
        sources=(MEMBRANE,),
        related=("mechanical/V-2002", "mechanical/V-2003", "mechanical/V-2201", "mechanical/P-209"),
        formula=_formula,
    )
)
