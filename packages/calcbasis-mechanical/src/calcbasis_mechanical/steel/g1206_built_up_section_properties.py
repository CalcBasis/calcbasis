"""mechanical/G-1206 — elastic properties of a section built up from rectangular plates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1206"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEEL_DENSITY = 7850.0  # kg/m³

MECHANICS = Source(
    title="Section properties of composite areas by the parallel-axis theorem (any mechanics of materials "
    "text, for example Gere & Timoshenko, Mechanics of Materials)",
    license_status="public_domain",
    note="I = Σ(b·h³/12 + A·d²) about the centroidal axes of the whole section; product of inertia "
    "I_xy = Σ A·d_x·d_y for rectangles with sides parallel to the axes.",
)


def read_plates(rows, calc_id: str, limit: int = 30) -> list[tuple[float, float, float, float]]:
    """(width, height, x, y) of each plate, checked for count."""
    if not 1 <= len(rows) <= limit:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} plate(s) given; {calc_id} takes 1 to {limit} plates.",
            hint=f"Give between one and {limit} rectangular plates.",
        )
    return [(row["width"], row["height"], row["x"], row["y"]) for row in rows]


def elastic_properties(plates: list[tuple[float, float, float, float]]) -> dict[str, float]:
    """Area, centroid, centroidal second moments and extreme fibre distances of a set of rectangles."""
    area = sum(b * h for b, h, _, _ in plates)
    cx = sum(b * h * x for b, h, x, _ in plates) / area
    cy = sum(b * h * y for b, h, _, y in plates) / area
    ix = sum(b * h**3 / 12.0 + b * h * (y - cy) ** 2 for b, h, _, y in plates)
    iy = sum(h * b**3 / 12.0 + b * h * (x - cx) ** 2 for b, h, x, _ in plates)
    ixy = sum(b * h * (x - cx) * (y - cy) for b, h, x, y in plates)
    return {
        "area": area,
        "cx": cx,
        "cy": cy,
        "ix": ix,
        "iy": iy,
        "ixy": ixy,
        "top": max(y + h / 2.0 for _, h, _, y in plates) - cy,
        "bottom": cy - min(y - h / 2.0 for _, h, _, y in plates),
        "right": max(x + b / 2.0 for b, _, x, _ in plates) - cx,
        "left": cx - min(x - b / 2.0 for b, _, x, _ in plates),
    }


def overlap_area(plates: list[tuple[float, float, float, float]]) -> float:
    """Total area shared by pairs of plates (zero when no two plates overlap)."""
    total = 0.0
    for i, (b1, h1, x1, y1) in enumerate(plates):
        for b2, h2, x2, y2 in plates[i + 1 :]:
            dx = min(x1 + b1 / 2.0, x2 + b2 / 2.0) - max(x1 - b1 / 2.0, x2 - b2 / 2.0)
            dy = min(y1 + h1 / 2.0, y2 + h2 / 2.0) - max(y1 - h1 / 2.0, y2 - h2 / 2.0)
            if dx > 1e-9 and dy > 1e-9:
                total += dx * dy
    return total


def plate_fields():
    return (
        Param("width", "Horizontal size of the plate (along x).", unit="mm", **_POS),
        Param("height", "Vertical size of the plate (along y).", unit="mm", **_POS),
        Param("x", "Horizontal position of the plate centre, from any datum.", unit="mm"),
        Param("y", "Vertical position of the plate centre, from any datum.", unit="mm"),
    )


def warn_overlap(plates, ctx) -> None:
    shared = overlap_area(plates)
    if shared > 0.0:
        ctx.warn(
            "plates_overlap",
            f"Some plates overlap ({shared:.0f} mm² counted twice). Check the plate positions.",
        )


def _formula(v, ctx):
    plates = read_plates(v["plates"], CALC_ID)
    warn_overlap(plates, ctx)
    p = elastic_properties(plates)
    return {
        "area": p["area"],
        "mass_per_length": p["area"] * 1.0e-6 * STEEL_DENSITY,
        "centroid_x": p["cx"],
        "centroid_y": p["cy"],
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "product_of_inertia": p["ixy"],
        "elastic_modulus_x_top": p["ix"] / p["top"],
        "elastic_modulus_x_bottom": p["ix"] / p["bottom"],
        "elastic_modulus_y": p["iy"] / max(p["left"], p["right"]),
        "radius_of_gyration_x": math.sqrt(p["ix"] / p["area"]),
        "radius_of_gyration_y": math.sqrt(p["iy"] / p["area"]),
        "top_distance": p["top"],
        "bottom_distance": p["bottom"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Properties of a section built up from rectangular plates",
        version="1.0.0",
        summary=(
            "Elastic section properties of any section made of rectangular plates with sides parallel to the "
            "axes: welded I, box, tee, channel, unsymmetric and cover-plated sections. Each plate is given by "
            "its width, height and the position of its centre. Returns the area, mass, centroid, second "
            "moments of area about the centroidal x and y axes, the product of inertia, the elastic section "
            "moduli to the top and bottom fibres, and the radii of gyration."
        ),
        keywords=(
            "built-up section properties",
            "composite area",
            "parallel axis theorem",
            "moment of inertia",
            "section modulus",
            "centroid",
            "welded section",
            "cover plate",
            "组合截面性质",
            "惯性矩",
            "截面模量",
            "形心",
            "平行移轴",
            "焊接截面",
        ),
        inputs=(
            Param(
                "plates",
                "Rectangular plates that make up the section, in any order.",
                kind="table",
                fields=plate_fields(),
            ),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("centroid_y", "Height of the centroid, from the same datum as the plates.", "mm", "y_c"),
            Output("centroid_x", "Horizontal position of the centroid, from the same datum.", "mm", "x_c"),
            Output("moment_of_inertia_x", "Second moment of area about the centroidal x axis.", "mm**4", "I_x"),
            Output("moment_of_inertia_y", "Second moment of area about the centroidal y axis.", "mm**4", "I_y"),
            Output(
                "product_of_inertia",
                "Product of inertia about the centroidal axes; zero with an axis of symmetry.",
                "mm**4",
                "I_xy",
            ),
            Output("elastic_modulus_x_top", "I_x over the distance to the top fibre.", "mm**3", "W_x,top"),
            Output("elastic_modulus_x_bottom", "I_x over the distance to the bottom fibre.", "mm**3", "W_x,bot"),
            Output("elastic_modulus_y", "I_y over the larger distance to a side fibre.", "mm**3", "W_y"),
            Output("radius_of_gyration_x", "√(I_x/A).", "mm", "i_x"),
            Output("radius_of_gyration_y", "√(I_y/A).", "mm", "i_y"),
            Output("top_distance", "Distance from the centroid to the top fibre.", "mm", intermediate=True),
            Output("bottom_distance", "Distance from the centroid to the bottom fibre.", "mm", intermediate=True),
        ),
        formulas=(
            "A = Σ b_i·h_i",
            "y_c = Σ(A_i·y_i)/A,   x_c = Σ(A_i·x_i)/A",
            "I_x = Σ[b_i·h_i³/12 + A_i·(y_i − y_c)²]",
            "I_y = Σ[h_i·b_i³/12 + A_i·(x_i − x_c)²]",
            "I_xy = Σ A_i·(x_i − x_c)·(y_i − y_c)",
            "W_x = I_x/c",
        ),
        assumptions=(
            "All plates are rectangles with sides parallel to the x and y axes, of the same material.",
            "Welds, fillets and root radii are ignored.",
        ),
        limitations=(
            "Holes cannot be entered. Inclined plates are not covered; use G-1207 with the outline instead.",
            "When the product of inertia is not zero, x and y are not principal axes; see G-1214.",
            "Torsion and warping constants are not calculated.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1201", "mechanical/G-1202", "mechanical/G-1208", "mechanical/G-1214"),
        formula=_formula,
    )
)
