"""mechanical/A-2303 — torsional and flexural-torsional buckling (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    available,
    column_stress,
    errata_2015,
    lecture,
    optional_load,
)
from ._en1999 import EPS, bad, choice, load, passes, positive

CALC_ID = "mechanical/A-2303"


def _lowest(fx, fy, fz, x, y):
    """Lowest root of the cubic (E.2-6); x and y are the offsets over the polar radius, squared."""

    def cubic(f):
        return (f - fx) * (f - fy) * (f - fz) - f**2 * (f - fy) * x - f**2 * (f - fx) * y

    # The cubic is -fx·fy·fz at zero and not negative at the smallest of the three stresses.
    low, high = 0.0, min(fx, fy, fz)
    for _ in range(200):
        middle = 0.5 * (low + high)
        if cubic(middle) < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    area, ix, iy, modulus = v["area"], v["inertia_x"], v["inertia_y"], v["modulus"]
    x0, y0 = v["shear_centre_x"], v["shear_centre_y"]
    kind = v["symmetry"]
    if kind == "double" and (x0 > 0.0 or y0 > 0.0):
        raise bad("A doubly symmetric section has its shear centre at the centroid.", "Leave the two offsets out.")
    if kind == "single" and (x0 > 0.0 or y0 <= 0.0):
        raise bad(
            "Here y is the axis of symmetry, so the shear centre has an offset along y only.",
            "Enter shear_centre_y, and swap the axes if needed.",
        )
    polar = x0**2 + y0**2 + (ix + iy) / area
    twist = pi**2 * modulus * v["warping"] / v["length_z"] ** 2 + v["shear_modulus"] * v["torsion"]
    slender_x, slender_y = v["length_x"] / sqrt(ix / area), v["length_y"] / sqrt(iy / area)
    fx, fy = pi**2 * modulus / slender_x**2, pi**2 * modulus / slender_y**2
    fz = twist / (area * polar)
    if kind == "double":
        elastic = fz
    elif kind == "single":
        h = 1.0 - y0**2 / polar
        total = fy + fz
        elastic = total / (2.0 * h) * (1.0 - sqrt(max(0.0, 1.0 - 4.0 * fy * fz * h / total**2)))
    else:
        elastic = _lowest(fx, fy, fz, x0**2 / polar, y0**2 / polar)
    slenderness = pi * sqrt(modulus / elastic)
    largest = max(slenderness, slender_x, slender_y)
    stress = column_stress(largest, v["temper"], v["compressive_yield"], modulus)[0]
    out = {
        "slenderness": slenderness,
        "elastic_stress": elastic,
        "largest_slenderness": largest,
        "member_stress": stress,
        "available_strength": available(stress, "buckling", v["method"]) * area / 1.0e3,
        "slenderness_x": slender_x,
        "slenderness_y": slender_y,
        "twist_stress": fz,
        "polar_radius": sqrt(polar),
    }
    if slenderness >= largest * (1.0 - EPS):
        ctx.warn("twisting_governs", "The member twists before it bends out sideways.")
    if v["compression"] is not None:
        out["utilization"] = v["compression"] / out["available_strength"]
        passes(ctx, out["utilization"], "The member")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional and flexural-torsional buckling of aluminium columns (US manual 2020)",
        version="1.0.0",
        summary=(
            "Elastic stress at which an open aluminium section twists, alone or with bending, the equivalent slenderness and "
            "the member strength, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum flexural-torsional buckling ADM E.2.2",
            "aluminum channel angle tee column twisting equivalent slenderness",
            "torsional buckling aluminum I beam column",
            "铝合金 弯扭屈曲 美标 等效长细比",
            "铝合金 槽铝 角铝 扭转屈曲 美标",
        ),
        inputs=(
            choice(
                "symmetry",
                "Section: double (two axes of symmetry), single (y is the axis of symmetry) or none.",
                "double",
                "single",
                "none",
            ),
            positive("area", "Gross area.", "mm**2", "A_g"),
            positive("inertia_x", "Second moment of area about the x axis.", "mm**4", "I_x"),
            positive("inertia_y", "Second moment of area about the y axis.", "mm**4", "I_y"),
            positive("torsion", "Torsion constant.", "mm**4", "J"),
            load("warping", "Warping constant. Enter 0 for angles, tees and crosses.", "mm**6", "C_w"),
            positive("length_x", "Length between supports for bending about x.", "mm", "L_x"),
            positive("length_y", "Length between supports for bending about y.", "mm", "L_y"),
            positive("length_z", "Length between points that stop twisting.", "mm", "L_z"),
            load(
                "shear_centre_x",
                "Distance from the centroid to the shear centre along x.",
                "mm",
                "x_o",
                default=0.0,
                default_reason="No offset along x.",
            ),
            load(
                "shear_centre_y",
                "Distance from the centroid to the shear centre along y.",
                "mm",
                "y_o",
                default=0.0,
                default_reason="No offset along y.",
            ),
            TEMPER,
            COMPRESSIVE_YIELD,
            MODULUS,
            positive(
                "shear_modulus",
                "Shear modulus.",
                "MPa",
                "G",
                default=26200.0,
                default_reason="3800 ksi, the value of the specification.",
            ),
            METHOD,
            optional_load("compression", "Compression in the member.", "kN", "P_r"),
        ),
        outputs=(
            Output("available_strength", "Compression that the member may carry.", "kN", "P_a"),
            Output("slenderness", "Equivalent slenderness for twisting.", "1", "λ_e"),
            Output("largest_slenderness", "Largest slenderness, for A-2302.", "1", "λ"),
            Output("elastic_stress", "Elastic stress for twisting, alone or with bending.", "MPa", "F_e"),
            Output("member_stress", "Nominal stress for member buckling.", "MPa", "F_c"),
            Output("utilization", "Compression over strength.", "1", "U"),
            Output("slenderness_x", "Slenderness for bending about x.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness for bending about y.", "1", "λ_y", intermediate=True),
            Output("twist_stress", "Elastic stress for twisting alone.", "MPa", "F_ez", intermediate=True),
            Output("polar_radius", "Polar radius about the shear centre.", "mm", "r_o", intermediate=True),
        ),
        formulas=(
            "r_o² = x_o² + y_o² + (I_x + I_y)/A_g",
            "λ_x = L_x/sqrt(I_x/A_g), λ_y = L_y/sqrt(I_y/A_g)",
            "F_ex = π²·E/λ_x², F_ey = π²·E/λ_y², F_ez = (G·J + π²·E·C_w/L_z²)/(A_g·r_o²)",
            "F_e = F_ez (double)",
            "F_e = (F_ey + F_ez)/(2·H)·(1 − sqrt(1 − 4·F_ey·F_ez·H/(F_ey + F_ez)²)), H = 1 − y_o²/r_o² (single)",
            "(F_e − F_ex)·(F_e − F_ey)·(F_e − F_ez) − F_e²·(F_e − F_ey)·(x_o/r_o)² − F_e²·(F_e − F_ex)·(y_o/r_o)² = 0 (none)",
            "λ_e = π·sqrt(E/F_e), λ = max(λ_e, λ_x, λ_y)",
            "F_c = F_c(λ) of A-2302",
            "P_a = F_c·A_g/1.65 (asd), 0.90·F_c·A_g (lrfd)",
            "U = P_r/P_a",
        ),
        assumptions=(ADM_NOTE, CONSTANTS_NOTE, "x and y are the principal axes. The effective length factors are 1."),
        limitations=(
            "Only member buckling of metal without welds. Local buckling and welds are in A-2302.",
            "For an angle use the principal axes, not axes along the legs.",
        ),
        sources=(
            errata_2015("E.2.2", "Elastic stresses for the three kinds of section."),
            lecture("Slides 31 to 36", "Worked example of an I-section."),
        ),
        related=("mechanical/A-2302", "mechanical/A-2204", "mechanical/A-2403"),
        formula=_formula,
    )
)
