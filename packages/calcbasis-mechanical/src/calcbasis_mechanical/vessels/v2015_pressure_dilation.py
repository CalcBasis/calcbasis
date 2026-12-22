"""mechanical/V-2015 — radial growth and volume increase of a cylinder or sphere under internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-2015"

SHAPES = ("cylinder", "sphere")

DILATION = Source(
    title="Elastic strains of thin pressure shells from the membrane stresses and Hooke's law (strength of materials)",
    license_status="public_domain",
    note="Closed cylinder: hoop strain P·R·(1 − ν/2)/(E·t), axial strain P·R·(1 − 2·ν)/(2·E·t). Sphere: "
    "strain P·R·(1 − ν)/(2·E·t) in every direction. The radial growth is the hoop strain times the radius "
    "and the volume strain is twice the hoop strain plus the axial strain (three times the strain for a "
    "sphere). The two radial growths were checked on 2026-12-17 against equations 4 and 7 of the MIT "
    "OpenCourseWare notes 22.314J, Structural design notes topic C, appendix 1, which carry an extra term "
    "ν·t/R for the radial stress that thin-shell theory drops.",
    url="https://ocw.mit.edu/courses/22-314j-structural-mechanics-in-nuclear-power-technology-fall-2006/",
)


def strains(shape: str, p: float, radius: float, t: float, e_mod: float, nu: float) -> tuple[float, float]:
    """(hoop strain, axial or second strain)."""
    if shape == "sphere":
        s = p * radius * (1.0 - nu) / (2.0 * e_mod * t)
        return s, s
    return p * radius * (1.0 - nu / 2.0) / (e_mod * t), p * radius * (1.0 - 2.0 * nu) / (2.0 * e_mod * t)


def _formula(v, ctx):
    shape, p, radius, t = v["shape"], v["pressure"], v["mean_radius"], v["thickness"]
    e_mod, nu, length = v["elastic_modulus"] * 1e3, v["poisson_ratio"], v["length"]
    if t >= 2.0 * radius:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than twice the mean radius ({radius:g} mm), so the inside "
            "radius would be zero or negative. No result is returned.",
            hint="Check the units, and whether a diameter was given as the radius.",
        )
    hoop, axial = strains(shape, p, radius, t, e_mod, nu)
    volume_strain = 2.0 * hoop + axial
    out = {
        "radial_growth": hoop * radius,
        "diameter_growth": 2.0 * hoop * radius,
        "circumferential_strain": hoop,
        "volume_strain": volume_strain,
    }
    inside = radius - t / 2.0
    if shape == "sphere":
        if length is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a sphere has no length.",
                hint="Leave length out for a sphere.",
            )
        out["volume_increase"] = volume_strain * 4.0 / 3.0 * math.pi * inside**3 / 1e6
    elif length is not None:
        out["length_growth"] = axial * length * 1e3
        out["volume_increase"] = volume_strain * math.pi * inside**2 * length * 1e3 / 1e6
    if radius / t < 10.0:
        ctx.warn(
            "thick_shell",
            f"R/t = {radius / t:.3g} is below 10: the thin-shell strains are approximate; the bore of a thick "
            "cylinder grows more than this (Lamé, mechanical/V-2004).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radial growth and volume increase of a shell under pressure",
        version="1.1.0",
        summary=(
            "Elastic radial growth, strain and increase of contained volume of a thin cylindrical or spherical "
            "shell under internal pressure, for clearances, strain-gauge checks and the extra liquid a vessel "
            "takes during a pressure test."
        ),
        keywords=(
            "radial growth",
            "radial displacement",
            "dilation",
            "volume expansion",
            "volumetric expansion",
            "hydrotest volume",
            "径向位移",
            "容积膨胀",
            "容积变形",
            "直径增大",
        ),
        inputs=(
            Param("shape", "Cylinder with closed ends, or sphere.", kind="choice", choices=SHAPES),
            Param(
                "pressure", "Internal gauge pressure.", unit="MPa", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "mean_radius", "Mean radius of the shell.", unit="mm", symbol="R", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            ELASTIC_MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "length",
                "Cylinder: length of the shell, for its growth in length and the volume increase (optional).",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("radial_growth", "Increase of the radius.", "mm", "δ"),
            Output("diameter_growth", "Increase of the diameter.", "mm", "ΔD"),
            Output("volume_increase", "Increase of the contained volume.", "L", "ΔV"),
            Output("length_growth", "Increase of the length of the cylinder.", "mm", "ΔL"),
            Output("volume_strain", "Volume increase over the volume.", "", "ΔV/V"),
            Output("circumferential_strain", "Hoop strain.", "", "ε_θ", intermediate=True),
        ),
        formulas=(
            "cylinder: ε_θ = P·R·(1 − ν/2)/(E·t), ε_x = P·R·(1 − 2·ν)/(2·E·t)",
            "sphere: ε = P·R·(1 − ν)/(2·E·t)",
            "δ = ε_θ·R, ΔD = 2·δ, ΔL = ε_x·L",
            "ΔV/V = 2·ε_θ + ε_x (cylinder), 3·ε (sphere); V from the inside radius R − t/2",
        ),
        assumptions=(
            "Thin elastic shell far from heads, supports and other restraints; closed ends carry the pressure "
            "thrust through the cylinder wall.",
            "Uniform temperature; the growth from heating is separate (mechanical/P-601).",
        ),
        limitations=(
            "The heads of a cylindrical vessel grow differently and are not included in the volume; the "
            "compressibility of the liquid, usually the larger part of the test volume, is in mechanical/P-231.",
            "R/t below 10 gives a warning.",
        ),
        sources=(DILATION,),
        related=("mechanical/P-231", "mechanical/V-2001", "mechanical/V-2014", "mechanical/V-1301"),
        formula=_formula,
    )
)
