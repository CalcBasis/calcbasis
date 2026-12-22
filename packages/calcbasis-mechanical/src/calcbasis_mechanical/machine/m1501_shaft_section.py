"""mechanical/M-1501 — section properties of a round shaft with keyways or flats."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER
from ._strength import need, optional

CALC_ID = "mechanical/M-1501"
INTEGRALS = Source(
    title="Section properties of a circle with a slot or a flat",
    license_status="own_derivation",
    note="Exact integrals over the removed piece between the circle and the bottom of the keyway or the flat, with the shift "
    "of the centroid (Steiner). No tabulated values.",
)


def _piece(radius: float, half: float, floor: float) -> tuple[float, float, float, float]:
    """(area, first moment, I about x, I about y) of the piece |x| < half between y = floor and the circle."""
    r2, root, arc = radius**2, math.sqrt(max(radius**2 - half**2, 0.0)), math.asin(min(half / radius, 1.0))
    area = half * root + r2 * arc - 2.0 * half * floor
    first = (r2 - floor**2) * half - half**3 / 3.0
    about_x = 2.0 / 3.0 * (half * (5.0 * r2 - 2.0 * half**2) * root / 8.0 + 3.0 * r2**2 * arc / 8.0 - floor**3 * half)
    about_y = (r2**2 * arc - half * root * (r2 - 2.0 * half**2)) / 4.0 - 2.0 * floor * half**3 / 3.0
    return area, first, about_x, about_y


def _formula(v, ctx):
    radius, bore, kind = v["outer_diameter"] / 2.0, v["inner_diameter"] / 2.0, v["feature"]
    area = math.pi * (radius**2 - bore**2)
    full = math.pi / 4.0 * (radius**4 - bore**4)
    about_x = about_y = full
    centre, top, whole = 0.0, radius, area
    if kind != "none":
        need(CALC_ID, v, "a keyway or a flat", "depth")
        floor = radius - v["depth"]
        if floor <= bore:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the keyway or flat reaches the {'bore' if bore else 'middle of the shaft'}.",
                hint="Give the depth from the full circle down to the bottom of the keyway or to the flat.",
            )
        if kind.endswith(("keyway", "keyways")):
            need(CALC_ID, v, "a keyway", "width")
            half = v["width"] / 2.0
            if half >= radius or math.sqrt(radius**2 - half**2) <= floor:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the keyway is so wide that it has no side walls.",
                    hint="Check width and depth, or use a flat.",
                )
            edge = math.sqrt(radius**2 - half**2)
        else:
            half, edge = math.sqrt(radius**2 - floor**2), floor
        count = 2 if kind.startswith("two") else 1
        cut, first, cut_x, cut_y = _piece(radius, half, floor)
        area -= count * cut
        about_x -= count * cut_x
        about_y -= count * cut_y
        if count == 1:
            centre = -first / area
            about_x -= area * centre**2
            top = max(edge - centre, radius + centre)
        else:
            top = edge
    modulus_x, modulus_y = about_x / top, about_y / radius
    smallest = min(modulus_x, modulus_y)
    out = {
        "area": area,
        "second_moment_x": about_x,
        "second_moment_y": about_y,
        "section_modulus_x": modulus_x,
        "section_modulus_y": modulus_y,
        "polar_moment": about_x + about_y,
        "radius_of_gyration": math.sqrt(min(about_x, about_y) / area),
        "centroid_shift": -centre,
        "area_share": 100.0 * area / whole,
        "modulus_share": 100.0 * smallest * radius / full,
        "mass_per_length": area * v["density"] / 1e6,
    }
    if v["bending_moment"] is not None:
        out["bending_stress"] = v["bending_moment"] * 1e3 / smallest
    if kind != "none":
        ctx.warn(
            "no_torsion_constant",
            "The polar moment is not the torsion constant of a section with keyways or flats; it gives too little twist.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft section with keyways or flats",
        version="1.0.0",
        summary="Area, second moments, section moduli and centroid of a solid or hollow shaft with one or two keyways or flats, "
        "compared with the full round section.",
        keywords=(
            "shaft section modulus",
            "keyway section",
            "shaft with flat",
            "d-shaft",
            "hollow shaft properties",
            "带键槽轴截面",
            "抗弯截面系数",
            "削平轴",
            "双键槽",
        ),
        inputs=(
            OUTER_DIAMETER,
            INNER_DIAMETER,
            Param(
                "feature",
                "What is cut out of the round section. Two keyways or flats lie opposite each other.",
                kind="choice",
                choices=("none", "one_keyway", "two_keyways", "one_flat", "two_flats"),
                default="one_keyway",
                default_reason="the most common shaft end",
            ),
            optional("width", "Width of the keyway.", "mm", "b"),
            optional("depth", "Depth of the keyway or flat, from the full circle.", "mm", "t"),
            Param(
                "density",
                "Density of the shaft.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional("bending_moment", "Bending moment in the weaker direction.", "N*m", "M"),
        ),
        outputs=(
            Output("area", "Area.", "mm**2", "A"),
            Output("second_moment_x", "Second moment for bending towards the cut-out.", "mm**4", "I_x"),
            Output("second_moment_y", "Second moment for bending across the cut-out.", "mm**4", "I_y"),
            Output("section_modulus_x", "Section modulus for bending towards the cut-out.", "mm**3", "Z_x"),
            Output("section_modulus_y", "Section modulus for bending across the cut-out.", "mm**3", "Z_y"),
            Output("bending_stress", "Nominal bending stress with the smaller modulus.", "MPa", "σ_b"),
            Output("polar_moment", "Polar second moment.", "mm**4", "I_p"),
            Output("radius_of_gyration", "Smaller radius of gyration.", "mm", "i"),
            Output("centroid_shift", "Shift of the centroid away from the cut-out.", "mm", "y_s"),
            Output("area_share", "Area left of the round section.", "percent", "A_rel"),
            Output("modulus_share", "Smaller section modulus over that of the round section.", "percent", "Z_rel"),
            Output("mass_per_length", "Mass per metre.", "kg/m", "m_L"),
        ),
        formulas=(
            "r = d/2, y_0 = r − t; keyway: a = b/2, flat: a = √(r² − y_0²)",
            "A = π·(r² − r_i²) − k·∫(√(r² − x²) − y_0)dx, −a ≤ x ≤ a",
            "I_x = π/4·(r⁴ − r_i⁴) − k·⅓·∫((r² − x²)^1.5 − y_0³)dx − A·y_s²",
            "I_y = π/4·(r⁴ − r_i⁴) − k·∫x²·(√(r² − x²) − y_0)dx",
            "y_s = ½·∫(r² − x² − y_0²)dx/A for k = 1, y_s = 0 for k = 2",
            "Z_x = I_x/y_max, Z_y = I_y/r, σ_b = M/min(Z_x, Z_y)",
            "I_p = I_x + I_y, i = √(min(I_x, I_y)/A), m_L = ρ·A",
        ),
        assumptions=("The corners of the keyway are sharp and its floor is flat.",),
        limitations=(
            "Nominal values: the stress concentration at the keyway is not included.",
            "For torsion of a shaft with flats or keyways these values do not hold.",
            "Bending in a slanted direction can give a slightly higher stress than in the two main directions.",
        ),
        checks=(
            BORE_CHECK,
            Check(
                "depth_below_radius",
                "hard",
                "The depth must be smaller than the radius of the shaft (t < d/2).",
                lambda v: v["depth"] is None or v["depth"] < v["outer_diameter"] / 2.0,
            ),
        ),
        sources=(INTEGRALS,),
        related=("mechanical/M-1502", "mechanical/M-2005", "mechanical/M-2205"),
        formula=_formula,
    )
)
