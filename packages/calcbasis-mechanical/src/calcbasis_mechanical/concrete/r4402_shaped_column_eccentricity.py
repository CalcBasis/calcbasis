"""mechanical/R-4402 — Eccentricity factor of L-, T- and cross-shaped columns (JGJ 149)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)
from ._prestress import signed
from ._shaped import SCOPE_SHAPED, jgj149, limbs

CALC_ID = "mechanical/R-4402"


def _formula(v, ctx):
    hc, bc, bf, hf = v["web_length"], v["web_thickness"], v["flange_length"], v["flange_thickness"]
    limbs(CALC_ID, ctx, ((hc, bc), (bf, hf)))
    # area and place of the centre of the limb along x and of the rest of the limb along y
    if v["shape"] == "cross":
        parts = (
            (bf, hf, 0.0, 0.0),
            (bc, (hc - hf) / 2.0, 0.0, (hc + hf) / 4.0),
            (bc, (hc - hf) / 2.0, 0.0, -(hc + hf) / 4.0),
        )
    else:
        side = bc / 2.0 if v["shape"] == "l" else bf / 2.0
        parts = ((bf, hf, bf / 2.0, hf / 2.0), (bc, hc - hf, side, (hc + hf) / 2.0))
    area = sum(w * h for w, h, _, _ in parts)
    x0 = sum(w * h * x for w, h, x, _ in parts) / area
    y0 = sum(w * h * y for w, h, _, y in parts) / area
    along_x = sum(h * w**3 / 12.0 + w * h * (x - x0) ** 2 for w, h, x, _ in parts)
    along_y = sum(w * h**3 / 12.0 + w * h * (y - y0) ** 2 for w, h, _, y in parts)
    mixed = sum(w * h * (x - x0) * (y - y0) for w, h, x, y in parts)
    spread = math.hypot((along_x - along_y) / 2.0, mixed)
    least = math.sqrt(((along_x + along_y) / 2.0 - spread) / area)
    force, mx, my = v["force"], v["moment_x"], v["moment_y"]
    first = 1000.0 * math.hypot(mx, my) / force
    if first > 0.0:
        angle = math.atan2(mx, my)
    else:  # no moment: the direction in which the section is weakest
        angle = math.atan2(-2.0 * mixed, along_y - along_x) / 2.0 if spread > 1e-9 * along_x else 0.0
    cos, sin = math.cos(angle), math.sin(angle)
    inertia = along_x * cos**2 + along_y * sin**2 + 2.0 * mixed * sin * cos
    radius = math.sqrt(inertia / area)
    extra = max(20.0, 0.15 * least)
    start = first + extra
    slender = 1000.0 * v["free_length"] / radius
    if slender > 70.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness is {slender:.3g}. JGJ 149, 5.1.4 ends at 70.",
            hint="Use longer limbs or a shorter column.",
        )
    share = start / radius
    curve = (0.232 + 0.604 * share - 0.106 * share**2) / 6000.0
    factor = 1.0 if slender <= 17.5 * (1.0 + 1e-12) else max(1.0 + slender**2 * curve / share, 1.0)
    if share > 2.425 and slender > 17.5:
        ctx.warn(
            "large_eccentricity", "The eccentricity is larger than in the tests behind the formula (e_0/r up to 2.425)."
        )
    return {
        "factor": factor,
        "eccentricity": factor * start,
        "start_eccentricity": start,
        "extra_eccentricity": extra,
        "direction": math.degrees(angle),
        "radius": radius,
        "least_radius": least,
        "slenderness": slender,
        "design_moment_x": force * factor * start * sin / 1000.0,
        "design_moment_y": force * factor * start * cos / 1000.0,
        "area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Eccentricity factor of L-, T- and cross-shaped columns (JGJ 149)",
        version="1.0.0",
        summary="Raises the eccentricity of the force on an L-, T- or cross-shaped column for the bending of the column itself, in the direction in which the two moments act together, to JGJ 149.",
        keywords=(
            "L-shaped column",
            "T-shaped column",
            "cross-shaped column",
            "second-order effect",
            "biaxial eccentricity",
            "radius of gyration",
            "异形柱",
            "偏心距增大系数",
            "L形柱",
            "T形柱",
            "十字形柱",
            "双向偏心受压",
            "JGJ 149",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the section. l: the limbs meet at the lower left corner. t: the limb along x is at the bottom. cross: the limbs cross in the middle.",
                kind="choice",
                choices=("l", "t", "cross"),
            ),
            positive("web_length", "Length of the limb along y, the whole side of the section.", "mm", "h_c"),
            positive("web_thickness", "Thickness of the limb along y.", "mm", "b_c"),
            positive("flange_length", "Length of the limb along x, the whole side of the section.", "mm", "b_f"),
            positive("flange_thickness", "Thickness of the limb along x.", "mm", "h_f"),
            positive("force", "Axial compression of the column, design value.", "kN", "N"),
            signed(
                "moment_x",
                "Moment about the x axis, design value. Above zero the force lies above the centre.",
                "kN*m",
                "M_x",
                0.0,
                "no moment about x",
            ),
            signed(
                "moment_y",
                "Moment about the y axis, design value. Above zero the force lies to the right of the centre.",
                "kN*m",
                "M_y",
                0.0,
                "no moment about y",
            ),
            positive("free_length", "Distance between the points that hold the column in this direction.", "m", "l_c"),
        ),
        outputs=(
            Output("factor", "Factor of the eccentricity.", "1", "η_α"),
            Output("eccentricity", "Eccentricity to design for, with the factor.", "mm", "e"),
            Output("start_eccentricity", "Eccentricity before the factor.", "mm", "e_i"),
            Output("extra_eccentricity", "Added eccentricity.", "mm", "e_a"),
            Output("direction", "Direction of the eccentricity, from the x axis against the clock.", "deg", "α"),
            Output("radius", "Radius of gyration in this direction.", "mm", "r_α"),
            Output("least_radius", "Least radius of gyration of the section.", "mm", "r_min"),
            Output("slenderness", "Slenderness.", "1", "λ_α"),
            Output("design_moment_x", "Moment about x for the design of the section.", "kN*m", "M_xd"),
            Output("design_moment_y", "Moment about y for the design of the section.", "kN*m", "M_yd"),
            Output("area", "Area of the section.", "mm**2", "A"),
        ),
        formulas=(
            "η_α = 1 + (l_c/r_α)²·C/(e_i/r_α)",
            "C = (0.232 + 0.604·e_i/r_α − 0.106·(e_i/r_α)²)/6000",
            "e_i = √(M_x² + M_y²)/N + e_a, e_a = max(20 mm, 0.15·r_min)",
            "r_α = √(I_α/A), I_α = I_y·cos²α + I_x·sin²α + 2·I_xy·sin(α)·cos(α)",
            "tan(α) = M_x/M_y",
            "η_α = 1 if l_c/r_α ≤ 17.5; l_c/r_α ≤ 70",
        ),
        assumptions=(
            "The section is concrete without cracks. The bars do not count in the radius.",
            "Without any moment the column is taken to bend in its weakest direction.",
        ),
        limitations=(
            SCOPE_SHAPED,
            "Z-shaped columns are not covered.",
            "The strength of the section needs a check with two moments, which adds up small pieces of the section (5.1.2). Use the design moments given here.",
            "The effect of a storey that sways must be in the moments already (4.3.5).",
        ),
        sources=(
            jgj149("5.1.2 and 5.1.4", "Eccentricity, factor and slenderness."),
            statics,
        ),
        related=(
            "mechanical/R-4101",
            "mechanical/R-4403",
            "mechanical/R-4404",
        ),
        formula=_formula,
    )
)
