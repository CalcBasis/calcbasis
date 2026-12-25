"""mechanical/A-1404 — weight and circle size of an extrusion (mechanics)."""

from __future__ import annotations

from math import dist, hypot, pi

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, bad, positive

CALC_ID = "mechanical/A-1404"


def _circle(points):
    """Radius of the smallest circle round the points: through two of them as a diameter, or through three."""
    unique = sorted(set(points))
    centre, radius = unique[0], 0.0
    for i, p in enumerate(unique):
        if dist(p, centre) <= radius * (1.0 + EPS):
            continue
        centre, radius = p, 0.0
        for j, q in enumerate(unique[:i]):
            if dist(q, centre) <= radius * (1.0 + EPS):
                continue
            centre, radius = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0), dist(p, q) / 2.0
            for r in unique[:j]:
                if dist(r, centre) <= radius * (1.0 + EPS):
                    continue
                ax, ay, bx, by = q[0] - p[0], q[1] - p[1], r[0] - p[0], r[1] - p[1]
                twice = 2.0 * (ax * by - ay * bx)
                one, two = ax * ax + ay * ay, bx * bx + by * by
                x, y = (by * one - ay * two) / twice, (ax * two - bx * one) / twice
                centre, radius = (p[0] + x, p[1] + y), hypot(x, y)
    return radius


def _formula(v, ctx):
    points = [(row["x"], row["y"]) for row in v["outline"]]
    if len(points) < 3:
        raise bad("The outline needs at least three points.", "Enter the corners in order round the section.")
    turn = side = 0.0
    for (a, b), (c, d) in zip(points, points[1:] + points[:1], strict=True):
        turn += a * d - c * b
        side += hypot(c - a, d - b)
    gross = abs(turn) / 2.0
    voids = sum(row["area"] * row["count"] for row in v["voids"] or ())
    inner = sum(row["perimeter"] * row["count"] for row in v["voids"] or ())
    area = gross - voids
    if area <= EPS * gross or gross <= 0.0:
        raise bad("Nothing is left of the section.", "Check the order of the corners and the areas of the voids.")
    diameter = 2.0 * _circle(points)
    mass = area * v["density"] / 1.0e6
    out = {
        "mass_per_length": mass,
        "area": area,
        "outer_perimeter": side,
        "total_perimeter": side + inner,
        "circle_diameter": diameter,
        "shape_factor": side / mass,
        "coating_area": side / 1.0e3,
    }
    if v["container_diameter"] is not None:
        out["extrusion_ratio"] = pi * v["container_diameter"] ** 2 / 4.0 / area
        if diameter > v["container_diameter"] * (1.0 + EPS):
            ctx.warn("too_large", "The section does not fit into the container of the press.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium extrusion: weight per metre, circle size and shape factor",
        version="1.0.0",
        summary=(
            "Mass per metre, perimeter, smallest circle round the section and shape factor of an aluminium "
            "extrusion, from the corners of its outline."
        ),
        keywords=(
            "aluminium extrusion weight per metre",
            "circumscribing circle diameter extrusion CCD",
            "aluminum extrusion shape factor perimeter weight",
            "铝合金 挤压型材 每米重量",
            "挤压型材 外接圆 形状系数",
        ),
        inputs=(
            Param(
                "outline",
                "Corners of the outer outline, in order round the section.",
                kind="table",
                symbol="i",
                max_rows=60,
                fields=(
                    Param("x", "Horizontal position.", unit="mm", symbol="x"),
                    Param("y", "Vertical position.", unit="mm", symbol="y"),
                ),
            ),
            Param(
                "voids",
                "Closed voids of a hollow section.",
                kind="table",
                symbol="j",
                required=False,
                max_rows=20,
                fields=(
                    positive("area", "Area of the void.", "mm**2", "A_v"),
                    positive("perimeter", "Perimeter of the void.", "mm", "u_v"),
                    positive("count", "Number of equal voids.", "1", "m", whole=True),
                ),
            ),
            positive(
                "density",
                "Density of the alloy.",
                "kg/m**3",
                "ρ",
                default=2700.0,
                default_reason="Value of GB 50429 and EN 1999-1-1; alloys differ by up to 3 %.",
            ),
            positive(
                "container_diameter",
                "Inside diameter of the container of the press, for the extrusion ratio.",
                "mm",
                "D_c",
                required=False,
            ),
        ),
        outputs=(
            Output("mass_per_length", "Mass per metre.", "kg/m", "m_l"),
            Output("area", "Area of the metal.", "mm**2", "A"),
            Output("circle_diameter", "Diameter of the smallest circle round the section.", "mm", "D"),
            Output("outer_perimeter", "Outer perimeter.", "mm", "u"),
            Output("total_perimeter", "Outer perimeter with the voids.", "mm", "u_t"),
            Output("shape_factor", "Outer perimeter over mass per metre.", "mm*m/kg", "F_s"),
            Output("coating_area", "Outer surface per metre, for anodising or paint.", "m**2/m", "A_c"),
            Output("extrusion_ratio", "Container area over metal area.", "1", "R_e"),
        ),
        formulas=(
            "A = |Σ(x_i·y_i+1 − x_i+1·y_i)|/2 − Σ(m·A_v)",
            "u = Σ√((x_i+1 − x_i)² + (y_i+1 − y_i)²), u_t = u + Σ(m·u_v)",
            "m_l = ρ·A",
            "D: smallest circle that holds all corners",
            "F_s = u/m_l, A_c = u·1 m",
            "R_e = π·D_c²/(4·A)",
        ),
        assumptions=(
            "The corners are sharp and the sides straight. Enter more points for round parts.",
            "The outline does not cross itself.",
        ),
        limitations=(
            (
                "Makers define the shape factor in different ways, some with the perimeter of the voids. "
                "Compare only like with like."
            ),
            ("What a press can make also depends on wall thickness, alloy and tongues in the shape; ask the maker."),
        ),
        sources=(
            Source(
                title="Area, perimeter and smallest enclosing circle of a polygon (own derivation)",
                license_status="own_derivation",
                note=(
                    "The area follows from the corner coordinates. The smallest circle rests on two corners as a "
                    "diameter or on three corners."
                ),
            ),
        ),
        related=(
            "mechanical/A-1401",
            "mechanical/A-9701",
        ),
        formula=_formula,
    )
)
