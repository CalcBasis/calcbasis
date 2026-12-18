"""mechanical/G-1207 — properties of a polygonal section from the coordinates of its corners."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1214_principal_axes import principal

CALC_ID = "mechanical/G-1207"

GREEN = Source(
    title="Area, centroid and second moments of a polygon from its vertex coordinates, by Green's theorem "
    "(the surveyor's or shoelace formulas; for example Steger, On the calculation of arbitrary moments of "
    "polygons, 1996)",
    license_status="public_domain",
    note="With c_i = x_i·y_(i+1) − x_(i+1)·y_i summed over the edges of a simple polygon: A = Σc/2; "
    "x_c = Σ(x_i + x_(i+1))·c/(6·A); I_x about the origin = Σ(y_i² + y_i·y_(i+1) + y_(i+1)²)·c/12; "
    "I_xy about the origin = Σ(x_i·y_(i+1) + 2·x_i·y_i + 2·x_(i+1)·y_(i+1) + x_(i+1)·y_i)·c/24.",
)


def polygon_properties(points: list[tuple[float, float]]) -> dict[str, float]:
    """Area, centroid and centroidal second moments of a simple polygon (either sense of rotation)."""
    area2 = sx = sy = ixx = iyy = ixy = 0.0
    count = len(points)
    for i in range(count):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % count]
        cross = x0 * y1 - x1 * y0
        area2 += cross
        sx += (x0 + x1) * cross
        sy += (y0 + y1) * cross
        ixx += (y0**2 + y0 * y1 + y1**2) * cross
        iyy += (x0**2 + x0 * x1 + x1**2) * cross
        ixy += (x0 * y1 + 2.0 * x0 * y0 + 2.0 * x1 * y1 + x1 * y0) * cross
    area = area2 / 2.0
    if abs(area) < 1e-12:
        raise CalcError(
            "invalid_value",
            "The corners enclose no area.",
            hint="List the corners in order around the outline; they must not all lie on one line.",
        )
    cx, cy = sx / (6.0 * area), sy / (6.0 * area)
    sign = 1.0 if area > 0.0 else -1.0
    area = abs(area)
    return {
        "area": area,
        "cx": cx,
        "cy": cy,
        "ix": sign * ixx / 12.0 - area * cy**2,
        "iy": sign * iyy / 12.0 - area * cx**2,
        "ixy": sign * ixy / 24.0 - area * cx * cy,
    }


def _formula(v, ctx):
    rows = v["corners"]
    if not 3 <= len(rows) <= 60:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} corner(s) given; {CALC_ID} takes 3 to 60 corners.",
            hint="Give the corners of the outline in order, between 3 and 60 of them.",
        )
    points = [(row["x"], row["y"]) for row in rows]
    p = polygon_properties(points)
    top = max(y for _, y in points) - p["cy"]
    bottom = p["cy"] - min(y for _, y in points)
    side = max(max(x for x, _ in points) - p["cx"], p["cx"] - min(x for x, _ in points))
    major, minor, angle = principal(p["ix"], p["iy"], p["ixy"])
    return {
        "area": p["area"],
        "centroid_x": p["cx"],
        "centroid_y": p["cy"],
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "product_of_inertia": p["ixy"],
        "elastic_modulus_x_top": p["ix"] / top,
        "elastic_modulus_x_bottom": p["ix"] / bottom,
        "elastic_modulus_y": p["iy"] / side,
        "radius_of_gyration_x": math.sqrt(p["ix"] / p["area"]),
        "radius_of_gyration_y": math.sqrt(p["iy"] / p["area"]),
        "principal_inertia_major": major,
        "principal_inertia_minor": minor,
        "principal_angle": angle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Properties of a polygonal section from corner coordinates",
        version="1.0.0",
        summary=(
            "Area, centroid, second moments of area, product of inertia, elastic section moduli and principal "
            "axes of any section whose outline is a polygon, from the coordinates of its corners listed in "
            "order around the outline. Suits sections with inclined sides that cannot be split into upright "
            "rectangles: tapered flanges, trapezoids, triangles and hoppers."
        ),
        keywords=(
            "polygon section properties",
            "coordinate method",
            "shoelace formula",
            "arbitrary section",
            "moment of inertia polygon",
            "centroid of polygon",
            "principal axes",
            "任意多边形截面",
            "坐标法",
            "惯性矩",
            "形心",
            "主轴",
            "截面性质",
        ),
        inputs=(
            Param(
                "corners",
                "Corners of the outline, in order around it (clockwise or anticlockwise). The last corner "
                "joins back to the first.",
                kind="table",
                fields=(
                    Param("x", "Horizontal coordinate.", unit="mm"),
                    Param("y", "Vertical coordinate.", unit="mm"),
                ),
            ),
        ),
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("centroid_x", "Horizontal coordinate of the centroid.", "mm", "x_c"),
            Output("centroid_y", "Vertical coordinate of the centroid.", "mm", "y_c"),
            Output("moment_of_inertia_x", "Second moment of area about the centroidal x axis.", "mm**4", "I_x"),
            Output("moment_of_inertia_y", "Second moment of area about the centroidal y axis.", "mm**4", "I_y"),
            Output("product_of_inertia", "Product of inertia about the centroidal axes.", "mm**4", "I_xy"),
            Output("principal_inertia_major", "Larger principal second moment of area.", "mm**4", "I_1"),
            Output("principal_inertia_minor", "Smaller principal second moment of area.", "mm**4", "I_2"),
            Output("principal_angle", "Angle from the x axis to the major principal axis, anticlockwise.", "deg", "α"),
            Output("elastic_modulus_x_top", "I_x over the distance to the top corner.", "mm**3", "W_x,top"),
            Output("elastic_modulus_x_bottom", "I_x over the distance to the bottom corner.", "mm**3", "W_x,bot"),
            Output("elastic_modulus_y", "I_y over the larger distance to a side corner.", "mm**3", "W_y"),
            Output("radius_of_gyration_x", "√(I_x/A).", "mm", "i_x", intermediate=True),
            Output("radius_of_gyration_y", "√(I_y/A).", "mm", "i_y", intermediate=True),
        ),
        formulas=(
            "c_i = x_i·y_(i+1) − x_(i+1)·y_i",
            "A = Σc_i/2",
            "x_c = Σ(x_i + x_(i+1))·c_i/(6·A),   y_c = Σ(y_i + y_(i+1))·c_i/(6·A)",
            "I_x = Σ(y_i² + y_i·y_(i+1) + y_(i+1)²)·c_i/12 − A·y_c²",
            "I_y = Σ(x_i² + x_i·x_(i+1) + x_(i+1)²)·c_i/12 − A·x_c²",
            "I_xy = Σ(x_i·y_(i+1) + 2·x_i·y_i + 2·x_(i+1)·y_(i+1) + x_(i+1)·y_i)·c_i/24 − A·x_c·y_c",
        ),
        assumptions=(
            "The outline is a simple polygon: its sides do not cross each other.",
            "Curved edges are approximated by short straight sides.",
        ),
        limitations=(
            "A crossing outline is not detected and gives wrong results.",
            "A hole can only be entered by cutting a thin slit from the outside to the hole and running the "
            "outline around it in the opposite sense.",
            "Plastic moduli, torsion and warping constants are not calculated.",
        ),
        sources=(GREEN,),
        related=("mechanical/G-1206", "mechanical/G-1214", "mechanical/G-1201"),
        formula=_formula,
    )
)
