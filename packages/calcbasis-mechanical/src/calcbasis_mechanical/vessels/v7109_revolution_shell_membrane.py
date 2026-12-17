"""mechanical/V-7109 — membrane stresses at a point of an ellipsoidal, torispherical, toroidal or conical
shell under internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2001_membrane_stress import MEMBRANE

CALC_ID = "mechanical/V-7109"

SHAPES = ("ellipsoid", "torispherical", "torus", "cone")

GEOMETRY = Source(
    title="Principal radii of curvature of an ellipsoid of revolution, a torispherical profile and a torus "
    "(differential geometry; Flügge, Stresses in Shells; pressure vessel texts)",
    license_status="public_domain",
    note="Ellipsoid with semi-axes a (radius) and b (depth): r_θ = √(a⁴ − x²·(a² − b²))/b and "
    "r_φ = r_θ³·b²/a⁴ at the distance x from the axis; the stresses at the crown, P·a²/(2·b·t), and at the "
    "equator, P·a/t·(1 − a²/(2·b²)), follow, as in Jawad's chapter cited for the membrane equations. "
    "Torus of bend radius R_0 and tube radius r: the stress around the tube is P·r/(2·t)·(x + R_0)/x and the "
    "stress along the bend is P·r/(2·t), from the equilibrium of the ring between the crown circle x = R_0 "
    "and x (not from the two general equations, whose axial equilibrium does not apply to a shell that "
    "does not close on the axis). Torispherical profile: sphere of radius L out to the junction circle, "
    "then a knuckle with r_φ = r_k and r_θ = x/sin φ. Derived here; the unit tests check the ellipsoid "
    "radii against numerical curvature of the profile and every shape against the equilibrium equation "
    "σ_φ/r_φ + σ_θ/r_θ = P/t.",
)


def _need(v, names: tuple[str, ...], shape: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shape {shape} needs {' and '.join(missing)}.",
            hint="ellipsoid: semi_major_axis, semi_minor_axis; torispherical: crown_radius, knuckle_radius, "
            "diameter; torus: bend_radius, tube_radius; cone: half_apex_angle.",
        )


def _outside(shape: str, x: float, low: float, high: float) -> CalcError:
    return CalcError(
        "invalid_value",
        f"{CALC_ID}: the distance from the axis ({x:g} mm) lies outside the {shape} ({low:g} to {high:g} mm).",
        hint="distance_from_axis is measured from the axis of revolution to the mid-surface point.",
    )


def radii(v) -> tuple[float, float | None, str]:
    """(r_θ, r_φ, region) at the point; r_φ None for a straight meridian."""
    shape, x = v["shape"], v["distance_from_axis"]
    if shape == "ellipsoid":
        _need(v, ("semi_major_axis", "semi_minor_axis"), shape)
        a, b = v["semi_major_axis"], v["semi_minor_axis"]
        if x > a:
            raise _outside(shape, x, 0.0, a)
        r_theta = math.sqrt(a**4 - x**2 * (a**2 - b**2)) / b
        return r_theta, r_theta**3 * b**2 / a**4, "ellipsoid"
    if shape == "torispherical":
        _need(v, ("crown_radius", "knuckle_radius", "diameter"), shape)
        crown, knuckle, radius = v["crown_radius"], v["knuckle_radius"], v["diameter"] / 2.0
        if not knuckle < radius <= crown:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a torispherical profile needs knuckle radius < D/2 ≤ crown radius "
                f"(got {knuckle:g}, {radius:g}, {crown:g} mm).",
                hint="diameter is the mean diameter of the cylinder the head joins.",
            )
        if x > radius:
            raise _outside(shape, x, 0.0, radius)
        offset = radius - knuckle  # distance of the knuckle centre from the axis
        x_junction = crown * offset / (crown - knuckle)
        if x <= x_junction:
            return crown, crown, "crown"
        sin_phi = (x - offset) / knuckle
        return x / sin_phi, knuckle, "knuckle"
    if shape == "cone":
        _need(v, ("half_apex_angle",), shape)
        if x <= 0.0:
            raise _outside(shape, x, 0.0, math.inf)
        return x / math.cos(math.radians(v["half_apex_angle"])), None, "cone"
    _need(v, ("bend_radius", "tube_radius"), shape)
    bend, tube = v["bend_radius"], v["tube_radius"]
    if tube >= bend:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tube radius ({tube:g} mm) must be smaller than the bend radius ({bend:g} mm).",
            hint="bend_radius is measured from the axis of revolution to the centre of the tube.",
        )
    if not bend - tube <= x <= bend + tube:
        raise _outside(shape, x, bend - tube, bend + tube)
    if x == bend:
        return math.inf, tube, "torus"
    return x * tube / (x - bend), tube, "torus"  # negative inside the crown circle


def stresses(p: float, t: float, v) -> tuple[float, float, float, float | None, str]:
    r_theta, r_phi, region = radii(v)
    if region == "torus":
        bend, tube, x = v["bend_radius"], v["tube_radius"], v["distance_from_axis"]
        return p * tube / (2.0 * t) * (x + bend) / x, p * tube / (2.0 * t), r_theta, r_phi, region
    meridional = p * r_theta / (2.0 * t)
    hoop = p * r_theta / t * (1.0 if r_phi is None else 1.0 - r_theta / (2.0 * r_phi))
    return meridional, hoop, r_theta, r_phi, region


def _formula(v, ctx):
    p, t = v["pressure"], v["thickness"]
    meridional, hoop, r_theta, r_phi, region = stresses(p, t, v)
    out = {
        "meridional_stress": meridional,
        "circumferential_stress": hoop,
        "equivalent_stress": math.sqrt(hoop * hoop - hoop * meridional + meridional * meridional),
        "stress_intensity": max(abs(hoop - meridional), abs(hoop), abs(meridional)),
    }
    if math.isfinite(r_theta):
        out["circumferential_radius"] = r_theta
    if r_phi is not None:
        out["meridional_radius"] = r_phi
    if region in ("crown", "knuckle"):
        ctx.warn("torispherical_region", f"The point lies in the {region} of the head.")
    if hoop < 0.0:
        ctx.warn(
            "compressive_hoop_stress",
            "The circumferential stress is compressive: a thin head can wrinkle here. "
            "Membrane theory gives the stress but not the buckling resistance.",
        )
    if region == "knuckle":
        ctx.warn(
            "knuckle_bending",
            "At the knuckle of a torispherical head the curvature jumps, so bending stresses of the same order "
            "as the membrane stress add to it; the membrane value is a guide only.",
        )
    smallest = min(abs(r) for r in (r_theta, r_phi) if r is not None and math.isfinite(r))
    if smallest / t < 10.0:
        ctx.warn(
            "thick_shell",
            f"The smallest radius of curvature is {smallest / t:.3g} times the thickness, below 10: membrane "
            "theory is approximate here.",
        )
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Membrane stress in ellipsoidal, torispherical, toroidal and conical shells",
        version="1.0.0",
        summary=(
            "Meridional and circumferential membrane stress under internal pressure at any point of an "
            "ellipsoidal head, a torispherical head (crown or knuckle), a torus (pipe bend, toroidal vessel) "
            "or a cone, with the radii of curvature at the point and the von Mises and Tresca values."
        ),
        keywords=(
            "membrane stress",
            "ellipsoidal head stress",
            "torispherical knuckle",
            "torus stress",
            "toroidal shell",
            "shell of revolution",
            "radius of curvature",
            "无力矩理论",
            "回转壳",
            "椭球壳",
            "碟形壳",
            "环壳",
            "薄膜应力",
        ),
        inputs=(
            Param("shape", "Shape of the shell.", kind="choice", choices=SHAPES),
            Param(
                "pressure", "Internal gauge pressure.", unit="MPa", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "distance_from_axis",
                "Distance of the point from the axis of revolution, to the mid-surface: 0 at the crown of a head, "
                "the mean radius at its edge; for a torus between R_0 − r (inside of the bend) and R_0 + r.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            _length("semi_major_axis", "Ellipsoid: mean radius at the equator (half the mean diameter).", "a"),
            _length("semi_minor_axis", "Ellipsoid: depth of the head to the mid-surface.", "b"),
            _length("crown_radius", "Torispherical: mean radius of the spherical crown.", "L"),
            _length("knuckle_radius", "Torispherical: mean radius of the knuckle.", "r_k"),
            _length("diameter", "Torispherical: mean diameter of the cylinder the head joins.", "D"),
            _length("bend_radius", "Torus: radius from the axis of revolution to the centre of the tube.", "R_0"),
            _length("tube_radius", "Torus: mean radius of the tube cross-section.", "r"),
            Param(
                "half_apex_angle",
                "Cone: half of the apex angle, measured from the axis.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=89.0,
            ),
        ),
        outputs=(
            Output("meridional_stress", "Membrane stress along the meridian.", "MPa", "σ_φ"),
            Output("circumferential_stress", "Membrane stress around the axis (hoop).", "MPa", "σ_θ"),
            Output("equivalent_stress", "von Mises equivalent of the two.", "MPa", "σ_e"),
            Output("stress_intensity", "Tresca stress intensity, radial stress taken as zero.", "MPa", "σ_int"),
            Output(
                "circumferential_radius",
                "Radius of curvature r_θ at the point (negative on the inside of a torus; left out at its crown "
                "circle, where it is infinite).",
                "mm",
                "r_θ",
                intermediate=True,
            ),
            Output("meridional_radius", "Radius of curvature r_φ of the meridian.", "mm", "r_φ", intermediate=True),
        ),
        formulas=(
            "σ_φ = P·r_θ/(2·t), σ_θ = (P·r_θ/t)·(1 − r_θ/(2·r_φ)) (ellipsoid, torispherical, cone)",
            "ellipsoid: r_θ = √(a⁴ − x²·(a² − b²))/b, r_φ = r_θ³·b²/a⁴",
            "torispherical: crown r_θ = r_φ = L for x ≤ L·(D/2 − r_k)/(L − r_k); knuckle r_φ = r_k, "
            "r_θ = x·r_k/(x − D/2 + r_k)",
            "torus: σ_φ = P·r/(2·t)·(x + R_0)/x, σ_θ = P·r/(2·t)",
            "cone: r_θ = x/cos α, r_φ = ∞",
            "σ_e = √(σ_θ² − σ_θ·σ_φ + σ_φ²)",
        ),
        assumptions=(
            "Thin shell under uniform internal pressure carrying load by membrane forces only.",
            "Heads and cones are closed on the axis; the torus is complete (or a bend far from its ends).",
            "For the torus σ_φ is the stress around the tube cross-section and σ_θ the stress along the bend.",
        ),
        limitations=(
            "No bending: not valid at the crown-knuckle and knuckle-cylinder junctions of a torispherical head, "
            "at the edge of any head, or at supports and nozzles (mechanical/V-2014 treats the simplest "
            "junctions).",
            "Compressive hoop stress is reported with a warning; wrinkling is not checked.",
            "Theory, not a code check: the code formulas for heads are mechanical/V-2101 and mechanical/V-2102.",
        ),
        sources=(MEMBRANE, GEOMETRY),
        related=("mechanical/V-2001", "mechanical/V-2101", "mechanical/V-2102", "mechanical/V-2014"),
        formula=_formula,
    )
)
